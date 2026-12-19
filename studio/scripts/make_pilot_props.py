"""Cut a look pilot out of an episode shot list (SOP v2, Gate 4a), with its audio, ready to pack for Colab.

Why (DC-02, 2026-12-18): the look was first judged in motion after a 2-hour full render. A pilot is a short piece
(the hook, or a body stretch) rendered on its own: a 35 to 100 MB job instead of 320 MB, about 20 minutes a round.
The pilot's shots and cue times are shifted so the piece starts at 0, so no frame range is needed on Colab.

  python scripts/make_pilot_props.py --shots props/dc02_episode_v8.shots.json --to 45.4 \
      --audio <master.wav> --out props/dc02_v8_pilot_hook.shots.json --audio-out <dir>/pilot_hook.wav
  python scripts/make_pilot_props.py --shots props/dc02_episode_v8.shots.json --from-id S5b --to-id D6 \
      --audio <master.wav> --out props/dc02_v8_pilot_body.shots.json --audio-out <dir>/pilot_body.wav

--from / --to are seconds; --from-id / --to-id are the first word of a shot id (the piece runs from the start of the
first to the end of the last). Then: python scripts/pack_remotion_colab_job.py --composition DC-Episode
--props <out> --audio <audio-out> --output <name>.mp4 --zip <job.zip>
"""
import argparse
import json
import os
import re
import shutil
import subprocess

TIME = re.compile(r"^([A-Za-z0-9_@]+)(?:\.(start|end))?(?:([+-])([0-9.]+))?$")
WINGET_FFMPEG = (r"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages"
                 r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--from", dest="t_from", type=float)
    ap.add_argument("--to", dest="t_to", type=float)
    ap.add_argument("--from-id")
    ap.add_argument("--to-id")
    ap.add_argument("--audio", help="the episode master; cut to the same piece with short fades")
    ap.add_argument("--audio-out")
    a = ap.parse_args()
    d = json.load(open(a.shots, encoding="utf-8"))
    cues = d["cues"]

    def t(v):
        if isinstance(v, (int, float)):
            return float(v)
        m = TIME.match(v)
        if m.group(1) == "@start":
            raise SystemExit("a shot start uses @start")
        c = cues[m.group(1)]
        b = c[1] if m.group(2) == "end" else c[0]
        return b + ((float(m.group(4)) * (1 if m.group(3) == "+" else -1)) if m.group(3) else 0.0)

    sh = d["shots"]
    spans = [(t(s["start"]), t(sh[i + 1]["start"]) if i + 1 < len(sh) else d["durationS"]) for i, s in enumerate(sh)]
    A = a.t_from if a.t_from is not None else 0.0
    B = a.t_to if a.t_to is not None else d["durationS"]
    if a.from_id:
        A = next(sp[0] for s, sp in zip(sh, spans) if s["id"].split()[0] == a.from_id)
    if a.to_id:
        B = next(sp[1] for s, sp in zip(sh, spans) if s["id"].split()[0] == a.to_id)
    keep = [s for s, (st, en) in zip(sh, spans) if en > A + 1e-6 and st < B - 1e-6]
    p = dict(d)
    p["shots"] = keep
    if A > 0:
        p["cues"] = {k: [round(v[0] - A, 3), round(v[1] - A, 3)] for k, v in cues.items()}
        if isinstance(keep[0]["start"], (int, float)):
            keep[0]["start"] = max(0.0, keep[0]["start"] - A)
    p["durationS"] = round(B - A, 3)
    p["_about"] = f"look pilot (SOP v2 Gate 4a): {A:.2f} to {B:.2f} s of {os.path.basename(a.shots)}, shifted to 0"
    json.dump(p, open(a.out, "w", encoding="utf-8"), indent=1)
    print(f"{a.out}: {len(keep)} shots, {A:.2f} to {B:.2f} s ({B - A:.1f} s):", " ".join(s["id"].split()[0] for s in keep))
    if a.audio and a.audio_out:
        ff = WINGET_FFMPEG if os.path.exists(WINGET_FFMPEG) else (shutil.which("ffmpeg") or "ffmpeg")
        L = B - A
        fade_in = "afade=t=in:d=0.5," if A > 0 else ""
        subprocess.run([ff, "-v", "error", "-y", "-ss", f"{A:.3f}", "-t", f"{L:.3f}", "-i", a.audio,
                        "-af", f"{fade_in}afade=t=out:st={L - 1.0:.3f}:d=1.0", "-c:a", "pcm_s24le", a.audio_out], check=True)
        print("audio:", a.audio_out)


if __name__ == "__main__":
    main()
