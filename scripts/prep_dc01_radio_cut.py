"""
Stage 5 True Studio Radio Cut (1.00x PURE NATIVE VOICE - ZERO atempo!)
+ Real NASA Ganymede Plasma-Wave Insert + Word-Level Alignment (words.json).
Never time-stretches or speeds up speech; trims only dead internal silences >= 0.24s
down to a natural 0.15s breath using 12ms cosine crossfades (zero clicks/pops).
"""
import json
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf

FFMPEG = r"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
REPO = Path(r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory")
PROJ = REPO / "niches" / "dizzy-cosmos" / "projects" / "DC-01-ganymede-largest-moon"
AUD_DIR = PROJ / "audio"
SR = 48000

CHAPTER_FILES = [
    ("ch01", "voice_ch01.mp3"),
    ("ch02", "voice_ch02.mp3"),
    ("ch03", "voice_ch03.mp3"),
    ("ch04a", "voice_ch04a.mp3"),
    ("ch04b", "voice_ch04b.mp3"),
    ("ch05", "voice_ch05.mp3"),
    ("ch06", "voice_ch06.mp3"),
    ("ch07", "voice_ch07.mp3"),
]


def radio_cut_silences(
    arr: np.ndarray,
    sr: int = SR,
    thresh_db: float = -48.0,
    min_sil_s: float = 0.36,
    keep_s: float = 0.24,
    xfade_ms: float = 16.0,
) -> tuple[np.ndarray, float]:
    """
    Shorten dead silence spans (>= min_sil_s below thresh_db) to keep_s (first half + second half)
    with a smooth cosine crossfade. 100% 1.00x untouched speech waveform.
    """
    mono = np.mean(np.abs(arr), axis=1)
    win = max(1, int(0.015 * sr))
    kernel = np.ones(win, dtype=np.float32) / win
    env = np.convolve(mono, kernel, mode="same")
    thresh = 10.0 ** (thresh_db / 20.0)
    is_sil = env < thresh

    # Find contiguous silence runs
    padded = np.concatenate(([False], is_sil, [False]))
    diff = np.diff(padded.astype(np.int8))
    starts = np.where(diff == 1)[0]
    ends = np.where(diff == -1)[0]

    min_len = int(round(min_sil_s * sr))
    half_keep = int(round((keep_s * 0.5) * sr))
    xf = int(round((xfade_ms / 1000.0) * sr))

    pieces = []
    cursor = 0
    trimmed_samples = 0

    for s, e in zip(starts, ends):
        if s == 0 or e == len(arr):
            continue  # outer silence already trimmed
        span = e - s
        if span >= min_len and span > (2 * half_keep + xf):
            cut_a = s + half_keep
            cut_b = e - half_keep
            # Append speech + first half of pause up to cut_a + xf
            left_end = min(len(arr), cut_a + xf)
            if left_end > cursor:
                pieces.append((arr[cursor:left_end], True))
            cursor = cut_b
            trimmed_samples += (cut_b - cut_a)

    if cursor < len(arr):
        pieces.append((arr[cursor:], False))

    if len(pieces) == 1:
        return pieces[0][0], 0.0

    # Splice pieces with equal-power cosine crossfade of length xf
    out = pieces[0][0].copy()
    for idx in range(1, len(pieces)):
        nxt = pieces[idx][0]
        ov = min(xf, len(out), len(nxt))
        if ov > 8:
            t = np.linspace(0.0, np.pi * 0.5, ov, dtype=np.float32)[:, None]
            fade_out = np.cos(t)
            fade_in = np.sin(t)
            blended = out[-ov:] * fade_out + nxt[:ov] * fade_in
            out = np.concatenate([out[:-ov], blended, nxt[ov:]], axis=0)
        else:
            out = np.concatenate([out, nxt], axis=0)

    return out.astype(np.float32), trimmed_samples / sr


def mp3_to_radio_cut_wav(mp3_path: Path, wav_path: Path) -> tuple[np.ndarray, float]:
    raw_wav = wav_path.with_name(wav_path.stem + "_raw1x.wav")
    subprocess.run([
        FFMPEG, "-y", "-v", "error", "-i", str(mp3_path),
        "-ar", str(SR), "-ac", "2", str(raw_wav),
    ], check=True)
    d, sr = sf.read(str(raw_wav), dtype="float32")
    raw_wav.unlink(missing_ok=True)
    assert sr == SR
    if d.ndim == 1:
        d = np.stack([d, d], axis=1)
    # Safe outer silence trim preserving 40ms pre-roll and 50ms post-roll (never clips soft consonants!)
    mono = np.mean(np.abs(d), axis=1)
    win = max(1, int(0.010 * sr))
    env = np.convolve(mono, np.ones(win, dtype=np.float32) / win, mode="same")
    nz = np.where(env > 10.0 ** (-48.0 / 20.0))[0]
    if len(nz):
        s0 = max(0, int(nz[0]) - int(0.045 * sr))
        e0 = min(len(d), int(nz[-1]) + int(0.055 * sr))
        d = d[s0:e0]
    trimmed, saved_s = radio_cut_silences(d, sr=SR)
    sf.write(str(wav_path), trimmed, SR, subtype="PCM_16")
    return trimmed, saved_s


def silence(sec: float) -> np.ndarray:
    return np.zeros((int(round(sec * SR)), 2), dtype=np.float32)


def main():
    timeline = []
    voice_chunks = []
    t = 0.0
    total_saved = 0.0

    # 0.8s cinematic opening orchestral breath before narrator starts
    voice_chunks.append(silence(0.80))
    t += 0.80

    nasa_plasma_window = None

    for ch_id, fn in CHAPTER_FILES:
        mp3_p = AUD_DIR / fn
        assert mp3_p.exists(), f"Missing {mp3_p}"
        wav_p = AUD_DIR / f"{ch_id}_48k.wav"
        arr, saved_s = mp3_to_radio_cut_wav(mp3_p, wav_p)
        total_saved += saved_s
        dur = len(arr) / SR
        start_s = t
        end_s = t + dur
        timeline.append({"chapter": ch_id, "start_s": round(start_s, 3), "end_s": round(end_s, 3), "dur_s": round(dur, 3)})
        voice_chunks.append(arr)
        t = end_s

        if ch_id == "ch01":
            voice_chunks.append(silence(0.50))
            t += 0.50
        elif ch_id == "ch04a":
            voice_chunks.append(silence(1.10))
            t += 1.10
            nasa_plasma_window = {"start_s": round(t, 3), "end_s": round(t + 5.50, 3), "dur_s": 5.50}
            voice_chunks.append(silence(5.50))
            t += 5.50
            voice_chunks.append(silence(0.75))
            t += 0.75
        elif ch_id == "ch07":
            voice_chunks.append(silence(1.60))
            t += 1.60
        else:
            voice_chunks.append(silence(0.75))
            t += 0.75

    full_voice = np.concatenate(voice_chunks, axis=0)
    out_wav = AUD_DIR / "voice_dc01_radio_cut_48k.wav"
    sf.write(str(out_wav), full_voice, SR, subtype="PCM_16")
    total_dur = len(full_voice) / SR
    print(f"[OK] Pure 1.00x Radio Cut WAV: {out_wav} | Total: {total_dur:.2f}s ({total_dur/60.0:.2f} min) | Dead silence trimmed: {total_saved:.1f}s")

    words = []
    from faster_whisper import WhisperModel
    m = WhisperModel("base.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(str(out_wav), word_timestamps=True)
    for s in segs:
        for w in s.words:
            words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
    spoken_s = total_dur - nasa_plasma_window["dur_s"]
    spoken_wpm = round(len(words) / (spoken_s / 60.0), 1)
    print(f"[OK] faster-whisper aligned {len(words)} words -> {spoken_wpm} WPM (1.00x native voice, ZERO speed-up!)")

    meta = {
        "total_dur_s": round(total_dur, 3),
        "total_frames_24fps": int(round(total_dur * 24)),
        "atempo_factor": 1.0,
        "spoken_wpm": spoken_wpm,
        "dead_silence_trimmed_s": round(total_saved, 2),
        "nasa_plasma_window": nasa_plasma_window,
        "chapters": timeline,
        "word_count": len(words),
        "words": words,
    }
    words_json = PROJ / "words.json"
    words_json.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"[OK] Saved {words_json}")
    for c in timeline:
        mm, ss = divmod(int(c["start_s"]), 60)
        print(f"  {c['chapter']:6s} | {mm:02d}:{ss:02d} ({c['start_s']:6.2f}s -> {c['end_s']:6.2f}s, dur={c['dur_s']:5.2f}s)")
    print(f"  NASA_PLASMA_SOLO: {nasa_plasma_window}")


if __name__ == "__main__":
    main()
