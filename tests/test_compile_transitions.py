"""Behaviour tests for hard cuts and dissolves in scripts/compile_dizzy_cosmos_episode.py.

The chain test renders tiny solid-colour segments with the real FFmpeg and checks the frames
on both sides of each join, so it proves what a viewer would see, not what the code says.
"""
import importlib.util
import subprocess
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("compiler", REPO / "scripts" / "compile_dizzy_cosmos_episode.py")
comp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(comp)

W, H = 64, 36


def test_plan_transitions_cut_is_zero_overlap_and_default():
    shots = [
        {"transition_out": {"type": "cut"}},
        {},  # missing transition_out means a hard cut
        {"transition_out": {"type": "fade", "dur_s": 0.5}},
        {"transition_out": {"type": "fadeblack", "dur_s": 0.75}},
        {"transition_out": {"type": "fade", "dur_s": 0}},  # zero-length dissolve is a cut
        {},
    ]
    F = [0, 96, 192, 288, 384, 480, 576]
    overlaps, types = comp.plan_transitions(shots, F)
    assert types == ["cut", "cut", "fade", "fadeblack", "cut", "none"]
    assert overlaps == [0, 0, 12, 18, 0, 0]


def test_plan_transitions_caps_dissolve_to_a_third_of_the_shorter_shot():
    shots = [{"transition_out": {"type": "fade", "dur_s": 2.0}}, {}]
    F = [0, 30, 60]
    overlaps, types = comp.plan_transitions(shots, F)
    assert types[0] == "fade" and overlaps[0] == 10


def test_unknown_transition_type_is_refused():
    with pytest.raises(ValueError):
        comp.plan_transitions([{"transition_out": {"type": "wipeleft", "dur_s": 0.5}}, {}], [0, 48, 96])


def _solid(path: Path, rgb: str, frames: int):
    subprocess.run([
        comp.FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={rgb}:s={W}x{H}:r=24",
        "-frames:v", str(frames), "-an", *comp.SEG_ENC, str(path),
    ], check=True)


def _frames(path: Path) -> np.ndarray:
    raw = subprocess.check_output([
        comp.FFMPEG, "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ])
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W, 3).astype(int)


def test_chain_renders_a_real_hard_cut_and_a_real_dissolve(tmp_path):
    # Timeline: red 0-48, green 48-96, blue 96-144. Red->green is a cut, green->blue a 6-frame dissolve.
    shots = [{"transition_out": {"type": "cut"}}, {"transition_out": {"type": "fade", "dur_s": 0.25}}, {}]
    F = [0, 48, 96, 144]
    overlaps, types = comp.plan_transitions(shots, F)
    segs = []
    for i, colour in enumerate(["0xFF0000", "0x00FF00", "0x0000FF"]):
        p = tmp_path / f"seg{i}.mp4"
        _solid(p, colour, (F[i + 1] - F[i]) + overlaps[i])
        segs.append(p)
    out = tmp_path / "out.mp4"
    trans = [(types[k], overlaps[k], F[k + 1]) for k in range(2)]
    comp.chain_xfade_batch(segs, trans, out)

    fr = _frames(out)
    assert len(fr) == 144, "timeline must not drift"
    red, green, blue = fr[..., 0].mean(axis=(1, 2)), fr[..., 1].mean(axis=(1, 2)), fr[..., 2].mean(axis=(1, 2))
    # Hard cut: last red frame is pure red, the very next frame is pure green.
    assert red[47] > 230 and green[47] < 25
    assert green[48] > 230 and red[48] < 25
    # Dissolve: the middle of the 6-frame window is a real mix of green and blue.
    assert 60 < green[99] < 200 and 60 < blue[99] < 200
    assert blue[110] > 230 and green[110] < 25
