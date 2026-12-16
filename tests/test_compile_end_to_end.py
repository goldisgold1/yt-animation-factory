"""End-to-end: compile a 3-shot episode (cut, then dissolve) with real FFmpeg and check the file."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
COMPILER = REPO / "scripts" / "compile_dizzy_cosmos_episode.py"
spec = importlib.util.spec_from_file_location("compiler", COMPILER)
comp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(comp)


def test_compile_small_episode(tmp_path):
    srcs = []
    for i, colour in enumerate(["red", "green", "blue"]):
        p = tmp_path / f"src{i}.mp4"
        subprocess.run([comp.FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={colour}:s=320x180:r=24",
                        "-t", "4", "-pix_fmt", "yuv420p", str(p)], check=True)
        srcs.append(p)
    audio = tmp_path / "master.wav"
    subprocess.run([comp.FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=6",
                    "-ar", "48000", "-ac", "2", str(audio)], check=True)

    shots = []
    for i, (st, en) in enumerate([(0.0, 2.0), (2.0, 4.0), (4.0, 6.0)]):
        shots.append({"index": i, "clip_id": f"T-{i}", "kind": "video_3d", "category": "3d_cycles",
                      "source": str(srcs[i]), "start_s": st, "end_s": en, "dur_s": en - st, "params": {}})
    shots[0]["transition_out"] = {"type": "cut"}
    shots[1]["transition_out"] = {"type": "fade", "dur_s": 0.5}
    sl = {"episode": "XX-99", "version": "test", "total_duration_s": 6.0, "shots": shots}
    proj = tmp_path / "XX-99-test"
    proj.mkdir()
    sl_path = proj / "02-SHOT-LIST-XX-99.json"
    sl_path.write_text(json.dumps(sl), encoding="utf-8")

    res = subprocess.run([sys.executable, str(COMPILER), "--shot-list", str(sl_path), "--audio", str(audio)],
                         capture_output=True, text=True)
    assert res.returncode == 0, res.stdout[-2000:] + res.stderr[-2000:]
    assert "EPISODE_COMPILE_PASS" in res.stdout

    final = proj / "XX-99_FINAL_1080p24.mp4"
    assert final.exists()
    probe = json.loads(subprocess.check_output([comp.FFPROBE, "-v", "error", "-show_streams", "-show_format",
                                                "-of", "json", str(final)]))
    v = next(s for s in probe["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"], v["r_frame_rate"]) == (1920, 1080, "24/1")
    assert any(s["codec_type"] == "audio" for s in probe["streams"])
    assert abs(float(probe["format"]["duration"]) - 6.0) <= 0.1

    man = json.loads((proj / "xx99_assembly_manifest.json").read_text(encoding="utf-8"))
    assert man["hard_cut_count"] == 1 and man["dissolve_count"] == 1
    assert (proj / "XX99_QA_16Spot_ContactSheet.jpg").exists()
    assert list((proj / "cold_watch_chunks").glob("watch_*.mp4"))


def _episode(tmp_path, audio_s: float, broll_src_s: float | None = None):
    srcs = []
    for i, colour in enumerate(["red", "green", "blue"]):
        p = tmp_path / f"src{i}.mp4"
        dur = broll_src_s if (broll_src_s is not None and i == 1) else 4
        subprocess.run([comp.FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={colour}:s=320x180:r=24",
                        "-t", str(dur), "-pix_fmt", "yuv420p", str(p)], check=True)
        srcs.append(p)
    audio = tmp_path / "master.wav"
    subprocess.run([comp.FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", f"sine=frequency=440:duration={audio_s}",
                    "-ar", "48000", "-ac", "2", str(audio)], check=True)
    shots = []
    for i, (st, en) in enumerate([(0.0, 2.0), (2.0, 4.0), (4.0, 6.0)]):
        kind = "video_broll" if (broll_src_s is not None and i == 1) else "video_3d"
        shots.append({"index": i, "clip_id": f"T-{i}", "kind": kind, "category": "3d_cycles",
                      "source": str(srcs[i]), "start_s": st, "end_s": en, "dur_s": en - st, "params": {}})
    proj = tmp_path / "XX-98-test"
    proj.mkdir()
    sl_path = proj / "02-SHOT-LIST-XX-98.json"
    sl_path.write_text(json.dumps({"episode": "XX-98", "total_duration_s": 6.0, "shots": shots}), encoding="utf-8")
    return subprocess.run([sys.executable, str(COMPILER), "--shot-list", str(sl_path), "--audio", str(audio)],
                          capture_output=True, text=True)


def test_audio_longer_than_picture_is_refused_not_chopped(tmp_path):
    res = _episode(tmp_path, audio_s=8.0)
    assert res.returncode != 0
    assert "audio" in (res.stdout + res.stderr).lower() and "longer" in (res.stdout + res.stderr).lower()


def test_short_broll_source_is_refused_not_slid(tmp_path):
    res = _episode(tmp_path, audio_s=6.0, broll_src_s=1.0)
    assert res.returncode != 0
    assert "frames" in (res.stdout + res.stderr).lower()
