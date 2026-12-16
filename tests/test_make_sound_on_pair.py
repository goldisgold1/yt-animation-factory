"""Behaviour tests for skills/recreate-animation-style/tools/make_sound_on_pair.py."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
TOOL = REPO / "skills" / "recreate-animation-style" / "tools" / "make_sound_on_pair.py"
sys.path.insert(0, str(REPO / "scripts"))
import compile_dizzy_cosmos_episode as comp  # noqa: E402  (FFmpeg path only)

FF, FP = comp.FFMPEG, comp.FFPROBE


def clip(path: Path, colour: str, freq: int, dur=8.0):
    subprocess.run([FF, "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={colour}:s=640x360:r=30:d={dur}",
                    "-f", "lavfi", "-i", f"sine=frequency={freq}:duration={dur}", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(path)], check=True)
    return path


def duration(p: Path) -> float:
    return float(subprocess.check_output([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))


def has_audio(p: Path) -> bool:
    out = subprocess.check_output([FP, "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type",
                                   "-of", "csv=p=0", str(p)], text=True)
    return "audio" in out


def mean_rgb_at(p: Path, t: float) -> np.ndarray:
    raw = subprocess.check_output([FF, "-v", "error", "-ss", f"{t}", "-i", str(p), "-frames:v", "1",
                                   "-vf", "scale=64:36", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    return np.frombuffer(raw, dtype=np.uint8).reshape(36, 64, 3).mean(axis=(0, 1))


def test_blind_video_pair_keeps_sound_and_key_matches_picture(tmp_path):
    ours = clip(tmp_path / "ours.mp4", "green", 880)
    ref = clip(tmp_path / "ref.mp4", "red", 440)
    out = tmp_path / "pair"
    res = subprocess.run([sys.executable, str(TOOL), "--ours", ours, "--ref", ref, "--ours-start", "1",
                          "--ref-start", "2", "--dur", "4", "--blind", "--seed", "7", "--out", out],
                         capture_output=True, text=True)
    assert res.returncode == 0, res.stderr

    key = json.loads((out.parent / f"{out.name}_KEY_DO_NOT_GIVE_TO_CHECKER.json").read_text(encoding="utf-8"))
    assert sorted(key["order"].values()) == ["ours", "reference"]
    for side in ("A", "B"):
        f = out / f"pair_{side}.mp4"
        assert has_audio(f), f"{f.name} lost its sound"
        assert abs(duration(f) - 4.0) < 0.15
        rgb = mean_rgb_at(f, 1.0)
        want_green = key["order"][side] == "ours"
        assert (rgb[1] > rgb[0]) == want_green, (side, rgb, key)

    ab = out / "pair_AB.mp4"
    assert has_audio(ab)
    assert abs(duration(ab) - (4.0 + 1.0 + 4.0)) < 0.25
    brief = (out / "CHECKER_BRIEF.md").read_text(encoding="utf-8")
    assert "pair_AB.mp4" in brief
    # Blind: the brief must not tell the checker which side is which.
    assert "ours" not in brief.lower()
    assert "a is the reference" not in brief.lower() and "b is the reference" not in brief.lower()


def tags(p: Path) -> dict:
    out = json.loads(subprocess.check_output([FP, "-v", "error", "-show_entries", "format_tags:stream_tags",
                                              "-of", "json", str(p)]))
    found = dict(out.get("format", {}).get("tags", {}))
    for s in out.get("streams", []):
        found.update(s.get("tags", {}))
    return {k.lower(): v for k, v in found.items()}


def test_blind_pair_leaks_no_identity(tmp_path):
    ref = tmp_path / "ref.mp4"
    subprocess.run([FF, "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=red:s=640x360:r=30:d=8",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=8", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", "-metadata", "title=Jupiter Is Not What You Think",
                    "-metadata", "artist=The Reference Channel", "-metadata", "comment=https://youtu.be/xyz", str(ref)],
                   check=True)
    ours = clip(tmp_path / "ours.mp4", "green", 880)
    out = tmp_path / "pair"
    for seed in (1, 2):
        o = out / str(seed)
        res = subprocess.run([sys.executable, str(TOOL), "--ours", ours, "--ref", ref, "--dur", "4", "--blind",
                              "--seed", str(seed), "--out", o], capture_output=True, text=True)
        assert res.returncode == 0, res.stderr
        for f in ("pair_A.mp4", "pair_B.mp4", "pair_AB.mp4"):
            t = tags(o / f)
            leaked = [v for v in t.values() if "reference channel" in v.lower() or "jupiter" in v.lower() or "youtu" in v.lower()]
            assert not leaked, (f, t)
        # The answer key never sits in the folder the checker is given.
        assert not list(o.glob("*key*"))
        assert (o.parent / f"{o.name}_KEY_DO_NOT_GIVE_TO_CHECKER.json").exists()


def test_quiet_opening_stays_quiet(tmp_path):
    """A 26 dB quieter music-only intro must stay about 26 dB quieter after loudness matching."""
    ref = tmp_path / "ref.mp4"
    fc = ("sine=frequency=300:duration=6,volume=-26dB[q];sine=frequency=300:duration=6[l];"
          "[q][l]concat=n=2:v=0:a=1[a]")
    subprocess.run([FF, "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=red:s=640x360:r=24:d=12",
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", str(ref)], check=True)
    ours = clip(tmp_path / "ours.mp4", "green", 880, dur=12)
    out = tmp_path / "pair"
    res = subprocess.run([sys.executable, str(TOOL), "--ours", ours, "--ref", ref, "--dur", "12", "--out", out],
                         capture_output=True, text=True)
    assert res.returncode == 0, res.stderr

    def mean_db(p: Path, ss: float, t: float) -> float:
        r = subprocess.run([FF, "-v", "info", "-ss", str(ss), "-t", str(t), "-i", str(p), "-vn", "-af", "volumedetect",
                            "-f", "null", "-"], capture_output=True, text=True).stderr
        return float(r.split("mean_volume:")[1].split("dB")[0])

    ref_side = out / "pair_A.mp4"  # not blind: A is the reference
    gap = mean_db(ref_side, 7.0, 4.0) - mean_db(ref_side, 1.0, 4.0)
    assert 22.0 <= gap <= 30.0, f"quiet intro was squashed: only {gap:.1f} dB under the loud part"


def test_audio_only_pair_for_hook_sound(tmp_path):
    ours = tmp_path / "hook.wav"
    subprocess.run([FF, "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=880:duration=10", str(ours)], check=True)
    ref = clip(tmp_path / "ref.mp4", "red", 440, dur=12)
    out = tmp_path / "pair"
    res = subprocess.run([sys.executable, str(TOOL), "--ours", ours, "--ref", ref, "--dur", "6", "--audio-only",
                          "--out", out], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    key = json.loads((out.parent / f"{out.name}_KEY_DO_NOT_GIVE_TO_CHECKER.json").read_text(encoding="utf-8"))
    assert key["order"] == {"A": "reference", "B": "ours"}  # not blind: reference first
    for name, want in (("pair_A.wav", 6.0), ("pair_B.wav", 6.0), ("pair_AB.wav", 13.0)):
        assert abs(duration(out / name) - want) < 0.15, name


def test_refuses_when_a_clip_has_no_sound(tmp_path):
    silent = tmp_path / "silent.mp4"
    subprocess.run([FF, "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=blue:s=320x180:r=24:d=5",
                    "-pix_fmt", "yuv420p", str(silent)], check=True)
    ref = clip(tmp_path / "ref.mp4", "red", 440)
    res = subprocess.run([sys.executable, str(TOOL), "--ours", silent, "--ref", ref, "--dur", "3",
                          "--out", tmp_path / "pair"], capture_output=True, text=True)
    assert res.returncode != 0
    assert "no audio" in (res.stdout + res.stderr).lower()
