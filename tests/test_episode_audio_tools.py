import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "skills", "recreate-animation-style", "tools"))

from assemble_narration import add_pauses, edges, layout  # noqa: E402


def test_add_pauses_lands_in_the_quiet_gap_and_lengthens():
    sr = 1000
    x = np.full((3000, 2), 0.2, dtype=np.float32)
    x[1400:1600] = 0.0  # a sentence gap around 1.5 s
    y = add_pauses(x, sr, [{"at": 1.45, "add": 0.5}])
    assert len(y) == 3500
    assert np.all(y[1400:2100] == 0.0)  # the old gap plus the new 0.5 s, no sound cut
    assert np.all(y[:1400] == 0.2) and np.all(y[2100:] == 0.2)
from build_music_bed import fill, resolve, word_times  # noqa: E402


def test_word_times_finds_nth_word_and_adds_lead():
    words = [[1.0, 1.4, "Honestly,"], [5.0, 5.3, "honestly"], [6.0, 6.2, "yet."]]
    assert word_times(words, "honestly#2", 3.0) == [8.0, 8.3]
    assert word_times(words, "yet", 3.0) == [9.0, 9.2]


def test_layout_places_parts_after_lead_with_gaps():
    assert layout([10.0, 5.0, 2.0], [1.35, 1.2, 0.0], 3.0) == [(3.0, 13.0), (14.35, 19.35), (20.55, 22.55)]


def test_edges_trim_silence_but_keep_sound():
    sr = 1000
    x = np.zeros((3000, 2), dtype=np.float32)
    x[1000:2000] = 0.1
    i0, i1 = edges(x, sr, win=0.01)
    assert 980 <= i0 <= 1000 and 2000 <= i1 <= 2030


def test_resolve_part_times_with_offsets():
    parts = {"body_02": [60.0, 120.0]}
    assert resolve("body_02-1.5", parts) == 58.5
    assert resolve("body_02.end+3", parts) == 123.0
    assert resolve(7, parts) == 7.0


def test_fill_loops_without_gaps():
    sr = 100
    src = np.ones((500, 2), dtype=np.float32)  # 5 s of constant signal
    out = fill(src, 0, 1200, sr)  # 12 s needed: loops twice with 3 s equal-power crossfades
    assert out.shape == (1200, 2)
    assert np.all(out[:, 0] > 0.6)  # never drops out at a loop point


from clarity_repair import PAD, RAMP, dips  # noqa: E402


def test_dips_hold_the_depth_over_the_line_and_ramp_back_to_zero():
    sr = 1000
    env = dips(10000, sr, [(4.0, 5.0, 2.0)])
    assert np.allclose(env[int((4.0 - PAD) * sr):int((5.0 + PAD) * sr)], -2.0)
    assert env[0] == 0.0 and env[-1] == 0.0
    assert np.all(env[int((5.0 + PAD + RAMP) * sr) + 1:] == 0.0)
    ramp = env[int((4.0 - PAD - RAMP) * sr):int((4.0 - PAD) * sr)]
    assert np.all(np.diff(ramp) <= 1e-12)  # falls smoothly into the dip


def test_dips_overlap_keeps_the_deeper_dip():
    env = dips(10000, 1000, [(4.0, 5.0, 1.0), (4.5, 6.0, 3.0)])
    assert np.isclose(env[4200], -1.0) and np.isclose(env[4800], -3.0) and np.isclose(env[5500], -3.0)


from clarity_repair import phrase_runs, phrases  # noqa: E402


def test_phrases_split_at_pauses_and_runs_cover_every_sentence_shape():
    sr = 1000
    x = np.zeros((10000, 2), dtype=np.float32)
    for s, e in ((1.0, 2.0), (2.5, 3.0), (5.0, 6.0)):  # 0.5 s pause, then a 2 s pause
        x[int(s * sr):int(e * sr)] = 0.1
    ph = phrases(x, sr)
    assert [(round(s, 2), round(e, 2)) for s, e in ph] == [(1.0, 2.0), (2.5, 3.0), (5.0, 6.0)]
    runs = {(round(s, 2), round(e, 2)) for s, e in phrase_runs(ph)}
    assert (1.0, 3.0) in runs  # a sentence across the short pause
    assert (1.0, 6.0) not in runs and (2.5, 6.0) not in runs  # never across the long pause
    assert {(1.0, 2.0), (2.5, 3.0), (5.0, 6.0)} <= runs


from mix_sfx import event_af  # noqa: E402


def test_event_lowpass_keeps_only_the_low_end_and_is_off_by_default():
    # DC-02 v3.3: a launch rumble loud enough to hear masked the line over it above 250 Hz (clarity 17.6 dB);
    # a steep low-pass keeps the rumble and leaves the voice band alone
    assert event_af({"file": "x.wav"}) is None
    assert event_af({"file": "x.wav", "lowpass": 200}) == "lowpass=f=200,lowpass=f=200"


from make_captions import align, cues, wrap  # noqa: E402


def test_align_keeps_the_script_spelling_and_fills_unheard_words():
    script = ["It's", "mostly", "metal,", "about", "85%", "of", "it."]
    words = [[1.0, 1.2, "Its"], [1.2, 1.5, "mostly"], [1.5, 1.9, "metal,"], [2.0, 2.2, "about"],
             [2.2, 2.9, "eighty-five"], [2.9, 3.0, "percent"], [3.0, 3.1, "of"], [3.1, 3.3, "it."]]
    t = align(script, words)
    assert [round(a, 2) for a, _ in t[:3]] == [1.0, 1.2, 1.5]  # "It's" matched to Whisper's "Its"
    assert 2.2 <= t[4][0] < t[4][1] <= 3.0  # "85%" heard as two words: timed between its neighbours
    assert t[-1] == (3.1, 3.3)


def test_cues_break_at_sentence_ends_and_fit_two_lines():
    toks = ["One", "short", "line.", "Then", "a", "much", "longer", "sentence", "that", "goes", "on", "and", "on",
            "past", "the", "two", "line", "limit", "of", "the", "caption", "box", "here."]
    times = [(i * 0.3, i * 0.3 + 0.25) for i in range(len(toks))]
    out = cues(toks, times, max_chars=42)
    assert out[0][2] == "One short line."  # a sentence end closes the caption
    assert all(len(line) <= 42 for _, _, text in out for line in wrap(text, 42).split("\n"))
    assert all(len(wrap(text, 42).split("\n")) <= 2 for _, _, text in out)
    assert all(a < b for a, b, _ in out) and all(out[i][1] <= out[i + 1][0] for i in range(len(out) - 1))


def test_cues_split_long_sentences_at_a_comma_and_merge_flashes():
    toks = ("When we finally measured what's in there, it turned out Mercury is barely a rocky planet at all. "
            "Odd. Then a normal line follows here.").split()
    times = [(i * 0.25, i * 0.25 + 0.2) for i in range(len(toks))]
    out = cues(toks, times, max_chars=42)
    assert out[0][2] == "When we finally measured what's in there,"  # split at the comma, not mid-phrase
    assert all(b - a >= 0.7 for a, b, _ in out[:-1])  # no caption flashes by
    assert any(t.startswith("Odd.") for _, _, t in out)


from mix_sfx import level_gain_db  # noqa: E402


def test_level_gain_places_the_effect_at_its_level_against_the_bed_whatever_the_file_level():
    # DC-02: gains set per file left 34 of 35 effects 18 to 68 dB under the bed (a -22 dB gain on a quiet file is silence)
    sr = 1000
    rng = np.random.default_rng(0)
    bed = 0.2 * rng.standard_normal(3000)
    duck = np.full(3000, 10 ** (-8 / 20))  # the voice is speaking: effects ducked 8 dB
    for file_level in (1.0, 0.01):  # a loud file and one 40 dB quieter
        snd = np.zeros(500)
        snd[100:200] = file_level * rng.standard_normal(100)  # a 0.1 s hit
        g = level_gain_db(snd, duck[1000:1500], bed[1000:1500], sr, rel_db=-10.0)
        fx = snd * 10 ** (g / 20) * duck[1000:1500]
        loud = 20 * np.log10(np.sqrt(np.mean(fx[100:200] ** 2)))
        ref = 20 * np.log10(np.sqrt(np.mean(bed[1000:1500] ** 2)))
        assert abs((loud - ref) - (-10.0)) < 0.5
