"""scripts/check_flash_frames.py: a one-frame black dip is caught; a hard cut to a darker shot is not."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_flash_frames as cf  # noqa: E402


def test_single_black_frame_is_flagged():
    y = [40.0] * 10 + [0.5] + [41.0] * 10
    assert cf.find_flashes(y, jump=12, max_run=3) == [(10, 11)]


def test_two_frame_dip_is_flagged():
    y = [40.0] * 5 + [1.0, 1.2] + [40.0] * 5
    assert cf.find_flashes(y, jump=12, max_run=3) == [(5, 7)]


def test_hard_cut_to_dark_shot_is_not_flagged():
    y = [40.0] * 10 + [3.0] * 10
    assert cf.find_flashes(y, jump=12, max_run=3) == []


def test_long_dark_stretch_is_not_a_flash():
    y = [40.0] * 5 + [2.0] * 6 + [40.0] * 5  # a 6-frame black hold is a deliberate beat, not a flash
    assert cf.find_flashes(y, jump=12, max_run=3) == []
