"""Behaviour tests for skills/skill-niche-validator/tools (niche teardown data tools). No network."""
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "skills" / "skill-niche-validator" / "tools"))
import analyse_niche_data as an  # noqa: E402
import niche_common as nc  # noqa: E402

ROLLING_VTT = """WEBVTT
Kind: captions

00:00:01.000 --> 00:00:03.000
this is Pluto

00:00:03.000 --> 00:00:05.000
this is Pluto
the ninth planet

00:00:05.000 --> 00:00:12.000
the ninth planet
from the Sun

00:00:12.000 --> 00:00:14.000
or at least
"""


def test_vtt_rolling_captions_are_kept_once_with_their_start_second():
    lines = nc.vtt_to_lines(ROLLING_VTT)
    assert [t for t, _ in lines] == [1, 3, 5, 12]
    assert [x for _, x in lines] == ["this is Pluto", "the ninth planet", "from the Sun", "or at least"]


def test_chunks_carry_a_timestamp_and_split_about_every_ten_seconds():
    chunks = nc.chunk_lines([(1, "a"), (5, "b"), (12, "c"), (30, "d")])
    assert chunks == ["[0:01] a b c", "[0:30] d"]


def test_titles_are_scored_against_their_own_channel_median():
    lists = {
        "big": [("b1", 2_000_000, 900, "What We Found on Io"), ("b2", 1_000_000, 900, "SpaceX Starship update"), ("b3", 1_000_000, 900, "How Rockets Work")],
        "small": [("s1", 20_000, 900, "What We Found on Mars"), ("s2", 10_000, 900, "SpaceX news"), ("s3", 10_000, 60, "a short")],
    }
    rows = an.score_titles(lists)
    by = {r["id"]: r["ratio"] for r in rows}
    assert "s3" not in by  # under 5 minutes: not long form
    assert by["b1"] == pytest.approx(2.0) and by["s1"] == pytest.approx(4 / 3)  # each channel's own median
    table = {name: (n, med, top, bot) for name, n, med, top, bot in an.pattern_table(rows, {"Found": r"found", "SpaceX": r"spacex"})}
    assert table["Found"][0] == 2 and table["Found"][1] > 1.0
    assert table["SpaceX"][1] < 1.0


def test_theme_shares_count_comments_and_likes_separately():
    comments = [(100, "the animation is beautiful"), (900, "lol our boy pluto"), (0, "great voice")]
    t = {name: (n, sc, sl) for name, n, sc, sl in an.theme_table(comments, {"visuals": r"animat", "humour": r"lol", "narrator": r"voice"})}
    assert t["humour"] == (1, pytest.approx(1 / 3), pytest.approx(0.9))
    assert t["visuals"][2] == pytest.approx(0.1)
    assert t["narrator"][2] == 0.0


def test_peak_and_valley_ignore_the_opening_and_use_the_local_trend():
    times = np.arange(0, 600, 6.0)
    values = np.linspace(1.0, 0.3, len(times))  # the usual slow decay
    values[2] = 2.0  # a huge spike in the first 45 s must be ignored
    values[50] += 0.4  # the real replay peak
    values[70] -= 0.2  # a dead spot
    ip, iv, _ = an.peak_and_valley(times, values, duration=600)
    assert times[ip] == times[50]
    assert times[iv] == times[70]


# ---------- feed_click_test.py (Gate A blind click test) ----------
import feed_click_test as fct  # noqa: E402


def test_spearman_perfect_and_reverse_order():
    assert fct.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert fct.spearman([1, 2, 3, 4], [40, 30, 20, 10]) == pytest.approx(-1.0)
    assert fct.spearman([1, 2], [1, 2]) is None  # too few points to mean anything


def test_parse_ranking_needs_every_card_once():
    assert fct.parse("RANKING: 3, 1, 2\n#3 because", 3) == [3, 1, 2]
    assert fct.parse("RANKING: 3,1\n", 3) is None  # a card missing
    assert fct.parse("RANKING: 3,3,1,2", 3) == [3, 1, 2]  # repeats ignored, all present
    assert fct.parse("I like card 2 best", 3) is None  # no ranking line
