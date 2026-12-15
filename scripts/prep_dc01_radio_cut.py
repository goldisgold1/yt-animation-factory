"""
Stage 5 Radio Cut Assembly + Real NASA Ganymede Plasma-Wave Insert + Word-Level Alignment (words.json).
"""
import json
import os
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf

FFMPEG = r"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
REPO = Path(r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory")
PROJ = REPO / "niches" / "dizzy-cosmos" / "projects" / "DC-01-ganymede-largest-moon"
AUD_DIR = PROJ / "audio"
NASA_PLASMA = REPO / "studio" / "public" / "spacerace_assets" / "dc01_ganymede" / "galileo_ganymede_magnetosphere_1996.wav"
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


def mp3_to_trimmed_wav(mp3_path: Path, wav_path: Path, tempo: float = 1.27) -> np.ndarray:
    subprocess.run([
        FFMPEG, "-y", "-v", "error", "-i", str(mp3_path),
        "-af", f"silenceremove=start_periods=1:start_duration=0.05:start_threshold=-48dB,areverse,silenceremove=start_periods=1:start_duration=0.05:start_threshold=-48dB,areverse,atempo={tempo:.3f}",
        "-ar", str(SR), "-ac", "2", str(wav_path),
    ], check=True)
    d, sr = sf.read(str(wav_path), dtype="float32")
    assert sr == SR
    if d.ndim == 1:
        d = np.stack([d, d], axis=1)
    return d


def silence(sec: float) -> np.ndarray:
    return np.zeros((int(round(sec * SR)), 2), dtype=np.float32)


def main():
    timeline = []
    voice_chunks = []
    t = 0.0

    # 0.8s cinematic opening orchestral breath before narrator starts
    voice_chunks.append(silence(0.80))
    t += 0.80

    nasa_plasma_window = None

    for ch_id, fn in CHAPTER_FILES:
        mp3_p = AUD_DIR / fn
        assert mp3_p.exists(), f"Missing {mp3_p}"
        wav_p = AUD_DIR / f"{ch_id}_48k.wav"
        arr = mp3_to_trimmed_wav(mp3_p, wav_p)
        dur = len(arr) / SR
        start_s = t
        end_s = t + dur
        timeline.append({"chapter": ch_id, "start_s": round(start_s, 3), "end_s": round(end_s, 3), "dur_s": round(dur, 3)})
        voice_chunks.append(arr)
        t = end_s

        if ch_id == "ch01":
            # Tight momentum into Ch02 (zero double-intro pause)
            voice_chunks.append(silence(0.55))
            t += 0.55
        elif ch_id == "ch04a":
            # 1.2s pure vacuum silence -> 5.5s REAL NASA Ganymede plasma-wave audio solo -> 0.85s breath
            voice_chunks.append(silence(1.20))
            t += 1.20
            nasa_plasma_window = {"start_s": round(t, 3), "end_s": round(t + 5.50, 3), "dur_s": 5.50}
            voice_chunks.append(silence(5.50))  # Voice track stays silent; master_dc01_audio places real NASA audio here!
            t += 5.50
            voice_chunks.append(silence(0.85))
            t += 0.85
        elif ch_id == "ch07":
            # 1.8s clean fade-to-black tail
            voice_chunks.append(silence(1.80))
            t += 1.80
        else:
            voice_chunks.append(silence(0.95))
            t += 0.95

    full_voice = np.concatenate(voice_chunks, axis=0)
    out_wav = AUD_DIR / "voice_dc01_radio_cut_48k.wav"
    sf.write(str(out_wav), full_voice, SR, subtype="PCM_16")
    total_dur = len(full_voice) / SR
    print(f"[OK] Radio Cut WAV: {out_wav} | Total Duration: {total_dur:.2f}s ({total_dur/60.0:.2f} min)")

    # Extract exact word timestamps via faster-whisper
    words = []
    try:
        from faster_whisper import WhisperModel
        m = WhisperModel("base.en", device="cpu", compute_type="int8")
        segs, _ = m.transcribe(str(out_wav), word_timestamps=True)
        for s in segs:
            for w in s.words:
                words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
        print(f"[OK] faster-whisper aligned {len(words)} words")
    except Exception as e:
        print(f"[WARN] faster-whisper failed: {e}")

    meta = {
        "total_dur_s": round(total_dur, 3),
        "total_frames_24fps": int(round(total_dur * 24)),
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
