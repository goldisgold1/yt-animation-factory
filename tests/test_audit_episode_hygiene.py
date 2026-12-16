"""Behaviour tests for scripts/audit_episode_hygiene.py on real tiny MP4 files."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
AUDIT = REPO / "scripts" / "audit_episode_hygiene.py"
sys.path.insert(0, str(REPO / "scripts"))
import compile_dizzy_cosmos_episode as comp  # noqa: E402  (only for the FFmpeg path)

FF = comp.FFMPEG
GOOD_V = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "24", "-color_range", "tv",
          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def make_mp4(path: Path, size="1920x1080", dur=6.0, first="testsrc2", loud=True):
    """testsrc2 picture (or black), a 440 Hz tone normalised near -14 LUFS (or very quiet)."""
    vsrc = f"{first}=s={size}:r=24:d={dur}" if first == "testsrc2" else f"color=c=black:s={size}:r=24:d={dur}"
    af = "loudnorm=I=-14:TP=-2:LRA=7:linear=false" if loud else "volume=-45dB"
    subprocess.run([FF, "-y", "-v", "error", "-f", "lavfi", "-i", vsrc, "-f", "lavfi",
                    "-i", f"sine=frequency=440:duration={dur}:sample_rate=48000", "-af", f"{af},aresample=48000",
                    *GOOD_V, "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-shortest", str(path)],
                   check=True)
    return path


def write_shot_list(path: Path, total: float):
    path.write_text(json.dumps({"episode": "XX-99", "total_duration_s": total, "shots": []}), encoding="utf-8")
    return path


def run(*args):
    res = subprocess.run([sys.executable, str(AUDIT), *map(str, args)], capture_output=True, text=True)
    return res.returncode, res.stdout + res.stderr


@pytest.fixture(scope="module")
def good_mp4(tmp_path_factory):
    return make_mp4(tmp_path_factory.mktemp("good") / "good.mp4")


def test_clean_file_passes_and_says_it_is_not_a_style_verdict(good_mp4, tmp_path):
    sl = write_shot_list(tmp_path / "sl.json", 6.0)
    script = tmp_path / "script.txt"
    script.write_text("A clean line. Another clean line.", encoding="utf-8")
    code, out = run("--mp4", good_mp4, "--shot-list", sl, "--text", script)
    assert code == 0, out
    assert "NOT A STYLE VERDICT" in out
    assert "measured on the file" in out.lower()


def test_wrong_size_fails(tmp_path):
    mp4 = make_mp4(tmp_path / "small.mp4", size="1280x720")
    code, out = run("--mp4", mp4, "--shot-list", write_shot_list(tmp_path / "sl.json", 6.0))
    assert code == 1 and "[FAIL] format" in out


def test_quiet_mix_fails_loudness(tmp_path):
    mp4 = make_mp4(tmp_path / "quiet.mp4", loud=False)
    code, out = run("--mp4", mp4, "--shot-list", write_shot_list(tmp_path / "sl.json", 6.0))
    assert code == 1 and "[FAIL] loudness" in out


def test_timeline_drift_fails(good_mp4, tmp_path):
    code, out = run("--mp4", good_mp4, "--shot-list", write_shot_list(tmp_path / "sl.json", 9.0))
    assert code == 1 and "[FAIL] length" in out


def test_blank_first_frame_fails(tmp_path):
    mp4 = make_mp4(tmp_path / "black.mp4", first="black")
    code, out = run("--mp4", mp4, "--shot-list", write_shot_list(tmp_path / "sl.json", 6.0))
    assert code == 1 and "[FAIL] first frame" in out


def test_dash_in_text_fails(good_mp4, tmp_path):
    t = tmp_path / "pkg.md"
    t.write_text("Title " + chr(0x2013) + " with an en dash", encoding="utf-8")
    code, out = run("--mp4", good_mp4, "--shot-list", write_shot_list(tmp_path / "sl.json", 6.0), "--text", t)
    assert code == 1 and "[FAIL] dashes" in out


def test_last_word_too_close_to_the_end_fails(good_mp4, tmp_path):
    words = tmp_path / "words.json"
    words.write_text(json.dumps({"atempo_factor": 1.0, "words": [{"word": "end.", "start": 5.2, "end": 5.6}]}),
                     encoding="utf-8")
    code, out = run("--mp4", good_mp4, "--shot-list", write_shot_list(tmp_path / "sl.json", 6.0), "--words", words)
    assert code == 1 and "[FAIL] ending" in out


def test_sped_up_voice_fails(good_mp4, tmp_path):
    words = tmp_path / "words.json"
    words.write_text(json.dumps({"atempo_factor": 1.08, "words": [{"word": "x", "start": 0.5, "end": 1.0}]}),
                     encoding="utf-8")
    code, out = run("--mp4", good_mp4, "--shot-list", write_shot_list(tmp_path / "sl.json", 6.0), "--words", words)
    assert code == 1 and "[FAIL] voice speed" in out


def test_missing_speed_info_is_not_checked_not_passed(good_mp4, tmp_path):
    words = tmp_path / "words.json"
    words.write_text(json.dumps({"words": [{"word": "x", "start": 0.5, "end": 1.0}]}), encoding="utf-8")
    code, out = run("--mp4", good_mp4, "--shot-list", write_shot_list(tmp_path / "sl.json", 6.0), "--words", words)
    assert "[PASS] voice speed" not in out
    assert "NOT CHECKED" in out and "voice speed" in out


def test_voice_offset_moves_the_last_word(good_mp4, tmp_path):
    # Voice track starts 3.5 s into the episode (music first). Its last word ends at 2.0 s of the
    # voice track, i.e. 5.5 s into a 6.0 s episode: only 0.5 s of tail.
    words = tmp_path / "words.json"
    words.write_text(json.dumps({"atempo_factor": 1.0, "words": [{"word": "end.", "start": 1.5, "end": 2.0}]}),
                     encoding="utf-8")
    sl = write_shot_list(tmp_path / "sl.json", 6.0)
    code, out = run("--mp4", good_mp4, "--shot-list", sl, "--words", words)
    assert "[PASS] ending" in out
    code, out = run("--mp4", good_mp4, "--shot-list", sl, "--words", words, "--voice-offset", "3.5")
    assert code == 1 and "[FAIL] ending" in out


def test_report_names_what_it_did_not_check(good_mp4, tmp_path):
    code, out = run("--mp4", good_mp4, "--shot-list", write_shot_list(tmp_path / "sl.json", 6.0))
    assert "NOT CHECKED" in out and "voice clarity" in out.lower() and "phone" in out.lower()
