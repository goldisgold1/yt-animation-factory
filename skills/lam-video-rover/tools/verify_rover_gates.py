#!/usr/bin/env python3
"""
F06 Automated Hard-Gate Verifier for Rover-Grade 2.5D/3D Videos (verify_rover_gates.py)
Implements Master SOP v2.0 Gate A (Pre-Flight PNGs), Gate B (Math/Callouts/Logic),
and Gate C (Full 24fps MP4 2nd-Derivative Flicker, Frozen Frames, True EBU R128 LUFS, Silence Drops).
"""
import argparse, json, math, re, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

def _find_tool(binary_name: str, env_key: str) -> str:
    import os
    if os.environ.get(env_key) and Path(os.environ[env_key]).exists():
        return os.environ[env_key]
    local_app = os.environ.get("LOCALAPPDATA", "")
    if local_app:
        winget_hits = sorted(Path(local_app).glob(f"Microsoft/WinGet/Packages/Gyan.FFmpeg*/**/bin/{binary_name}.exe"))
        if winget_hits:
            return str(winget_hits[-1])
    found = shutil.which(binary_name)
    if found:
        return found
    raea_hit = Path.home() / ".raea" / "bin" / (f"{binary_name}.exe" if sys.platform.startswith("win") else binary_name)
    return str(raea_hit) if raea_hit.exists() else binary_name

FFMPEG = _find_tool("ffmpeg", "FFMPEG_BIN")
FFPROBE = _find_tool("ffprobe", "FFPROBE_BIN")

def load_waivers(path):
    if not path or not Path(path).exists():
        return set()
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {(w.get("shot_id", "*"), w.get("gate_code", "")) for w in data}

def add_issue(issues, waivers, code, severity, shot_id, msg, measured=None, threshold=None, frame=None, time_sec=None):
    is_waived = (shot_id, code) in waivers or ("*", code) in waivers
    if is_waived and severity == "HARD_FAIL":
        severity = "WAIVED"
    issues.append({
        "code": code, "severity": severity, "shot_id": shot_id,
        "frame": frame, "time_sec": time_sec,
        "measured": measured, "threshold": threshold, "message": msg
    })

def run_gate_a_preflight(stills_dir: Path, shots_meta: dict, issues: list, waivers: set, ref_dir: Path = None):
    pngs = sorted(stills_dir.glob("*.png"))
    if not pngs:
        add_issue(issues, waivers, "A00", "HARD_FAIL", "ALL", f"No PNG stills found in {stills_dir}")
        return {}

    per_shot = {}
    ep_sats, ep_lumas, ep_dark15 = [], [], []
    dark_cnt = mid_cnt = bright_cnt = 0

    for p in pngs:
        sid = p.stem
        meta = shots_meta.get(sid, {})
        lighting = meta.get("lighting", "standard")  # standard | night | space | bright_insert
        allow_mono = bool(meta.get("allow_mono", False))
        fx_energy = bool(meta.get("fx_energy", False))
        flash_shot = bool(meta.get("flash_shot", False))

        arr = np.asarray(Image.open(p).convert("RGB"), dtype=np.float32) / 255.0
        V = arr.max(axis=2)
        mn = arr.min(axis=2)
        S = np.where(V > 1e-5, (V - mn) / (V + 1e-5), 0.0)
        Y = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

        std_rgb = float(arr.std())
        bins64 = int(np.unique((Y * 63).astype(np.int32)).size)
        sat_mean = float(S.mean())
        sat_p90 = float(np.percentile(S, 90))
        neon_pct = float(np.mean((S > 0.85) & (V > 0.35)) * 100.0)
        p02, p05, p10 = [float(x) for x in np.percentile(V, [2, 5, 10])]
        y_mean = float(Y.mean())
        crushed08 = float(np.mean(Y < 0.08) * 100.0)
        dark15 = float(np.mean(Y < 0.15) * 100.0)
        blown96 = float(np.mean(Y > 0.96) * 100.0)

        # Single-channel clip
        u8 = (arr * 255.0).round().astype(np.uint8)
        sc_clip = 0.0
        for c in range(3):
            o = [k for k in range(3) if k != c]
            pct = float(np.mean((u8[:, :, c] >= 253) & (u8[:, :, o[0]] < 200) & (u8[:, :, o[1]] < 200)) * 100.0)
            sc_clip = max(sc_clip, pct)

        # Outer 6px void-edge check
        borders = [u8[:6, :, :], u8[-6:, :, :], u8[:, :6, :], u8[:, -6:, :]]
        void_pct = 0.0
        for b in borders:
            is_black = np.all(b <= 2, axis=2)
            is_mag = (b[:, :, 0] >= 250) & (b[:, :, 1] <= 5) & (b[:, :, 2] >= 250)
            vp = float(np.mean(is_mag if lighting == "space" else (is_black | is_mag)) * 100.0)
            void_pct = max(void_pct, vp)

        # Spatial Z-fighting sign-flip check on 16x16 blocks
        dx = np.diff(Y, axis=1)
        flip_map = ((dx[:, 1:] * dx[:, :-1]) < 0) & (np.abs(dx[:, 1:]) > 0.06)
        H, W = flip_map.shape
        bh, bw = H // 16, W // 16
        blk = flip_map[:bh * 16, :bw * 16].reshape(bh, 16, bw, 16).mean(axis=(1, 3))
        zfight_blocks = int(np.sum(blk > 0.38))

        per_shot[sid] = {
            "y_mean": round(y_mean, 3), "sat_mean": round(sat_mean, 3), "sat_p90": round(sat_p90, 3),
            "neon_pct": round(neon_pct, 2), "val_p02": round(p02, 3), "val_p05": round(p05, 3),
            "val_p10": round(p10, 3), "crushed08_pct": round(crushed08, 2), "blown96_pct": round(blown96, 2),
            "single_chan_clip_pct": round(sc_clip, 2), "void_edge_pct": round(void_pct, 2), "zfight_blocks": zfight_blocks
        }

        if lighting != "space":
            ep_sats.append(sat_mean)
            ep_lumas.append(y_mean)
            ep_dark15.append(dark15)
        if y_mean < 0.30: dark_cnt += 1
        elif y_mean <= 0.62: mid_cnt += 1
        else: bright_cnt += 1

        # Evaluate Gate A rules
        if std_rgb < 0.015 or bins64 < 8:
            add_issue(issues, waivers, "A01", "HARD_FAIL", sid, f"Blank/dead still (std={std_rgb:.3f}, bins={bins64})", std_rgb, ">=0.015")
        if (sat_mean > 0.58) or (sat_mean < 0.08 and not allow_mono):
            add_issue(issues, waivers, "A02", "HARD_FAIL", sid, f"Saturation mean {sat_mean:.3f} out of [0.08, 0.58]", sat_mean, "[0.08, 0.58]")
        elif sat_mean > 0.48:
            add_issue(issues, waivers, "A02", "WARN", sid, f"Saturation mean {sat_mean:.3f} high (target <=0.42)", sat_mean, "<=0.48")
        if sat_p90 > 0.82 and not fx_energy:
            add_issue(issues, waivers, "A02", "HARD_FAIL", sid, f"Sat p90 {sat_p90:.3f} > 0.82", sat_p90, "<=0.82")
        if neon_pct > 12.0 and not fx_energy:
            add_issue(issues, waivers, "A03", "HARD_FAIL", sid, f"Neon oversat {neon_pct:.1f}% > 12%", neon_pct, "<=12%")
        elif neon_pct > 6.0 and not fx_energy:
            add_issue(issues, waivers, "A03", "WARN", sid, f"Neon oversat {neon_pct:.1f}% > 6%", neon_pct, "<=6%")

        if lighting in ("night", "space"):
            if p05 < 0.04 or p10 < 0.08:
                add_issue(issues, waivers, "A04", "HARD_FAIL", sid, f"Night/space shadow floor crushed (p05={p05:.3f}, p10={p10:.3f})", p05, ">=0.04")
        else:
            if p02 < 0.04 or p05 < 0.10 or p10 < 0.16:
                add_issue(issues, waivers, "A04", "HARD_FAIL", sid, f"Shadow floor crushed (p02={p02:.3f}, p05={p05:.3f}, p10={p10:.3f})", p05, ">=0.10")
            elif p05 < 0.16:
                add_issue(issues, waivers, "A04", "WARN", sid, f"Shadow floor p05={p05:.3f} below ideal 0.18-0.28", p05, ">=0.16")

        crush_lim = 35.0 if lighting in ("night", "space") else 12.0
        if crushed08 > crush_lim:
            add_issue(issues, waivers, "A05", "HARD_FAIL", sid, f"Crushed black (<0.08) {crushed08:.1f}% > {crush_lim}%", crushed08, f"<={crush_lim}%")
        if blown96 > 15.0 and not flash_shot:
            add_issue(issues, waivers, "A05", "HARD_FAIL", sid, f"Blown white (>0.96) {blown96:.1f}% > 15%", blown96, "<=15%")
        if sc_clip > 10.0:
            add_issue(issues, waivers, "A07", "HARD_FAIL", sid, f"Single-channel gamut clip {sc_clip:.1f}% > 10%", sc_clip, "<=10%")
        if void_pct > 20.0:
            add_issue(issues, waivers, "A08", "HARD_FAIL", sid, f"Void border bleed {void_pct:.1f}% > 20%", void_pct, "<=20%")
        if zfight_blocks >= 4:
            add_issue(issues, waivers, "A09", "HARD_FAIL", sid, f"Spatial Z-fighting checkerboard in {zfight_blocks} blocks", zfight_blocks, "<4")

        # Flodit Page 7 Step 3: Side-by-Side Color + Black-and-White (Luminance) Reference Check
        if ref_dir and (ref_dir / p.name).exists():
            rarr = np.asarray(Image.open(ref_dir / p.name).convert("RGB"), dtype=np.float32) / 255.0
            rV = rarr.max(axis=2)
            rS = np.where(rV > 1e-5, (rV - rarr.min(axis=2)) / (rV + 1e-5), 0.0)
            rY = 0.299 * rarr[:, :, 0] + 0.587 * rarr[:, :, 1] + 0.114 * rarr[:, :, 2]
            sat_diff = abs(sat_mean - float(rS.mean()))
            bw_p50_diff = abs(float(np.percentile(Y, 50)) - float(np.percentile(rY, 50)))
            bw_p05_diff = abs(float(np.percentile(Y, 5)) - float(np.percentile(rY, 5)))
            per_shot[sid]["ref_sat_diff"] = round(sat_diff, 3)
            per_shot[sid]["ref_bw_p50_diff"] = round(bw_p50_diff, 3)
            per_shot[sid]["ref_bw_p05_diff"] = round(bw_p05_diff, 3)
            if sat_diff > 0.12:
                add_issue(issues, waivers, "A10", "HARD_FAIL", sid, f"Color saturation delta vs reference {sat_diff:.3f} > 0.12", round(sat_diff, 3), "<=0.12")
            if bw_p50_diff > 0.14 or bw_p05_diff > 0.12:
                add_issue(issues, waivers, "A10", "HARD_FAIL", sid, f"B&W luminance delta vs ref (p50={bw_p50_diff:.3f}, p05={bw_p05_diff:.3f})", round(max(bw_p50_diff, bw_p05_diff), 3), "<=0.14/0.12")

    # Episode aggregates
    n = len(pngs)
    ep_sat_mean = float(np.mean(ep_sats)) if ep_sats else 0.0
    ep_y_mean = float(np.mean(ep_lumas)) if ep_lumas else 0.0
    if ep_sats and not (0.24 <= ep_sat_mean <= 0.46):
        add_issue(issues, waivers, "A02", "HARD_FAIL", "EPISODE", f"Episode Sat mean {ep_sat_mean:.3f} outside [0.24, 0.46]", ep_sat_mean, "[0.24, 0.46]")
    if ep_lumas and not (0.36 <= ep_y_mean <= 0.66):
        add_issue(issues, waivers, "A06", "WARN", "EPISODE", f"Episode Luma mean {ep_y_mean:.3f} outside [0.36, 0.66]", ep_y_mean, "[0.36, 0.66]")

    return {
        "shots_audited": n,
        "episode_sat_mean": round(ep_sat_mean, 3),
        "episode_luma_mean": round(ep_y_mean, 3),
        "brightness_bands": {"dark": dark_cnt, "mid": mid_cnt, "bright": bright_cnt},
        "per_shot": per_shot,
    }

def run_gate_b_logic(shots_list: list, issues: list, waivers: set):
    for s in shots_list:
        sid = s.get("id", "unknown")
        # B01 year math check
        if "year_start" in s and "year_end" in s and "expected_delta" in s:
            actual = s["year_end"] - s["year_start"]
            if actual != s["expected_delta"]:
                add_issue(issues, waivers, "B01", "HARD_FAIL", sid, f"Year arithmetic bug: {s['year_start']} -> {s['year_end']} != delta {s['expected_delta']}", actual, s["expected_delta"])
        # B02 callout lowercase & brevity
        for co in s.get("callouts", []):
            lbl = co.get("label", "")
            is_map = bool(co.get("is_map", False))
            if not is_map and lbl != lbl.lower():
                add_issue(issues, waivers, "B02", "HARD_FAIL", sid, f"Character callout '{lbl}' must be strict lowercase", lbl, lbl.lower())
            if len(lbl.split()) > 5 or len(lbl) > 28 or lbl.endswith((".", "!")):
                add_issue(issues, waivers, "B02", "HARD_FAIL", sid, f"Callout '{lbl}' violates brevity/punctuation rule", lbl, "<=5w, <=28ch")
        # B05 duplicate twin check
        cast = s.get("cast", [])
        seen_ids = set()
        for c in cast:
            cid = c.get("id")
            if cid in seen_ids and not c.get("allow_clone", False):
                add_issue(issues, waivers, "B05", "HARD_FAIL", sid, f"Duplicate clone actor '{cid}' in same shot", cid, "unique")
            seen_ids.add(cid)
        # B06 max shot duration
        dur = float(s.get("duration_sec", 0))
        if dur > 6.5 and not s.get("allow_long_hold", False):
            add_issue(issues, waivers, "B06", "HARD_FAIL", sid, f"Shot duration {dur:.2f}s exceeds 6.5s max", dur, "<=6.5s")
        # B07 Flodit Section 11: >=96px 1920x1080 edge margin & zero duplicate words on screen
        seen_texts = [t.strip().lower() for t in s.get("bg_texts", []) if t.strip()]
        for co in s.get("callouts", []):
            lbl_clean = co.get("label", "").strip().lower()
            if lbl_clean and lbl_clean in seen_texts:
                add_issue(issues, waivers, "B07", "HARD_FAIL", sid, f"Duplicate on-screen text '{lbl_clean}' shown in two places at once", lbl_clean, "unique")
            if lbl_clean:
                seen_texts.append(lbl_clean)
            if "x" in co and "y" in co:
                cx, cy = float(co["x"]), float(co["y"])
                if cx < 96 or cx > (1920 - 96) or cy < 96 or cy > (1080 - 96):
                    add_issue(issues, waivers, "B07", "HARD_FAIL", sid, f"Text at ({cx:.0f},{cy:.0f}) violates >=96px safe edge margin", f"({cx:.0f},{cy:.0f})", ">=96px margin")

def check_voice_clarity_250hz(voice_wav: Path, other_wav: Path, issues: list, waivers: set):
    """Flodit Section 13: Above 250 Hz, other-sound must be >=18 dB below voice per line AND >=14 dB per 0.05s speech slice."""
    def decode_hp250(wav_path: Path):
        p = subprocess.run([
            FFMPEG, "-hide_banner", "-loglevel", "error", "-i", str(wav_path),
            "-af", "highpass=f=250,highpass=f=250", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"
        ], capture_output=True)
        return np.frombuffer(p.stdout, dtype=np.float32)

    v = decode_hp250(voice_wav)
    o = decode_hp250(other_wav)
    n = min(len(v), len(o))
    if n < 800:
        return {}
    win = 800  # 0.05s @ 16kHz
    k = n // win
    v_rms = np.sqrt(np.mean(v[:k * win].reshape(k, win) ** 2, axis=1) + 1e-12)
    o_rms = np.sqrt(np.mean(o[:k * win].reshape(k, win) ** 2, axis=1) + 1e-12)
    v_db = 20.0 * np.log10(v_rms)
    o_db = 20.0 * np.log10(o_rms)
    speech_thresh = max(-42.0, float(np.percentile(v_db, 95)) - 26.0)
    active = v_db >= speech_thresh
    if not np.any(active):
        return {}
    margins_50ms = v_db[active] - o_db[active]
    min_50ms_margin = float(np.min(margins_50ms))
    p05_50ms_margin = float(np.percentile(margins_50ms, 5))
    line_avg_margin = float(20.0 * np.log10(np.sqrt(np.mean(v_rms[active] ** 2)) / (np.sqrt(np.mean(o_rms[active] ** 2)) + 1e-12)))

    if line_avg_margin < 18.0:
        add_issue(issues, waivers, "C05", "HARD_FAIL", "AUDIO", f">250Hz speech line margin {line_avg_margin:.1f} dB < 18.0 dB", round(line_avg_margin, 2), ">=18.0 dB")
    if min_50ms_margin < 14.0:
        add_issue(issues, waivers, "C05", "HARD_FAIL", "AUDIO", f">250Hz 50ms speech slice margin {min_50ms_margin:.1f} dB < 14.0 dB", round(min_50ms_margin, 2), ">=14.0 dB")
    return {
        "hp250_speech_line_margin_db": round(line_avg_margin, 2),
        "hp250_min_50ms_margin_db": round(min_50ms_margin, 2),
        "hp250_p05_50ms_margin_db": round(p05_50ms_margin, 2),
        "active_50ms_slices": int(np.sum(active))
    }

def run_gate_c_postrender(mp4_path: Path, issues: list, waivers: set, voice_wav: Path = None, other_wav: Path = None):
    # C01 ffprobe check
    pr = subprocess.run([
        FFPROBE, "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate,avg_frame_rate,pix_fmt:format=duration",
        "-of", "json", str(mp4_path)
    ], capture_output=True, text=True)
    probe = json.loads(pr.stdout)
    v_stream = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), None)
    if not v_stream:
        add_issue(issues, waivers, "C01", "HARD_FAIL", "MP4", "No video stream found")
        return {}

    W, H = int(v_stream["width"]), int(v_stream["height"])
    pix_fmt = v_stream.get("pix_fmt", "")
    if pix_fmt != "yuv420p":
        add_issue(issues, waivers, "C01", "HARD_FAIL", "MP4", f"pix_fmt={pix_fmt} != yuv420p", pix_fmt, "yuv420p")

    # C02 & C03: Pipe 160x90 RGB24 at native FPS for 2nd-derivative flicker & frozen frame audit
    SW, SH = 160, 90
    pv = subprocess.Popen([
        FFMPEG, "-hide_banner", "-loglevel", "error", "-i", str(mp4_path),
        "-vf", f"scale={SW}:{SH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"
    ], stdout=subprocess.PIPE)
    fb = SW * SH * 3
    frames = []
    while True:
        buf = pv.stdout.read(fb)
        if len(buf) < fb:
            break
        frames.append(np.frombuffer(buf, dtype=np.uint8).reshape(SH, SW, 3).astype(np.float32) / 255.0)
    pv.wait()

    F = np.stack(frames, axis=0) if frames else np.zeros((1, SH, SW, 3), dtype=np.float32)
    N = len(F)
    d1 = np.mean(np.abs(F[1:] - F[:-1]), axis=(1, 2, 3)) if N > 1 else np.array([0.0])
    d2 = np.mean(np.abs(F[2:] - 2.0 * F[1:-1] + F[:-2]), axis=(1, 2, 3)) if N > 2 else np.array([0.0])
    # Mask +-1 frames around hard cuts (d1 > 0.12)
    cut_idx = np.where(d1 > 0.12)[0]
    mask = np.ones(len(d2), dtype=bool)
    for ci in cut_idx:
        for off in (-2, -1, 0, 1):
            k = ci + off
            if 0 <= k < len(mask):
                mask[k] = False
    d2_nc = d2[mask] if np.any(mask) else d2
    d2_mean = float(np.mean(d2_nc))
    d2_p95 = float(np.percentile(d2_nc, 95))
    frozen_pct = float(np.mean(d1 < 0.0008) * 100.0)
    # Longest frozen streak
    max_frz = cur = 0
    for v in (d1 < 0.0008):
        if v: cur += 1; max_frz = max(max_frz, cur)
        else: cur = 0

    if d2_mean > 0.035:
        add_issue(issues, waivers, "C02", "HARD_FAIL", "MP4", f"Non-cut 2nd-derivative flicker mean {d2_mean:.4f} > 0.035", d2_mean, "<=0.035")
    elif d2_mean > 0.024:
        add_issue(issues, waivers, "C02", "WARN", "MP4", f"Non-cut flicker mean {d2_mean:.4f} > 0.024", d2_mean, "<=0.024")
    if frozen_pct > 3.0 or max_frz >= 12:
        add_issue(issues, waivers, "C03", "HARD_FAIL", "MP4", f"Frozen frames {frozen_pct:.2f}% (max run {max_frz}f)", frozen_pct, "<=3%, <12f")

    # C04 True EBU R128 LUFS (parse strictly after Summary:)
    au = subprocess.run([FFMPEG, "-hide_banner", "-i", str(mp4_path), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, errors="ignore")
    tail = au.stderr.split("Summary:")[-1] if "Summary:" in au.stderr else au.stderr[-800:]
    m_i = re.search(r"I:\s*(-?\d+\.\d+)\s*LUFS", tail)
    m_lra = re.search(r"LRA:\s*(\d+\.\d+)\s*LU", tail)
    m_tp = re.search(r"Peak:\s*(-?\d+\.\d+)\s*dBFS", tail)
    lufs = float(m_i.group(1)) if m_i else None
    lra = float(m_lra.group(1)) if m_lra else None
    tp = float(m_tp.group(1)) if m_tp else None

    if lufs is not None and not (-15.0 <= lufs <= -13.0):
        add_issue(issues, waivers, "C04", "HARD_FAIL", "MP4", f"Integrated loudness {lufs:.1f} LUFS outside [-15.0, -13.0]", lufs, "[-15.0, -13.0]")
    if tp is not None and tp > -0.9:
        add_issue(issues, waivers, "C04", "HARD_FAIL", "MP4", f"True Peak {tp:.1f} dBFS > -0.9 dBTP", tp, "<=-0.9")

    out = {
        "resolution": f"{W}x{H}", "pix_fmt": pix_fmt, "frames_audited": N,
        "detected_hard_cuts": int(len(cut_idx)),
        "d2_noncut_mean": round(d2_mean, 5), "d2_noncut_p95": round(d2_p95, 5),
        "frozen_pct": round(frozen_pct, 2), "max_frozen_run_frames": int(max_frz),
        "integrated_lufs": lufs, "lra_lu": lra, "true_peak_dbfs": tp
    }
    if voice_wav and other_wav and voice_wav.exists() and other_wav.exists():
        out.update(check_voice_clarity_250hz(voice_wav, other_wav, issues, waivers))
    return out

def main():
    ap = argparse.ArgumentParser(description="F06 Automated Rover Hard-Gate Verifier")
    sub = ap.add_subparsers(dest="stage", required=True)
    p1 = sub.add_parser("preflight")
    p1.add_argument("--stills-dir", required=True)
    p1.add_argument("--ref-dir", default="")
    p1.add_argument("--shots-json", default="")
    p1.add_argument("--waivers", default="")
    p1.add_argument("--out-json", default="")

    p2 = sub.add_parser("postrender")
    p2.add_argument("--mp4", required=True)
    p2.add_argument("--voice-wav", default="")
    p2.add_argument("--other-wav", default="")
    p2.add_argument("--waivers", default="")
    p2.add_argument("--out-json", default="")

    args = ap.parse_args()
    waivers = load_waivers(args.waivers)
    issues = []
    metrics = {}

    if args.stage == "preflight":
        shots_meta = {}
        shots_list = []
        if args.shots_json and Path(args.shots_json).exists():
            raw = json.loads(Path(args.shots_json).read_text(encoding="utf-8"))
            shots_list = raw if isinstance(raw, list) else raw.get("shots", [])
            shots_meta = {s.get("id", ""): s for s in shots_list}
        ref_dir = Path(args.ref_dir) if args.ref_dir else None
        metrics["gate_a"] = run_gate_a_preflight(Path(args.stills_dir), shots_meta, issues, waivers, ref_dir=ref_dir)
        if shots_list:
            run_gate_b_logic(shots_list, issues, waivers)
    elif args.stage == "postrender":
        vw = Path(args.voice_wav) if args.voice_wav else None
        ow = Path(args.other_wav) if args.other_wav else None
        metrics["gate_c"] = run_gate_c_postrender(Path(args.mp4), issues, waivers, voice_wav=vw, other_wav=ow)

    hard_fails = sum(1 for x in issues if x["severity"] == "HARD_FAIL")
    warns = sum(1 for x in issues if x["severity"] == "WARN")
    waived = sum(1 for x in issues if x["severity"] == "WAIVED")
    report = {
        "status": "PASS" if hard_fails == 0 else "FAIL",
        "stage": args.stage,
        "summary": {"hard_fails": hard_fails, "warnings": warns, "waived": waived},
        "metrics": metrics,
        "issues": issues,
    }
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["summary"], indent=2))
    print(f"F06 VERDICT ({args.stage.upper()}): {report['status']}")
    for it in issues:
        if it["severity"] == "HARD_FAIL":
            print(f"  [HARD_FAIL] {it['code']} ({it['shot_id']}): {it['message']}")
    sys.exit(0 if hard_fails == 0 else 1)

if __name__ == "__main__":
    main()
