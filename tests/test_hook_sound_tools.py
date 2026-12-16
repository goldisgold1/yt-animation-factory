"""Behaviour tests for the hook sound tools in skills/recreate-animation-style/tools (addendum A2b).
No network, no Gemini, no Whisper: pure functions on synthetic signals, plus real FFmpeg for the lineup."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
TOOLS = REPO / "skills" / "recreate-animation-style" / "tools"
sys.path.insert(0, str(TOOLS))
import audio_common as ac  # noqa: E402
import judge_panel  # noqa: E402
import mix_hook_ride  # noqa: E402
import music_align  # noqa: E402
import music_drop  # noqa: E402
import voice_clarity  # noqa: E402
import voice_debreath  # noqa: E402

SR = 8000
RNG = np.random.default_rng(7)


def tone(seconds, freq, level_db, sr=SR):
    t = np.arange(int(seconds * sr)) / sr
    return (10 ** (level_db / 20) * np.sqrt(2) * np.sin(2 * np.pi * freq * t)).astype(np.float32)


# music_drop -------------------------------------------------------------------------------------------------

def test_find_drop_finds_the_bass_entry_not_the_fade_in():
    # quarter-second levels: 2 s of near-silence (a fade-in), a quiet pad until 20 s, then the bass comes in
    bass = np.concatenate([np.full(8, -95.0), np.full(72, -34.0), np.full(80, -22.0)])
    full = np.concatenate([np.full(8, -90.0), np.full(72, -25.0), np.full(80, -16.0)])
    drop, step = music_drop.find_drop(bass, 0, len(bass), full_db_quarters=full)
    assert drop == pytest.approx(20.0, abs=0.5)
    assert step == pytest.approx(12.0, abs=0.5)


def test_find_drop_without_the_silence_guard_would_pick_the_fade_in():
    bass = np.concatenate([np.full(8, -95.0), np.full(72, -34.0), np.full(80, -22.0)])
    drop, _ = music_drop.find_drop(bass, 0, len(bass), full_db_quarters=None, floor_below_peak=200.0)
    assert drop == pytest.approx(2.0, abs=0.5)  # documents why the guard exists


# music_align ------------------------------------------------------------------------------------------------

def test_offset_lands_the_drop_just_before_the_sentence():
    off, lead = music_align.offset_for(drop=20.0, sentence_start=14.6, lead=3.0, pre=0.25)
    assert lead == 3.0
    assert off == pytest.approx(20.0 - (14.6 + 3.0 - 0.25))
    # in the finished hook the drop is at (drop - offset), which is pre seconds before the sentence
    assert 20.0 - off == pytest.approx(14.6 + 3.0 - 0.25)


def test_early_drop_starts_the_voice_sooner():
    # music starts at hook 0, so a drop at 16 s in the track is at 16 s in the hook; the sentence must move to it
    off, lead = music_align.offset_for(drop=16.0, sentence_start=14.0, lead=3.0, pre=0.25)
    assert off == 0.0
    assert lead == pytest.approx(2.25)
    assert 16.0 == pytest.approx(14.0 + lead - 0.25)


def test_plan_skips_a_sentence_that_would_need_too_short_a_lead_in():
    W = ac.Word
    ws = [W(0.0, 0.5, "First."), W(9.0, 9.5, "Second."), W(15.6, 16.0, "Third.")]
    w, off, lead = music_align.plan(ws, drop=16.0, lead=3.0, target=18.6, pre=0.25)
    assert w.word == "Second."  # "Third." would need a 0.65 s lead-in
    assert lead == 3.0 and off == pytest.approx(4.25)
    assert 16.0 - off == pytest.approx(w.start + lead - 0.25)  # the drop lands 0.25 s before the sentence


def test_choose_can_be_pinned_to_a_word():
    W = ac.Word
    ws = [W(0.0, 0.4, "The"), W(0.5, 1.0, "inside."), W(1.3, 1.8, "Because"), W(1.9, 2.3, "when."), W(14.0, 14.4, "It's")]
    assert music_align.choose(ws, 3.0, 17.0).word == "It's"
    assert music_align.choose(ws, 3.0, 17.0, word="because").word == "Because"


# mix_hook_ride ----------------------------------------------------------------------------------------------

def test_ride_holds_every_sentence_under_the_voice_and_lifts_the_pauses():
    sr, dur = SR, 12.0
    n = int(dur * sr)
    spans = [(2.0, 5.0), (6.0, 10.0)]
    voice = np.zeros(n, np.float32)
    for s, e in spans:
        voice[int(s * sr):int(e * sr)] = tone(e - s, 700, -20)
    music = (RNG.standard_normal(n) * 10 ** (-30 / 20)).astype(np.float32)  # flat bed, 10 dB under the voice
    env = mix_hook_ride.ride_envelope(n, sr, spans, voice, music, clear=20.5, gap=11.0, ramp=0.15, maxup=4.0)
    ridden = music * 10 ** (env / 20)
    for s, e in spans:
        i0, i1 = int(s * sr), int(e * sr)
        assert ac.db(voice[i0:i1]) - ac.db(ridden[i0:i1]) >= 20.4  # clear, measured like voice_clarity
    gap = ridden[int(5.4 * sr):int(5.6 * sr)]
    inside = ridden[int(3.0 * sr):int(4.0 * sr)]
    assert ac.db(gap) - ac.db(inside) > 6  # the bed comes up in the pause
    assert env.max() <= 4.0 + 1e-6  # never boosted more than maxup


# voice_debreath ---------------------------------------------------------------------------------------------

def test_debreath_never_touches_a_word_and_keeps_the_silence_before_a_word():
    sr = 48000
    W = ac.Word
    # word, exhale 0.15 s after it, then digital silence, then the next word ("two": a stop consonant)
    w1, w2 = W(0.20, 0.80, "ago."), W(2.00, 2.40, "two")
    x = np.zeros(3 * sr, np.float32)
    x[9600:38400] = tone(0.6, 300, -20, sr)  # 0.20 to 0.80 s
    x[45600:55200] = (RNG.standard_normal(9600) * 0.05).astype(np.float32)  # exhale, 0.95 to 1.15 s
    x[96000:115200] = tone(0.4, 300, -20, sr)  # 2.00 to 2.40 s
    gain, cuts = voice_debreath.plan(x, sr, [w1, w2])
    assert np.all(gain[int(0.2 * sr):int((0.8 + voice_debreath.TAIL) * sr)] == 1.0)  # word and its real tail
    assert np.all(gain[int((2.0 - voice_debreath.LEAD) * sr):int(2.4 * sr)] == 1.0)
    assert gain[int(1.05 * sr)] < 0.2  # the exhale is turned down about 15 dB
    assert cuts, "the long dead gap should be shortened"
    for c0, c1 in cuts:
        assert c1 <= int((2.0 - voice_debreath.KEEP_BEFORE_WORD) * sr)  # never the closure before "two"
        assert c0 >= int(0.8 * sr)
    y = voice_debreath.apply(x, gain, cuts)
    gap_after = (len(x) - len(y)) / sr
    assert 2.0 - 0.8 - gap_after >= voice_debreath.SENT_GAP - 0.05  # shrinks toward, never below, the target


# voice_clarity ----------------------------------------------------------------------------------------------

def test_clarity_measures_voice_minus_music_above_250_hz(tmp_path):
    sr = ac.SR
    v = np.stack([tone(4, 1000, -20, sr)] * 2, axis=1)
    m = np.stack([tone(4, 1000, -40, sr), tone(4, 1500, -40, sr)], axis=1)  # wide stereo bed
    m = m + np.stack([tone(4, 80, -10, sr)] * 2, axis=1)  # loud bass below 250 Hz must not count
    ac.save(tmp_path / "voice_stem.wav", v)
    ac.save(tmp_path / "music_stem.wav", m)
    r = voice_clarity.rows(str(tmp_path / "voice_stem.wav"), str(tmp_path / "music_stem.wav"), [(0.5, 3.5, "x")])
    assert r[0][3] == pytest.approx(20.0, abs=1.0)


# judge_panel ------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text,ours,want", [
    ("- Story and sound: A 4, B 3", "A", 4),
    ("- Story and sound: A 4, B 3", "B", 3),
    ("- **Story and sound:** A 3/5, B 4/5.", "B", 4),
    ("Story and sound: A = 3, B = 5", "B", 5),
    ("Check 4: Main style: not checked. Story and sound: A 4, B 4.", "A", 4),
])
def test_score_for_reads_the_unblinded_line(text, ours, want):
    assert judge_panel.score_for("1. Heard proof\n" + text + "\n4. Originality: 5/5", ours) == want


# music_lineup (real FFmpeg) ---------------------------------------------------------------------------------

def test_lineup_keeps_the_key_out_of_the_listeners_folder(tmp_path):
    ref = tmp_path / "ref.mp4"
    subprocess.run([ac.FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=gray:s=320x180:r=10:d=12", "-f", "lavfi",
                    "-i", "sine=frequency=440:duration=12", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", str(ref)], check=True)
    tracks = []
    for f in (220, 330):
        t = tmp_path / f"t{f}.wav"
        subprocess.run([ac.FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", f"sine=frequency={f}:duration=60", str(t)], check=True)
        tracks.append(f"{t}@5")
    out = tmp_path / "lineup"
    subprocess.run([sys.executable, str(TOOLS / "music_lineup.py"), "--ref", str(ref), "--ref-dur", "10", "--out", str(out),
                    "--seed", "1", *tracks], check=True, capture_output=True)
    assert (out / "checker" / "lineup.mp4").exists()
    assert sorted(p.name for p in (out / "checker").iterdir()) == ["lineup.mp4"]  # nothing that names a track
    key = json.loads((out / "LINEUP_KEY_DO_NOT_GIVE_TO_CHECKER.json").read_text(encoding="utf-8"))
    assert {k["file"].rsplit("t", 1)[-1] for k in key.values()} == {"220.wav", "330.wav"}
    dur = float(subprocess.check_output([ac.FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                         str(out / "checker" / "lineup.mp4")]))
    assert dur == pytest.approx(10 + 2 * (45 + 2), abs=0.5)
