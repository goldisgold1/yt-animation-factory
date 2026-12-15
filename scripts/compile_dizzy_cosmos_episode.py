"""
Permanent Sentence-Locked Episode Compiler for Dizzy Cosmos (@DizzyCosmos).
Reads 02-SHOT-LIST-<ID>.json and compiles:
1. Frame-accurate (24/1 CFR) segments with +overlap tail frames so xfade causes ZERO timeline drift.
2. Signature 2D-07 3-tier animated wipe lower-thirds (vertical golden accent bar + tracked kicker + bold condensed title + subtitle, zero HUD boxes, zero long horizontal lines).
3. Two-tier associative FFmpeg xfade transitions (fade dissolves + fadeblack act resets).
4. Unified single-stream 1080p24 High@L4.1 BT.709 tv +faststart H.264 + 256k AAC broadcast master.
5. Assembly manifest + 16-spot 1080p & 360px mobile QA sheets (sampling lower-thirds, 2D planets, 3D paper, moving NASA/ESA B-roll, and Cycles 3D).
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, r"C:\Users\Administrator\.gemini\config\skills\recreate-animation-style\tools")
import extract_negative_style_budget as ensb

FFMPEG = ensb.FFMPEG
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
FPS = 24
NORM = "scale=1920:1080:in_range=auto:out_range=tv:out_color_matrix=bt709,setsar=1,fps=24,format=yuv420p"
SEG_ENC = [
    "-c:v", "libx264", "-preset", "superfast", "-crf", "15", "-pix_fmt", "yuv420p",
    "-r", "24", "-fps_mode", "cfr",
    "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
]
FINAL_VENC = [
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
    "-profile:v", "high", "-level:v", "4.1", "-pix_fmt", "yuv420p",
    "-r", "24", "-fps_mode", "cfr", "-g", "48", "-bf", "2",
    "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
]
AENC = ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2"]


def probe_dur(src: Path) -> float:
    out = subprocess.check_output([
        FFPROBE, "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(src),
    ]).decode("utf-8").strip()
    return float(out)


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for p in candidates:
        fp = Path(p)
        if fp.exists():
            return ImageFont.truetype(str(fp), size)
    return ImageFont.load_default()


def render_lower_third_sequence(lt: dict, total_frames: int, out_dir: Path) -> tuple[Path, int, int]:
    """
    Renders a crisp 980x156 RGBA PNG sequence for the animated 2D-07 wipe lower-third.
    Zero boxes, zero long horizontal lines, smooth cubic wipe-in and wipe-out.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    W, H = 980, 156
    f_kicker = load_font([r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\lucon.ttf", r"C:\Windows\Fonts\segoeuib.ttf"], 17)
    f_title = load_font([r"C:\Windows\Fonts\bahnschrift.ttf", r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"], 46)
    f_sub = load_font([r"C:\Windows\Fonts\seguisb.ttf", r"C:\Windows\Fonts\segoeui.ttf"], 21)

    delay_f = max(0, int(round(float(lt.get("delay_s", 0.5)) * FPS)))
    dur_f = max(36, int(round(float(lt.get("dur_s", 4.8)) * FPS)))
    end_f = min(total_frames, delay_f + dur_f)

    # Pre-build static full lower-third text canvas + soft legibility shadow (no box!)
    base_text = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    td = ImageDraw.Draw(base_text)

    kicker = str(lt["kicker"]).upper()
    title = str(lt["title"]).upper()
    sub = str(lt["sub"]).upper()

    for dx, dy in ((0, 2), (2, 2), (0, 0)):
        sd.text((30 + dx, 14 + dy), kicker, font=f_kicker, fill=(0, 0, 0, 210))
        sd.text((28 + dx, 38 + dy), title, font=f_title, fill=(0, 0, 0, 225))
        sd.text((30 + dx, 96 + dy), sub, font=f_sub, fill=(0, 0, 0, 210))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=3.2))
    base_full = Image.alpha_composite(shadow, base_text)
    td2 = ImageDraw.Draw(base_full)
    td2.text((30, 14), kicker, font=f_kicker, fill=(255, 184, 0, 255))
    td2.text((28, 38), title, font=f_title, fill=(255, 255, 255, 255))
    td2.text((30, 96), sub, font=f_sub, fill=(214, 226, 242, 245))

    blank = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for f in range(total_frames):
        fp = out_dir / f"lt_{f:04d}.png"
        if f < delay_f or f >= end_f:
            blank.save(fp, compress_level=1)
            continue
        rel = f - delay_f
        rem = end_f - f
        # Bar vertical wipe (0..8 frames in, 8..0 frames out)
        bar_p = ease_out_cubic(min(rel / 8.0, rem / 10.0))
        # Text horizontal wipe + subtle 18px slide (rel 3..16 frames in, rem 12..0 frames out)
        txt_in = ease_out_cubic((rel - 2.0) / 14.0)
        txt_out = ease_out_cubic(rem / 11.0)
        txt_p = min(txt_in, txt_out)

        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if txt_p > 0.01:
            reveal_w = max(1, int(round((W - 24) * txt_p)))
            slide_dx = int(round((1.0 - txt_in) * -18.0))
            cropped = base_full.crop((24, 0, 24 + reveal_w, H))
            if txt_out < 0.999:
                r, g, b, a = cropped.split()
                a = a.point(lambda v: int(v * txt_out))
                cropped = Image.merge("RGBA", (r, g, b, a))
            canvas.alpha_composite(cropped, (24 + max(-18, slide_dx), 0))

        if bar_p > 0.01:
            bh = max(2, int(round(112 * bar_p)))
            cd = ImageDraw.Draw(canvas)
            cd.rectangle([8, 14, 13, 14 + bh], fill=(255, 184, 0, int(255 * min(1.0, bar_p * 1.3))))

        canvas.save(fp, compress_level=1)

    return out_dir / "lt_%04d.png", 92, 836


def render_shot_segment(shot: dict, n_frames: int, dst: Path, work_dir: Path) -> Path:
    src = Path(shot["source"])
    kind = shot["kind"]
    params = shot.get("params", {})
    lt = shot.get("lower_third")
    dur_s = n_frames / FPS
    font_credit = "C\\:/Windows/Fonts/segoeui.ttf"

    vf_chain = []
    input_args = []

    if kind == "ken_burns":
        mode = params.get("mode", "in")
        if mode == "in":
            z_expr = f"1.04+0.12*on/{n_frames}"
            x_expr, y_expr = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
        elif mode == "out":
            z_expr = f"1.16-0.12*on/{n_frames}"
            x_expr, y_expr = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
        elif mode == "pan_left":
            z_expr = "1.22"
            x_expr, y_expr = f"(iw-iw/zoom)*(0.25+0.50*on/{n_frames})", "ih*0.35-(ih/zoom/2)"
        elif mode == "pan_right":
            z_expr = "1.26"
            x_expr, y_expr = f"(iw-iw/zoom)*(0.75-0.50*on/{n_frames})", "ih*0.62-(ih/zoom/2)"
        else:
            z_expr = f"1.18+0.18*on/{n_frames}"
            x_expr, y_expr = "iw*0.54-(iw/zoom/2)", "ih*0.44-(ih/zoom/2)"

        input_args = ["-framerate", "24", "-loop", "1", "-i", str(src)]
        vf_chain.append(
            f"scale=2400:-2,pad=max(iw\\,2400):max(ih\\,1350):(ow-iw)/2:(oh-ih)/2:black,"
            f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={n_frames}:s=1920x1080:fps=24"
        )
    elif kind == "video_broll":
        ss = float(params.get("ss", 0.0))
        max_src = params.get("src_dur")
        if max_src is not None:
            avail = float(max_src)
            input_args = ["-ss", f"{ss:.3f}", "-t", f"{avail:.3f}", "-i", str(src)]
            if avail < dur_s + 0.06:
                ratio = (dur_s + 0.08) / avail
                vf_chain.append(f"setpts={ratio:.5f}*PTS")
        else:
            input_args = ["-ss", f"{ss:.3f}", "-i", str(src)]
    elif kind == "video_2d":
        src_dur = probe_dur(src)
        assert src_dur >= dur_s - 0.05, f"2D clip {src.name} ({src_dur:.2f}s) shorter than needed {dur_s:.2f}s!"
        input_args = ["-i", str(src)]
    else:  # video_3d
        ss = float(params.get("ss", 0.0))
        src_dur = probe_dur(src)
        avail = max(0.2, src_dur - ss)
        input_args = ["-ss", f"{ss:.3f}", "-i", str(src)]
        if avail < dur_s + 0.06:
            ratio = (dur_s + 0.08) / avail
            vf_chain.append(f"setpts={ratio:.5f}*PTS")
        zoom = float(params.get("zoom", 1.0))
        if zoom > 1.005:
            zw = int(round(1920 * zoom)) // 2 * 2
            zh = int(round(1080 * zoom)) // 2 * 2
            vf_chain.append(f"scale={zw}:{zh},crop=1920:1080")

    vf_chain.append(NORM)

    credit = params.get("credit")
    if credit:
        cred_esc = str(credit).replace("\\", "\\\\").replace(":", "\\:").replace("'", "")
        yc = 1032 if lt else 1024
        vf_chain.append(f"drawtext=fontfile='{font_credit}':text='{cred_esc}':x=92:y={yc}:fontsize=19:fontcolor=white@0.62")

    fin = float(params.get("fade_in", 0.0))
    fout = float(params.get("fade_out", 0.0))
    if fin > 0:
        vf_chain.append(f"fade=t=in:st=0:d={fin:.2f}")
    if fout > 0:
        vf_chain.append(f"fade=t=out:st={max(0.0, dur_s - fout):.2f}:d={fout:.2f}")

    if lt:
        lt_dir = work_dir / f"lt_{shot['index']:02d}"
        lt_pattern, lx, ly = render_lower_third_sequence(lt, n_frames, lt_dir)
        fc = f"[0:v]{','.join(vf_chain)}[base];[base][1:v]overlay={lx}:{ly}:format=auto,format=yuv420p[vout]"
        cmd = [
            FFMPEG, "-y", "-v", "error",
            *input_args,
            "-framerate", "24", "-i", str(lt_pattern),
            "-filter_complex", fc, "-map", "[vout]",
            "-frames:v", str(n_frames), "-an", *SEG_ENC, str(dst),
        ]
        subprocess.run(cmd, check=True)
        shutil.rmtree(lt_dir, ignore_errors=True)
    else:
        cmd = [
            FFMPEG, "-y", "-v", "error",
            *input_args,
            "-vf", ",".join(vf_chain),
            "-frames:v", str(n_frames), "-an", *SEG_ENC, str(dst),
        ]
        subprocess.run(cmd, check=True)

    return dst


def chain_xfade_batch(inputs: list[Path], transitions: list[tuple[str, int, int]], out_mp4: Path, final_audio: Path | None = None):
    """
    inputs: list of K video files.
    transitions: list of K-1 tuples (xfade_type, dur_frames, offset_frames_relative_to_batch_start).
    If final_audio is given, muxes final broadcast H.264 + AAC directly!
    """
    if len(inputs) == 1 and final_audio is None:
        shutil.copy2(inputs[0], out_mp4)
        return

    cmd = [FFMPEG, "-y", "-v", "error"]
    for p in inputs:
        cmd.extend(["-i", str(p)])
    if final_audio is not None:
        cmd.extend(["-i", str(final_audio)])

    if len(inputs) == 1:
        cmd.extend(["-map", "0:v:0", "-map", "1:a:0", *FINAL_VENC, *AENC, "-shortest", "-movflags", "+faststart", str(out_mp4)])
        subprocess.run(cmd, check=True)
        return

    fc_parts = []
    prev_lbl = "[0:v]"
    for i, (tr_type, dur_f, off_f) in enumerate(transitions):
        nxt_lbl = f"[{i + 1}:v]"
        out_lbl = "[vout]" if i == len(transitions) - 1 else f"[vx{i}]"
        xf_name = "fadeblack" if tr_type == "fadeblack" else "fade"
        dur_s = dur_f / FPS
        off_s = off_f / FPS
        fc_parts.append(f"{prev_lbl}{nxt_lbl}xfade=transition={xf_name}:duration={dur_s:.6f}:offset={off_s:.6f}{out_lbl}")
        prev_lbl = out_lbl

    cmd.extend(["-filter_complex", ";".join(fc_parts), "-map", "[vout]"])
    if final_audio is not None:
        cmd.extend(["-map", f"{len(inputs)}:a:0", *FINAL_VENC, *AENC, "-shortest", "-movflags", "+faststart", str(out_mp4)])
    else:
        cmd.extend(["-an", *SEG_ENC, str(out_mp4)])
    subprocess.run(cmd, check=True)


def build_qa_sheets(final_mp4: Path, shots: list[dict], total_s: float, proj_dir: Path, artifact_dir: Path):
    tmp_dir = proj_dir / "qa_frames_v2"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    # Pick 16 representative timestamps covering Hook, Lower-Thirds, Upgraded 2D-01 Planets, 3D-Tilted 1996 Paper, Moving B-Roll, Club Sandwich, Ariane 5, Finale
    spots = [
        4.0,    # Jup_01 Hook
        15.0,   # Gan_01 + Animated 2D-07 Lower-Third #1
        25.0,   # Gan_03 Spacecraft Flyby (fixed 00:22 mismatch!)
        76.0,   # Upgraded 2D-01 Real NASA Planet Spheres
        118.0,  # 2D-03 Laplace 1:2:4 Resonance
        155.5,  # Moving Goddard Ganymede Globe + Lower-Third #2
        175.0,  # 2D-04 Terrain Split
        223.0,  # 2D-05 7,800 km Impact Furrow Map
        271.5,  # Gan_03 + Lower-Third #3 (Galileo 1996)
        326.0,  # Upgraded 2D-06 3D-Tilted 1996 Nature Paper + Highlighter + Waveform
        398.0,  # Moving Hubble UV Auroras B-Roll
        446.0,  # 2D-08 Hubble 6 deg vs 2 deg Aurora Rocking
        509.0,  # 2D-09 Earth 1.33B vs Ganymede 6-15B Ocean Bars
        608.0,  # Upgraded 2D-11 3D-Shaded Club Sandwich Cutaway
        713.5,  # Moving ESA Ariane 5 Liftoff + Lower-Third #6
        753.0,  # Gan_05 JUICE 2034 Polar Orbit
    ]
    spots = [min(total_s - 2.0, s) for s in spots]

    sheet = Image.new("RGB", (480 * 4, 270 * 4), (6, 8, 12))
    draw = ImageDraw.Draw(sheet)
    font = load_font([r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\segoeui.ttf"], 18)

    phone_frames = []
    for idx, t in enumerate(spots):
        fp = tmp_dir / f"spot_{idx:02d}.jpg"
        subprocess.run([
            FFMPEG, "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(final_mp4),
            "-frames:v", "1", "-q:v", "2", str(fp),
        ], check=True)
        im = Image.open(fp).convert("RGB")
        thumb = im.resize((480, 270), Image.Resampling.LANCZOS)
        r, c = divmod(idx, 4)
        sheet.paste(thumb, (c * 480, r * 270))
        mm, ss = divmod(int(t), 60)
        draw.rectangle([c * 480 + 8, r * 270 + 8, c * 480 + 92, r * 270 + 34], fill=(0, 0, 0))
        draw.text((c * 480 + 14, r * 270 + 10), f"{mm:02d}:{ss:02d}", fill=(255, 220, 80), font=font)
        if idx in (1, 3, 5, 8, 9, 11, 13, 14):
            phone_frames.append((f"{mm:02d}:{ss:02d}", im.resize((360, 202), Image.Resampling.LANCZOS)))

    for out_p in (artifact_dir / "DC01_QA_16Spot_ContactSheet.jpg", proj_dir / "DC01_QA_16Spot_ContactSheet.jpg"):
        sheet.save(out_p, quality=92)
    print(f"[QA] Saved 16-spot sheet -> {artifact_dir / 'DC01_QA_16Spot_ContactSheet.jpg'}", flush=True)

    p_sheet = Image.new("RGB", (360 * 2 + 24, 202 * 4 + 40), (10, 12, 16))
    p_draw = ImageDraw.Draw(p_sheet)
    for idx, (lbl, pim) in enumerate(phone_frames):
        r, c = divmod(idx, 2)
        x0, y0 = 8 + c * 368, 8 + r * 210
        p_sheet.paste(pim, (x0, y0))
        p_draw.rectangle([x0 + 4, y0 + 4, x0 + 64, y0 + 26], fill=(0, 0, 0))
        p_draw.text((x0 + 8, y0 + 5), lbl, fill=(0, 229, 255), font=font)
    p_sheet.save(artifact_dir / "DC01_QA_Phone360_Sheet.jpg", quality=92)
    print(f"[QA] Saved 360px phone sheet -> {artifact_dir / 'DC01_QA_Phone360_Sheet.jpg'}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot-list", required=True, help="Path to 02-SHOT-LIST-<ID>.json")
    ap.add_argument("--artifact-dir", default=r"C:\Users\Administrator\.gemini\antigravity\brain\b72e0a9d-13da-4d2e-bed7-fc2f70f5dad0")
    args = ap.parse_args()

    sl_path = Path(args.shot_list)
    proj_dir = sl_path.parent
    artifact_dir = Path(args.artifact_dir)
    sl = json.loads(sl_path.read_text(encoding="utf-8"))
    shots = sl["shots"]
    total_s = float(sl["total_duration_s"])
    N = len(shots)

    work_dir = proj_dir / "clips_cache" / "compiler_v4"
    if work_dir.exists():
        shutil.rmtree(work_dir, ignore_errors=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    # Frame-exact boundaries F_0 .. F_N and overlaps O_0 .. O_{N-1}
    F = [int(round(float(sh["start_s"]) * FPS)) for sh in shots] + [int(round(total_s * FPS))]
    O = []
    T_type = []
    for i, sh in enumerate(shots):
        if i == N - 1:
            O.append(0)
            T_type.append("none")
        else:
            tr = sh.get("transition_out", {})
            tr_t = tr.get("type", "fade")
            ov_f = max(4, int(round(float(tr.get("dur_s", 0.5)) * FPS)))
            # Never exceed half of adjacent shot lengths
            ov_f = min(ov_f, (F[i + 1] - F[i]) // 3, (F[i + 2] - F[i + 1]) // 3)
            O.append(ov_f)
            T_type.append(tr_t)

    print(f">>> Stage 1/3: Rendering {N} frame-locked segments (+xfade tail buffers + 2D-07 lower-thirds)...", flush=True)
    seg_files = []
    manifest_segs = []
    for i, sh in enumerate(shots):
        L_i = (F[i + 1] - F[i]) + O[i]
        dst = work_dir / f"seg_{i:03d}_{sh['clip_id']}.mp4"
        render_shot_segment(sh, L_i, dst, work_dir)
        seg_files.append(dst)
        lt_tag = f" +LT[{sh['lower_third']['title']}]" if sh.get("lower_third") else ""
        print(f"  [{i+1:02d}/{N:02d}] {sh['start_s']:6.2f}->{sh['end_s']:6.2f}s ({L_i:3d}f, xfade={T_type[i]}:{O[i]}f) {sh['clip_id']}{lt_tag}", flush=True)
        manifest_segs.append({
            "index": i,
            "start_s": sh["start_s"],
            "end_s": sh["end_s"],
            "dur_s": sh["dur_s"],
            "category": sh["category"],
            "clip_id": sh["clip_id"],
            "kind": sh["kind"],
            "source": sh["source"],
            "transition_out": {"type": T_type[i], "dur_s": round(O[i] / FPS, 3)},
            "lower_third": sh.get("lower_third"),
            "narration": sh.get("narration", ""),
        })

    # Stage 2: Associative xfade in batches of <= 9 shots
    BATCH_SZ = 9
    batch_files = []
    batch_start_idx = []
    print(f">>> Stage 2/3: Applying associative FFmpeg xfade across {(N + BATCH_SZ - 1) // BATCH_SZ} batches...", flush=True)
    for b_idx, start_i in enumerate(range(0, N, BATCH_SZ)):
        end_i = min(N, start_i + BATCH_SZ)
        b_inputs = seg_files[start_i:end_i]
        b_base_f = F[start_i]
        b_trans = []
        for k in range(start_i, end_i - 1):
            b_trans.append((T_type[k], O[k], F[k + 1] - b_base_f))
        b_out = work_dir / f"batch_{b_idx:02d}.mp4"
        chain_xfade_batch(b_inputs, b_trans, b_out, final_audio=None)
        batch_files.append(b_out)
        batch_start_idx.append(start_i)
        print(f"  [Batch {b_idx+1}] shots {start_i}..{end_i-1} -> {b_out.name} ({probe_dur(b_out):.3f}s)", flush=True)

    # Stage 3: Final xfade across batches + master 48kHz audio -> single-stream 24/1 CFR broadcast MP4
    print(">>> Stage 3/3: Final xfade seam join + single-stream 24/1 CFR BT.709 tv H.264 broadcast mux...", flush=True)
    seam_trans = []
    for m in range(len(batch_files) - 1):
        seam_shot_before = batch_start_idx[m + 1] - 1
        seam_start_f = F[batch_start_idx[m + 1]]
        seam_trans.append((T_type[seam_shot_before], O[seam_shot_before], seam_start_f))

    audio_master = proj_dir / "audio" / "dc01_master_14lufs_48k.wav"
    final_mp4 = proj_dir / "DC-01_FINAL_1080p24.mp4"
    chain_xfade_batch(batch_files, seam_trans, final_mp4, final_audio=audio_master)

    final_dur = probe_dur(final_mp4)
    print(f"[FINAL MASTER OK] {final_mp4} ({final_mp4.stat().st_size / 1e6:.2f} MB, dur={final_dur:.3f}s vs target={total_s:.3f}s)", flush=True)
    assert abs(final_dur - total_s) <= 0.25, f"Timeline drift detected! final={final_dur:.3f}s vs target={total_s:.3f}s"

    manifest = {
        "episode": sl["episode"],
        "version": sl["version"],
        "compiler": "compile_dizzy_cosmos_episode.py",
        "total_duration_s": round(total_s, 3),
        "measured_mp4_duration_s": round(final_dur, 3),
        "mid_sentence_cuts": sl["mid_sentence_cuts"],
        "xfade_transition_count": N - 1,
        "lower_third_count": sl["lower_third_count"],
        "moving_agency_broll_shots": sl["moving_agency_broll_shots"],
        "max_3d_clip_uses": sl["max_3d_clip_uses"],
        "max_2d_clip_uses": sl["max_2d_clip_uses"],
        "category_seconds": sl["category_seconds"],
        "category_pct": sl["category_pct"],
        "segments": manifest_segs,
    }
    (proj_dir / "dc01_v2_assembly_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    build_qa_sheets(final_mp4, shots, total_s, proj_dir, artifact_dir)
    shutil.rmtree(work_dir, ignore_errors=True)
    print("EPISODE_COMPILE_PASS", flush=True)


if __name__ == "__main__":
    main()
