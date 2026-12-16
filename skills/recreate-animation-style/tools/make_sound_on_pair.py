"""
Build a sound-on comparison pair: our clip and the reference clip, the same kind of moment,
the same size and loudness, back to back. For match tests, pilots and the pre-upload
side-by-side (recreate-animation-style steps 4, 6, 13; DOCUMENTARY-ADDENDUM A2 to A4).

    python make_sound_on_pair.py --ours ours.mp4 --ref ref.mp4 --ours-start 0 --ref-start 12.5 \
        --dur 30 --out <dir> [--blind] [--seed N] [--audio-only]

Writes to <dir>:
  pair_A.mp4, pair_B.mp4   each clip alone, 1280x720 24 fps, loudness matched (or .wav with --audio-only)
  pair_AB.mp4              A, one second of black and silence, then B
  CHECKER_BRIEF.md         what to give the checker with pair_AB (never says which side is ours when --blind)
and, beside <dir> (never inside it, so a checker pointed at <dir> can't read it):
  <dir>_KEY_DO_NOT_GIVE_TO_CHECKER.json   which side is ours

Without --blind, A is the reference and B is ours (for the user, who should know). Use --blind for checkers.
Each clip gets one fixed gain so both sit at the same average loudness; quiet passages stay quiet
(a music-only intro before the first word is part of what is being compared). All file metadata
(titles, channel names, links) is stripped so nothing but the picture and sound can identify a clip.
A side-by-side picture with two soundtracks can't be listened to, so sound comparisons are back to back.
Refuses clips with no audio stream: a muted comparison is a picture check, use run_unbiased_blind_prep.py.
"""
import argparse
import json
import os
import random
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

_WINGET_FFMPEG = Path(
    r"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
)
FFMPEG = os.environ.get("FFMPEG") or (str(_WINGET_FFMPEG) if _WINGET_FFMPEG.exists() else (shutil.which("ffmpeg") or "ffmpeg"))
FFPROBE = os.environ.get("FFPROBE") or (
    FFMPEG[: -len("ffmpeg.exe")] + "ffprobe.exe" if FFMPEG.lower().endswith("ffmpeg.exe") else (shutil.which("ffprobe") or "ffprobe")
)

VF = "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24,format=yuv420p"
TARGET_LUFS = -16.0
STRIP = ["-map_metadata", "-1", "-map_metadata:s:v", "-1", "-map_metadata:s:a", "-1", "-map_chapters", "-1",
         "-fflags", "+bitexact"]
V_ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]
A_ENC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]

BRIEF_BLIND = """# Checker brief: sound-on comparison

You get one file: `{ab}` (clip A, one second of black and silence, then clip B). Both clips show the same kind of moment from two different {kind} channels. You are not told which channel made which clip. You get no one's notes or scores.

{medium}

1. **Prove you heard it.** Quote the first spoken line of A and of B (or write "no voice"), and name the instruments or sounds under each at about 2 seconds in. If you could not hear the audio, write "Sound: not heard" and stop the sound part.
2. **Five biggest differences, worst first,** each with the clip and the time. Cover the opening (what plays before the first word), the voice (warmth, pace, pauses, how numbers are said), the music mood{picture_items}.
3. **Score A and B from 1 to 5** on: Main style, Picture quality, Movement and pace, Story and sound (Flodit PDF section 15 check 4). Don't raise a score to be kind. Write "not checked" for anything you could not see or hear.
4. **Originality, 1 to 5:** could either clip be mistaken for the other channel's own work (same characters, designs, lines, footage, title or branding)? 5 means the style matches but nothing is copied. Only 5 passes.
5. "Looks good" is not an answer. If you find no clear difference, say exactly what you watched and listened to.
6. Judge as a viewer. Don't cite loudness numbers, words per minute or file data.
"""

BRIEF_OPEN = BRIEF_BLIND.replace(
    "You are not told which channel made which clip.",
    "A is the reference (the channel we are matching). B is the attempt to match it.",
)


def has_audio(path: Path) -> bool:
    out = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout
    return "audio" in out


def duration(path: Path) -> float:
    return float(subprocess.check_output([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(path)], text=True).strip())


def integrated_lufs(src: Path, start: float, dur: float) -> float:
    res = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
                          "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    summary = res.stderr.split("Summary:")[-1]
    try:
        return float(summary.split("I:")[1].split("LUFS")[0])
    except (IndexError, ValueError):
        sys.exit(f"could not measure loudness of {src.name}")


def cut(src: Path, start: float, dur: float, dst: Path, audio_only: bool):
    # One fixed gain for the whole clip (never a moving normaliser), then a peak limiter that only
    # touches peaks. A quiet intro stays exactly as far under the loud part as it was.
    gain = TARGET_LUFS - integrated_lufs(src, start, dur)
    af = f"aresample=48000,volume={gain:.2f}dB,alimiter=limit=0.89:level=false,aresample=48000"
    cmd = [FFMPEG, "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(src), *STRIP]
    if audio_only:
        cmd += ["-vn", "-af", af, "-ac", "2", "-c:a", "pcm_s16le", str(dst)]
    else:
        cmd += ["-vf", VF, "-af", af, *V_ENC, *A_ENC, str(dst)]
    subprocess.run(cmd, check=True)
    got = duration(dst)
    if got < dur - 0.2:
        sys.exit(f"{src.name} gave only {got:.2f}s from {start}s; asked for {dur}s")


def join(a: Path, b: Path, dst: Path, gap: float, audio_only: bool):
    if audio_only:
        fc = (f"anullsrc=r=48000:cl=stereo,atrim=duration={gap}[g];"
              f"[0:a][g][1:a]concat=n=3:v=0:a=1[aout]")
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(a), "-i", str(b), "-filter_complex", fc,
                        "-map", "[aout]", *STRIP, "-c:a", "pcm_s16le", str(dst)], check=True)
    else:
        fc = (f"color=c=black:s=1280x720:r=24:d={gap},format=yuv420p,setsar=1[gv];"
              f"anullsrc=r=48000:cl=stereo,atrim=duration={gap}[ga];"
              f"[0:v][0:a][gv][ga][1:v][1:a]concat=n=3:v=1:a=1[vout][aout]")
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(a), "-i", str(b), "-filter_complex", fc,
                        "-map", "[vout]", "-map", "[aout]", *STRIP, *V_ENC, *A_ENC, str(dst)], check=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ours", required=True)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--ours-start", type=float, default=0.0)
    ap.add_argument("--ref-start", type=float, default=0.0)
    ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--blind", action="store_true", help="random A/B order; the brief hides which is ours")
    ap.add_argument("--seed", type=int, default=None, help="fix the blind order (tests only)")
    ap.add_argument("--audio-only", action="store_true", help="sound only, for the hook sound match test")
    ap.add_argument("--gap", type=float, default=1.0)
    ap.add_argument("--kind", default="documentary", help="words for the brief, e.g. 'space documentary'")
    args = ap.parse_args()

    ours, ref = Path(args.ours), Path(args.ref)
    for p in (ours, ref):
        if not p.exists():
            sys.exit(f"not found: {p}")
        if not has_audio(p):
            sys.exit(f"{p.name} has no audio stream. A muted comparison is a picture check only "
                     "(use run_unbiased_blind_prep.py and call it that).")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    ext = "wav" if args.audio_only else "mp4"
    if args.blind:
        rng = random.Random(args.seed) if args.seed is not None else random.Random(secrets.randbits(64))
        ours_is_a = rng.random() < 0.5
    else:
        ours_is_a = False
    order = {"A": "ours" if ours_is_a else "reference", "B": "reference" if ours_is_a else "ours"}
    src = {"ours": (ours, args.ours_start), "reference": (ref, args.ref_start)}

    for side in ("A", "B"):
        path, start = src[order[side]]
        cut(path, start, args.dur, out / f"pair_{side}.{ext}", args.audio_only)
    ab = out / f"pair_AB.{ext}"
    join(out / f"pair_A.{ext}", out / f"pair_B.{ext}", ab, args.gap, args.audio_only)

    medium = ("Listen with your eyes closed. There is no picture." if args.audio_only
              else "Watch and listen to the whole file with sound.")
    picture_items = "" if args.audio_only else ", the picture (shapes, colour, light, texture), movement and cuts, and on-screen text"
    brief = (BRIEF_BLIND if args.blind else BRIEF_OPEN).format(ab=ab.name, kind=args.kind, medium=medium,
                                                               picture_items=picture_items)
    (out / "CHECKER_BRIEF.md").write_text(brief, encoding="utf-8")
    key_path = out.parent / f"{out.name}_KEY_DO_NOT_GIVE_TO_CHECKER.json"
    key_path.write_text(json.dumps({
        "order": order, "blind": args.blind, "audio_only": args.audio_only,
        "ours": {"file": str(ours), "start_s": args.ours_start}, "reference": {"file": str(ref), "start_s": args.ref_start},
        "dur_s": args.dur, "loudness_matched_to_lufs": TARGET_LUFS, "gain": "one fixed gain per clip",
    }, indent=2), encoding="utf-8")
    print(f"Pair ready in {out}: give the checker {ab.name} and CHECKER_BRIEF.md only.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
