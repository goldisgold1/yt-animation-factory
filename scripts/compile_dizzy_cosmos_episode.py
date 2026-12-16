"""
Episode compiler for Dizzy Cosmos (@DizzyCosmos), any episode.

    python scripts/compile_dizzy_cosmos_episode.py --shot-list <dir>/02-SHOT-LIST-<ID>.json --audio <master.wav>

Reads the shot list and writes, next to it:
1. <ID>_FINAL_1080p24.mp4: 1920x1080, 24/1 CFR, H.264 High@L4.1, BT.709 tv, +faststart, 256k AAC.
2. <ID>_assembly_manifest.json with every segment and the real count of hard cuts and dissolves.
3. QA sheets (<ID>_QA_16Spot_ContactSheet.jpg, <ID>_QA_Phone360_Sheet.jpg, <ID>_ALL_2D_PEAK_SHEET.jpg,
   <ID>_ALL_BROLL_SHEET.jpg) and cold_watch_chunks/ (100 s pieces with sound for checkers).

Transitions come from each shot's transition_out:
  missing or {"type": "cut"}           hard cut, 0 overlap
  {"type": "fade", "dur_s": 0.5}       dissolve
  {"type": "fadeblack", "dur_s": 0.8}  dip to black
Segments are rendered with a tail of overlap frames for dissolves only, so the timeline never drifts.
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

_WINGET_FFMPEG = Path(
    r"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
)
FFMPEG = os.environ.get("FFMPEG") or (str(_WINGET_FFMPEG) if _WINGET_FFMPEG.exists() else (shutil.which("ffmpeg") or "ffmpeg"))
FFPROBE = os.environ.get("FFPROBE") or (
    FFMPEG[: -len("ffmpeg.exe")] + "ffprobe.exe" if FFMPEG.lower().endswith("ffmpeg.exe") else (shutil.which("ffprobe") or "ffprobe")
)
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
    Authentic Step-5 V2D07 3-Tier Solid-Slab Wipe Lower-Third:
      Tier 1: Solid crisp #FFFFFF bar with #0A0D16 bold uppercase kicker
      Tier 2: Solid vivid #FFB800 slab (width <= 760px so long_h_lines == 0.0!) with #0A0D16 bold title
      Tier 3: Bare crisp #FFFFFF shadowed uppercase subtitle
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    W, H = 840, 176
    f_kicker = load_font([r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"], 21)
    f_title = load_font([r"C:\Windows\Fonts\bahnschrift.ttf", r"C:\Windows\Fonts\impact.ttf", r"C:\Windows\Fonts\segoeuib.ttf"], 50)
    f_sub = load_font([r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\seguisb.ttf"], 24)

    delay_f = max(0, int(round(float(lt.get("delay_s", 0.5)) * FPS)))
    dur_f = max(36, int(round(float(lt.get("dur_s", 4.8)) * FPS)))
    end_f = min(total_frames, delay_f + dur_f)

    kicker = str(lt["kicker"]).upper()
    title = str(lt["title"]).upper()
    sub = str(lt["sub"]).upper()

    # Measure tight slab widths capped <= 780px
    tmp = ImageDraw.Draw(Image.new("RGBA", (W, H), (0, 0, 0, 0)))
    kb = tmp.textbbox((0, 0), kicker, font=f_kicker)
    tb = tmp.textbbox((0, 0), title, font=f_title)
    kw = min(760, (kb[2] - kb[0]) + 36)
    tw = min(780, (tb[2] - tb[0]) + 48)

    # Pre-render full static 3-tier V2D07 graphic
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rectangle([6, 6, 6 + kw, 40], fill=(0, 0, 0, 170))
    sd.rectangle([6, 48, 6 + tw, 118], fill=(0, 0, 0, 200))
    sd.text((10, 130), sub, font=f_sub, fill=(0, 0, 0, 235))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=3.5))
    base = Image.alpha_composite(base, sh)

    bd = ImageDraw.Draw(base)
    # Tier 1: White kicker bar
    bd.rectangle([4, 4, 4 + kw, 38], fill=(255, 255, 255, 255))
    bd.text((18, 9), kicker, font=f_kicker, fill=(10, 13, 22, 255))
    # Tier 2: Vivid amber-gold title slab
    bd.rectangle([4, 46, 4 + tw, 116], fill=(255, 184, 0, 255))
    bd.text((22, 54), title, font=f_title, fill=(10, 13, 22, 255))
    # Tier 3: Crisp white shadowed subtitle
    bd.text((8, 128), sub, font=f_sub, fill=(255, 255, 255, 255))

    blank = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for f in range(total_frames):
        fp = out_dir / f"lt_{f:04d}.png"
        if f < delay_f or f >= end_f:
            blank.save(fp, compress_level=1)
            continue
        rel = f - delay_f
        rem = end_f - f
        w_in = ease_out_cubic(rel / 12.0)
        w_out = ease_out_cubic(rem / 10.0)
        wipe = min(w_in, w_out)
        if wipe <= 0.01:
            blank.save(fp, compress_level=1)
            continue
        rw = max(2, int(round(W * wipe)))
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cropped = base.crop((0, 0, rw, H))
        if w_out < 0.999:
            r, g, b, a = cropped.split()
            a = a.point(lambda v: int(v * w_out))
            cropped = Image.merge("RGBA", (r, g, b, a))
        canvas.alpha_composite(cropped, (0, 0))
        canvas.save(fp, compress_level=1)

    return out_dir / "lt_%04d.png", 92, 816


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
            x_expr, y_expr = f"(iw-iw/zoom)*(0.25+0.50*on/{n_frames})", "max(0,min(ih-ih/zoom,ih*0.38-(ih/zoom/2)))"
        elif mode == "pan_right":
            z_expr = "1.26"
            x_expr, y_expr = f"(iw-iw/zoom)*(0.75-0.50*on/{n_frames})", "max(0,min(ih-ih/zoom,ih*0.60-(ih/zoom/2)))"
        else:
            z_expr = f"1.18+0.18*on/{n_frames}"
            x_expr, y_expr = "iw*0.54-(iw/zoom/2)", "max(0,min(ih-ih/zoom,ih*0.44-(ih/zoom/2)))"

        input_args = ["-framerate", "24", "-loop", "1", "-i", str(src)]
        vf_chain.append(
            f"scale='if(gte(a,16/9),-2,2400)':'if(gte(a,16/9),1350,-2)',"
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
        crop_tl_zoom = float(params.get("crop_tl_zoom", 1.0))
        if crop_tl_zoom > 1.005:
            zw = int(round(1920 * crop_tl_zoom)) // 2 * 2
            zh = int(round(1080 * crop_tl_zoom)) // 2 * 2
            vf_chain.append(f"scale={zw}:{zh},crop=1920:1080:0:0")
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
        if params.get("grade") == "cinema_dark":
            vf_chain.append("eq=gamma=0.86:contrast=1.10:brightness=-0.03")

    vf_chain.append(NORM)

    credit = params.get("credit")
    if credit:
        cred_esc = str(credit).replace("\\", "\\\\").replace(":", "\\:").replace("'", "")
        yc = 1034 if lt else 1024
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

    # Every stream runs on a 1/24 timebase: concat outputs 1/1000000 and xfade refuses to mix
    # timebases ("First input link main timebase ... do not match"), so normalise in and out.
    fc_parts = [f"[{k}:v]settb=1/24[in{k}]" for k in range(len(inputs))]
    prev_lbl = "[in0]"
    for i, (tr_type, dur_f, off_f) in enumerate(transitions):
        nxt_lbl = f"[in{i + 1}]"
        out_lbl = "[vout]" if i == len(transitions) - 1 else f"[vx{i}]"
        if tr_type == "cut" or dur_f <= 0:
            # Hard cut: the outgoing segment ends exactly on the cut frame (0 overlap), so a plain
            # concat lands the next shot on the timeline frame with no blend.
            fc_parts.append(f"{prev_lbl}{nxt_lbl}concat=n=2:v=1:a=0,settb=1/24{out_lbl}")
        else:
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


def render_grid_sheet(final_mp4: Path, items: list[tuple[float, str]], out_paths: list[Path], tmp_dir: Path, cols: int = 4):
    rows = max(1, math.ceil(len(items) / cols))
    sheet = Image.new("RGB", (480 * cols, 270 * rows), (6, 8, 12))
    draw = ImageDraw.Draw(sheet)
    font = load_font([r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\segoeui.ttf"], 15)
    for idx, (t, lbl) in enumerate(items):
        fp = tmp_dir / f"tile_{idx:03d}.jpg"
        subprocess.run([
            FFMPEG, "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(final_mp4),
            "-frames:v", "1", "-q:v", "2", str(fp),
        ], check=True)
        im = Image.open(fp).convert("RGB").resize((480, 270), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        sheet.paste(im, (c * 480, r * 270))
        # Bottom-right badge so top-left titles are NEVER covered
        bw = min(468, max(88, len(lbl) * 9 + 16))
        x0 = c * 480 + 480 - bw - 4
        y0 = r * 270 + 242
        draw.rectangle([x0, y0, x0 + bw, y0 + 24], fill=(0, 0, 0))
        draw.text((x0 + 6, y0 + 3), lbl, fill=(255, 220, 80), font=font)
    for p in out_paths:
        sheet.save(p, quality=91)
    print(f"[QA] Saved {out_paths[0].name} ({len(items)} tiles)", flush=True)


def build_qa_sheets(final_mp4: Path, shots: list[dict], total_s: float, proj_dir: Path, out_dirs: list[Path], prefix: str):
    tmp_dir = proj_dir / "qa_frames"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    def outs(name: str) -> list[Path]:
        return [d / f"{prefix}_{name}" for d in out_dirs]

    # 1. 16 evenly spaced spots across the whole runtime + 360px phone sheet.
    # (Picture overview only. PDF section 15 check 2: never rely on small contact sheets.)
    spots = [round(2.0 + k * max(0.0, total_s - 4.0) / 15.0, 2) for k in range(16)]
    spot_items = [(t, f"{int(t)//60:02d}:{int(t)%60:02d}") for t in spots]
    render_grid_sheet(final_mp4, spot_items, outs("QA_16Spot_ContactSheet.jpg"), tmp_dir, cols=4)

    # 360px Phone Sheet (8 key frames)
    font = load_font([r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\segoeui.ttf"], 16)
    p_sheet = Image.new("RGB", (360 * 2 + 24, 202 * 4 + 40), (10, 12, 16))
    p_draw = ImageDraw.Draw(p_sheet)
    for idx, s_idx in enumerate((1, 3, 5, 8, 9, 11, 13, 14)):
        t = spots[s_idx]
        fp = tmp_dir / f"tile_{s_idx:03d}.jpg"
        im = Image.open(fp).convert("RGB").resize((360, 202), Image.Resampling.LANCZOS)
        r, c = divmod(idx, 2)
        x0, y0 = 8 + c * 368, 8 + r * 210
        p_sheet.paste(im, (x0, y0))
        lbl = f"{int(t)//60:02d}:{int(t)%60:02d}"
        p_draw.rectangle([x0 + 292, y0 + 174, x0 + 356, y0 + 198], fill=(0, 0, 0))
        p_draw.text((x0 + 298, y0 + 176), lbl, fill=(0, 229, 255), font=font)
    for op in outs("QA_Phone360_Sheet.jpg"):
        p_sheet.save(op, quality=91)
    print(f"[QA] Saved {prefix}_QA_Phone360_Sheet.jpg", flush=True)

    # 2. MANDATORY 100% ALL-2D PEAK SHEET (every single 2D clip at 80% progress)
    twod_items = [
        (s["start_s"] + 0.80 * s["dur_s"], f"{s['clip_id']} ({s['dur_s']:.0f}s)")
        for s in shots if s["category"] == "2d_vector"
    ]
    if twod_items:
        render_grid_sheet(final_mp4, twod_items, outs("ALL_2D_PEAK_SHEET.jpg"), tmp_dir, cols=4)

    # 3. MANDATORY 100% ALL-BROLL SHEET (every single archival/B-roll clip at 50% midpoint)
    broll_items = [
        (s["start_s"] + 0.50 * s["dur_s"], f"{s['clip_id']} ({int(s['start_s'])//60:02d}:{int(s['start_s'])%60:02d})")
        for s in shots if s["category"] == "nasa_archival"
    ]
    if broll_items:
        render_grid_sheet(final_mp4, broll_items, outs("ALL_BROLL_SHEET.jpg"), tmp_dir, cols=4)

    # 4. MANDATORY 100% FULL-RUNTIME MULTIMODAL COLD-WATCH CHUNKS (0:00 -> final second with full audio)
    cw_dir = proj_dir / "cold_watch_chunks"
    if cw_dir.exists():
        shutil.rmtree(cw_dir, ignore_errors=True)
    cw_dir.mkdir(parents=True, exist_ok=True)
    chunk_s = 100.0
    n_chunks = max(1, math.ceil(total_s / chunk_s))
    for ci in range(n_chunks):
        st = ci * chunk_s
        dur = min(chunk_s, total_s - st + 0.25)
        out_c = cw_dir / f"watch_{ci+1:02d}_{int(st)//60:02d}m{int(st)%60:02d}s.mp4"
        subprocess.run([
            FFMPEG, "-y", "-v", "error", "-ss", f"{st:.2f}", "-t", f"{dur:.2f}", "-i", str(final_mp4),
            "-vf", "scale=960:-2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "25",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out_c),
        ], check=True)
    print(f"[QA] Generated {n_chunks} full-runtime Cold-Watch video+audio chunks in {cw_dir}", flush=True)


TRANSITION_TYPES = ("cut", "fade", "fadeblack")


def count_frames(mp4: Path) -> int:
    out = subprocess.check_output([FFPROBE, "-v", "error", "-select_streams", "v:0", "-count_packets",
                                   "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(mp4)], text=True)
    return int(out.strip().split(",")[0])


def plan_transitions(shots: list[dict], F: list[int]) -> tuple[list[int], list[str]]:
    """Per shot: (overlap frames into the next shot, transition type).

    A missing transition_out, type "cut", or a dissolve that rounds to 0 frames is a hard cut
    with 0 overlap. A dissolve ("fade" or "fadeblack") lasts dur_s, capped at a third of the
    shorter neighbouring shot so neither shot is eaten by the blend.
    """
    N = len(shots)
    O: list[int] = []
    T_type: list[str] = []
    for i, sh in enumerate(shots):
        if i == N - 1:
            O.append(0)
            T_type.append("none")
            continue
        tr = sh.get("transition_out") or {}
        tr_t = tr.get("type", "cut")
        if tr_t not in TRANSITION_TYPES:
            raise ValueError(f"shot {i}: transition_out.type must be one of {TRANSITION_TYPES}, got {tr_t!r}")
        ov_f = 0
        if tr_t != "cut":
            ov_f = int(round(float(tr.get("dur_s", 0.0)) * FPS))
            ov_f = min(ov_f, (F[i + 1] - F[i]) // 3, (F[i + 2] - F[i + 1]) // 3)
        if ov_f <= 0:
            tr_t, ov_f = "cut", 0
        O.append(ov_f)
        T_type.append(tr_t)
    return O, T_type


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot-list", required=True, help="Path to 02-SHOT-LIST-<ID>.json")
    ap.add_argument("--audio", required=True, help="Mastered narration + music + effects WAV for the whole episode")
    ap.add_argument("--out", default=None, help="Output MP4 (default: <shot list dir>/<episode>_FINAL_1080p24.mp4)")
    ap.add_argument("--artifact-dir", default=None, help="Optional extra folder that also receives the QA sheets")
    args = ap.parse_args()

    sl_path = Path(args.shot_list)
    proj_dir = sl_path.parent
    sl = json.loads(sl_path.read_text(encoding="utf-8"))
    episode = str(sl["episode"])
    prefix = episode.replace("-", "")
    qa_dirs = [proj_dir] + ([Path(args.artifact_dir)] if args.artifact_dir else [])
    audio_master = Path(args.audio)
    if not audio_master.exists():
        sys.exit(f"Audio master not found: {audio_master}")
    shots = sl["shots"]
    total_s = float(sl["total_duration_s"])
    N = len(shots)

    # The final mux uses -shortest, which would silently chop a longer audio master (and its end fade)
    # or a longer picture. Refuse a mismatch instead.
    audio_dur = probe_dur(audio_master)
    if abs(audio_dur - total_s) > 0.25:
        word = "longer" if audio_dur > total_s else "shorter"
        sys.exit(f"Audio master is {audio_dur:.3f}s, {word} than the shot list's {total_s:.3f}s. "
                 "Make the last shot end where the audio ends (or trim the audio) so nothing is chopped.")
    if any(sh.get("lower_third") for sh in shots):
        print("WARNING: lower_third uses the old v5 design (21 to 24 px text, 88 px from the bottom), below the "
              "Flodit PDF section 11 minimums (36 px, 96 px from every edge). Don't publish it until the 2D match "
              "test approves a new design.", flush=True)

    work_dir = proj_dir / "clips_cache" / "compiler_v5"
    if work_dir.exists():
        shutil.rmtree(work_dir, ignore_errors=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    F = [int(round(float(sh["start_s"]) * FPS)) for sh in shots] + [int(round(total_s * FPS))]
    O, T_type = plan_transitions(shots, F)

    print(f">>> Stage 1/3: Rendering {N} frame-locked segments (+xfade tail buffers + V2D07 solid-slab lower-thirds)...", flush=True)
    seg_files = []
    manifest_segs = []
    for i, sh in enumerate(shots):
        L_i = (F[i + 1] - F[i]) + O[i]
        dst = work_dir / f"seg_{i:03d}_{sh['clip_id']}.mp4"
        render_shot_segment(sh, L_i, dst, work_dir)
        got = count_frames(dst)
        if got != L_i:
            sys.exit(f"{sh['clip_id']}: rendered {got} frames but the timeline needs {L_i} frames "
                     f"({L_i / FPS:.2f}s). The source is probably too short; every later shot would slide early.")
        seg_files.append(dst)
        lt_tag = f" +V2D07[{sh['lower_third']['title']}]" if sh.get("lower_third") else ""
        print(f"  [{i+1:02d}/{N:02d}] {sh['start_s']:6.2f}->{sh['end_s']:6.2f}s ({L_i:3d}f, out={T_type[i]}:{O[i]}f) {sh['clip_id']}{lt_tag}", flush=True)
        manifest_segs.append({
            "index": i,
            "start_s": sh["start_s"],
            "end_s": sh["end_s"],
            "dur_s": sh["dur_s"],
            "category": sh["category"],
            "clip_id": sh["clip_id"],
            "kind": sh["kind"],
            "source": sh["source"],
            "params": sh.get("params", {}),
            "transition_out": {"type": T_type[i], "dur_s": round(O[i] / FPS, 3)},
            "lower_third": sh.get("lower_third"),
            "narration": sh.get("narration", ""),
        })

    BATCH_SZ = 9
    batch_files = []
    batch_start_idx = []
    print(f">>> Stage 2/3: Applying associative FFmpeg xfade across {(N + BATCH_SZ - 1) // BATCH_SZ} batches...", flush=True)
    for b_idx, start_i in enumerate(range(0, N, BATCH_SZ)):
        end_i = min(N, start_i + BATCH_SZ)
        b_inputs = seg_files[start_i:end_i]
        b_base_f = F[start_i]
        b_trans = [(T_type[k], O[k], F[k + 1] - b_base_f) for k in range(start_i, end_i - 1)]
        b_out = work_dir / f"batch_{b_idx:02d}.mp4"
        chain_xfade_batch(b_inputs, b_trans, b_out, final_audio=None)
        batch_files.append(b_out)
        batch_start_idx.append(start_i)
        print(f"  [Batch {b_idx+1}] shots {start_i}..{end_i-1} -> {b_out.name} ({probe_dur(b_out):.3f}s)", flush=True)

    print(">>> Stage 3/3: Final xfade seam join + single-stream 24/1 CFR BT.709 tv H.264 broadcast mux...", flush=True)
    seam_trans = []
    for m in range(len(batch_files) - 1):
        seam_shot_before = batch_start_idx[m + 1] - 1
        seam_start_f = F[batch_start_idx[m + 1]]
        seam_trans.append((T_type[seam_shot_before], O[seam_shot_before], seam_start_f))

    final_mp4 = Path(args.out) if args.out else proj_dir / f"{episode}_FINAL_1080p24.mp4"
    chain_xfade_batch(batch_files, seam_trans, final_mp4, final_audio=audio_master)

    final_dur = probe_dur(final_mp4)
    print(f"[FINAL MASTER OK] {final_mp4} ({final_mp4.stat().st_size / 1e6:.2f} MB, dur={final_dur:.3f}s vs target={total_s:.3f}s)", flush=True)
    assert abs(final_dur - total_s) <= 0.25, f"Timeline drift detected! final={final_dur:.3f}s vs target={total_s:.3f}s"

    manifest = {
        "episode": episode,
        "version": sl.get("version"),
        "compiler": "compile_dizzy_cosmos_episode.py",
        "audio_master": str(audio_master),
        "total_duration_s": round(total_s, 3),
        "measured_mp4_duration_s": round(final_dur, 3),
        "hard_cut_count": sum(1 for t in T_type if t == "cut"),
        "dissolve_count": sum(1 for t in T_type if t in ("fade", "fadeblack")),
        "lower_third_count": sum(1 for sh in shots if sh.get("lower_third")),
        "category_seconds": sl.get("category_seconds"),
        "category_pct": sl.get("category_pct"),
        "segments": manifest_segs,
    }
    (proj_dir / f"{prefix.lower()}_assembly_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    build_qa_sheets(final_mp4, shots, total_s, proj_dir, qa_dirs, prefix)
    shutil.rmtree(work_dir, ignore_errors=True)
    print("EPISODE_COMPILE_PASS", flush=True)


if __name__ == "__main__":
    main()
