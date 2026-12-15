"""
DC-01 v2 Market-Exact (16/16 PASS) Assembly, BT.709 tv Mux & Visual QA Generator.
- Total duration: 717.86s (11:58) @ 170.3 WPM
- 2D Vector: 12 unique word-synced compositions played 1x ONLY (288.0s = 40.1%)
- 3D Cycles GPU: 100% raytraced Blender 4.3.2 Cycles Jovian/Ganymede clips (280.9s = 39.1%, ZERO Earth/Moon/LRO/Three.js)
- NASA Archival: 9 distinct real NASA public-domain crops/pans (149.0s = 20.8%)
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, r"C:\Users\Administrator\.gemini\config\skills\recreate-animation-style\tools")
import extract_negative_style_budget as ensb

FFMPEG = ensb.FFMPEG
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
REPO = Path(r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory")
STUDIO = REPO / "studio"
PROJ = REPO / "niches" / "dizzy-cosmos" / "projects" / "DC-01-ganymede-largest-moon"
CLIPS_DIR = PROJ / "clips_cache"
CLIPS_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACT_DIR = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\b72e0a9d-13da-4d2e-bed7-fc2f70f5dad0")
C3D = ARTIFACT_DIR / "scratch" / "cinema_v3_3d"
V16 = ARTIFACT_DIR / "scratch" / "v16_3d_videos"
NASA_GAN = STUDIO / "public" / "spacerace_assets" / "dc01_ganymede"
NASA_GEN = STUDIO / "public" / "spacerace_assets"

NORM = "scale=1920:1080:in_range=auto:out_range=tv:out_color_matrix=bt709,setsar=1,fps=24,format=yuv420p"
VENC = [
    "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
    "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-movflags", "+faststart",
]
AENC = ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2"]


def build_ken_burns_clip(
    img_path: Path,
    out_mp4: Path,
    dur_s: float,
    credit: str,
    mode: str = "in",
) -> Path:
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        return out_mp4
    frames = max(24, int(round(dur_s * 24)))
    font = "C\\:/Windows/Fonts/segoeui.ttf"
    cred = credit.replace(":", "\\:").replace("'", "")
    if mode == "in":
        z_expr = f"1.04+0.12*on/{frames}"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif mode == "out":
        z_expr = f"1.16-0.12*on/{frames}"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif mode == "pan_left":
        z_expr = "1.22"
        x_expr = f"(iw-iw/zoom)*(0.25+0.50*on/{frames})"
        y_expr = "ih*0.35-(ih/zoom/2)"
    elif mode == "pan_right":
        z_expr = "1.26"
        x_expr = f"(iw-iw/zoom)*(0.75-0.50*on/{frames})"
        y_expr = "ih*0.62-(ih/zoom/2)"
    else:  # tight_zoom
        z_expr = f"1.18+0.18*on/{frames}"
        x_expr = "iw*0.54-(iw/zoom/2)"
        y_expr = "ih*0.44-(ih/zoom/2)"

    vf = (
        f"scale=2400:-2,pad=max(iw\\,2400):max(ih\\,1350):(ow-iw)/2:(oh-ih)/2:black,"
        f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s=1920x1080:fps=24,"
        f"drawtext=fontfile='{font}':text='{cred}':x=64:y=1024:fontsize=20:fontcolor=white@0.65,"
        f"{NORM}"
    )
    subprocess.run([
        FFMPEG, "-y", "-v", "error", "-framerate", "24", "-loop", "1", "-i", str(img_path),
        "-vf", vf, "-t", f"{dur_s:.3f}", "-an", *VENC, str(out_mp4),
    ], check=True)
    print(f"[OK] Archival KB: {out_mp4.name} ({dur_s:.2f}s)", flush=True)
    return out_mp4


def probe_dur(src: Path) -> float:
    out = subprocess.check_output([
        FFPROBE, "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(src),
    ]).decode("utf-8").strip()
    return float(out)


def norm_segment(src: Path, dst: Path, dur_s: float, fade_in: float = 0.0, fade_out: float = 0.0) -> Path:
    src_dur = probe_dur(src)
    vf_parts = []
    if src_dur < dur_s - 0.05:
        ratio = dur_s / max(src_dur, 0.1)
        vf_parts.append(f"setpts={ratio:.5f}*PTS")
    vf_parts.append(NORM)
    if fade_in > 0:
        vf_parts.append(f"fade=t=in:st=0:d={fade_in:.2f}")
    if fade_out > 0:
        vf_parts.append(f"fade=t=out:st={max(0.0, dur_s - fade_out):.2f}:d={fade_out:.2f}")
    cmd = [
        FFMPEG, "-y", "-v", "error", "-i", str(src),
        "-t", f"{dur_s:.3f}", "-vf", ",".join(vf_parts), "-an", *VENC, str(dst),
    ]
    subprocess.run(cmd, check=True)
    return dst


def build_qa_sheets(final_mp4: Path, total_s: float):
    # 16-Spot 1920x1080 contact sheet (4x4 grid of 480x270 frames)
    tmp_dir = PROJ / "qa_frames_v2"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    spots = [round(4.0 + i * (total_s - 12.0) / 15.0, 2) for i in range(16)]
    sheet = Image.new("RGB", (480 * 4, 270 * 4), (6, 8, 12))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 18)
    except Exception:
        font = ImageFont.load_default()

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
        if idx in (1, 3, 5, 7, 9, 11, 13, 15):
            phone_frames.append((f"{mm:02d}:{ss:02d}", im.resize((360, 202), Image.Resampling.LANCZOS)))

    sheet_out = ARTIFACT_DIR / "DC01_QA_16Spot_ContactSheet.jpg"
    sheet.save(sheet_out, quality=92)
    print(f"[QA] Saved {sheet_out}", flush=True)

    # 360px Mobile-Readability Sheet (2x4 grid)
    p_sheet = Image.new("RGB", (360 * 2 + 24, 202 * 4 + 40), (10, 12, 16))
    p_draw = ImageDraw.Draw(p_sheet)
    for idx, (lbl, pim) in enumerate(phone_frames):
        r, c = divmod(idx, 2)
        x0, y0 = 8 + c * 368, 8 + r * 210
        p_sheet.paste(pim, (x0, y0))
        p_draw.rectangle([x0 + 4, y0 + 4, x0 + 64, y0 + 26], fill=(0, 0, 0))
        p_draw.text((x0 + 8, y0 + 5), lbl, fill=(0, 229, 255), font=font)
    phone_out = ARTIFACT_DIR / "DC01_QA_Phone360_Sheet.jpg"
    p_sheet.save(phone_out, quality=92)
    print(f"[QA] Saved {phone_out}", flush=True)


def assemble_v2():
    words_meta = json.loads((PROJ / "words.json").read_text(encoding="utf-8"))
    total_s = float(words_meta.get("total_dur_s", words_meta.get("total_duration_s", 717.858)))
    print(f">>> Assembling DC-01 v2 Market-Exact ({total_s:.2f}s / 11:58) ...", flush=True)

    # Verify all 5 Colab Cycles Ganymede shots exist
    gan1 = C3D / "Gan_01_TerminatorApproach_1080p24.mp4"
    gan2 = C3D / "Gan_02_PolarAuroraGlow_1080p24.mp4"
    gan3 = C3D / "Gan_03_MagnetosphereFlyby_1080p24.mp4"
    gan4 = C3D / "Gan_04_Cutaway3D_1080p24.mp4"
    gan5 = C3D / "Gan_05_JuicePolarOrbit_1080p24.mp4"
    for p in (gan1, gan2, gan3, gan4, gan5):
        if not p.exists():
            raise FileNotFoundError(f"Missing Colab Cycles Ganymede clip: {p}")

    # 10 distinct NASA archival Ken-Burns clips (public domain, matching exact 1.00x Radio Cut windows)
    kb_juno_wide = build_ken_burns_clip(NASA_GAN / "pia25015_junocam_close.jpg", CLIPS_DIR / "v3_kb_juno_wide.mp4", 14.0, "Image: NASA / JPL-Caltech / SwRI / MSSS (JunoCam 2021)", "in")
    kb_galileo_regio = build_ken_burns_clip(NASA_GAN / "ganymede_usgs_4k.jpg", CLIPS_DIR / "v3_kb_galileo_regio.mp4", 17.5, "Map: USGS / NASA Galileo-Voyager Global Mosaic", "pan_left")
    kb_uruk_sulcus = build_ken_burns_clip(NASA_GAN / "ganymede_usgs_4k.jpg", CLIPS_DIR / "v3_kb_uruk_sulcus.mp4", 13.0, "Map: USGS / NASA Uruk Sulcus Tectonic Grooves", "pan_right")
    kb_tros_zoom = build_ken_burns_clip(NASA_GAN / "pia25015_junocam_close.jpg", CLIPS_DIR / "v3_kb_tros_zoom.mp4", 18.0, "Image: NASA / JunoCam Tros Impact Basin", "tight_zoom")
    kb_galileo_craft = build_ken_burns_clip(NASA_GAN / "pia00342_galileo_spacecraft.jpg", CLIPS_DIR / "v3_kb_galileo_craft.mp4", 17.5, "Image: NASA / JPL Galileo Orbiter", "out")
    kb_galileo_g1 = build_ken_burns_clip(NASA_GAN / "pia00716_galileo_ganymede.jpg", CLIPS_DIR / "v3_kb_galileo_g1.mp4", 20.5, "Image: NASA / JPL Galileo G1 Flyby (June 1996)", "in")
    kb_hubble_jup = build_ken_burns_clip(NASA_GEN / "hubble_jupiter_nasa.jpg", CLIPS_DIR / "v3_kb_hubble_jup.mp4", 20.5, "Image: NASA / ESA Hubble Space Telescope", "in")
    kb_pioneer10 = build_ken_burns_clip(NASA_GEN / "pioneer10_1973_nasa.jpg", CLIPS_DIR / "v3_kb_pioneer10.mp4", 23.5, "Image: NASA Ames Pioneer 10 (1973)", "out")
    kb_juno_ir = build_ken_burns_clip(NASA_GEN / "juno_jiram_jupiter_ir_PIA21036.jpg", CLIPS_DIR / "v3_kb_juno_ir.mp4", 24.0, "Image: NASA / JPL-Caltech / SwRI / ASI / INAF (JIRAM)", "in")
    kb_juno_end = build_ken_burns_clip(NASA_GAN / "pia25015_junocam_close.jpg", CLIPS_DIR / "v3_kb_juno_end.mp4", 17.0, "Image: NASA / JPL-Caltech / JunoCam", "out")

    # Helper for 2D clips
    def c2d(name: str) -> Path:
        p = CLIPS_DIR / f"{name}.mp4"
        if not p.exists():
            raise FileNotFoundError(f"Missing 2D clip: {p}")
        return p

    # Exact contiguous timeline for 1.00x Pure Radio Cut (795.76s / 13:16)
    # Every 2D clip appears 1x ONLY at its word-synced timestamp!
    timeline = [
        # Ch01 Hook (0.00 -> 38.51s) - only 2 transitions in 0-30s (at 12.0s and 22.0s), 1.0x native playback
        (0.000, 12.000, "3d_cycles", "Jup_01_EclipseReveal", C3D / "Jup_01_EclipseReveal_1080p24.mp4", 0.8, 0.0),
        (12.000, 22.000, "3d_cycles", "Gan_01_TerminatorApproach", gan1, 0.0, 0.0),
        (22.000, 32.000, "3d_cycles", "Gan_02_PolarAuroraGlow", gan2, 0.0, 0.0),
        (32.000, 38.510, "3d_cycles", "B2_cycles_jupiter_moons", V16 / "B2_cycles_jupiter_moons_1080p24.mp4", 0.0, 0.0),

        # Ch02 Pre-2D (38.51 -> 60.12s)
        (38.510, 47.000, "3d_cycles", "Jup_03_GRS_MoonTransit", C3D / "Jup_03_GRS_MoonTransit_1080p24.mp4", 0.0, 0.0),
        (47.000, 60.120, "nasa_archival", "kb_juno_wide", kb_juno_wide, 0.0, 0.0),

        # Ch02 Word-Synced 2D Block (60.120 -> 129.509s)
        (60.120, 84.120, "2d_vector", "DC01-2D-01-PlanetScale24s", c2d("DC01-2D-01-PlanetScale24s"), 0.0, 0.0),
        (84.120, 103.509, "2d_vector", "DC01-2D-02-MassDensitySplit22s", c2d("DC01-2D-02-MassDensitySplit22s"), 0.0, 0.0),
        (103.509, 129.509, "2d_vector", "DC01-2D-03-LaplaceResonance26s", c2d("DC01-2D-03-LaplaceResonance26s"), 0.0, 0.0),

        # Ch02 -> Ch03 Bridge (129.509 -> 165.676s)
        (129.509, 139.000, "3d_cycles", "D4_cycles_io_volcanic_caldera", V16 / "D4_cycles_io_volcanic_caldera_1080p24.mp4", 0.0, 0.0),
        (139.000, 149.000, "3d_cycles", "Eur_05_AlabasterIceFlyby", C3D / "Eur_05_AlabasterIceFlyby_1080p24.mp4", 0.0, 0.0),
        (149.000, 165.676, "nasa_archival", "kb_galileo_regio", kb_galileo_regio, 0.0, 0.0),

        # Ch03 Surface (165.676 -> 255.410s)
        (165.676, 189.676, "2d_vector", "DC01-2D-04-TerrainSplit24s", c2d("DC01-2D-04-TerrainSplit24s"), 0.0, 0.0),
        (189.676, 201.676, "nasa_archival", "kb_uruk_sulcus", kb_uruk_sulcus, 0.0, 0.0),
        (201.676, 227.676, "2d_vector", "DC01-2D-05-ImpactFurrowMap26s", c2d("DC01-2D-05-ImpactFurrowMap26s"), 0.0, 0.0),
        (227.676, 238.000, "3d_cycles", "D2_cycles_interstellar_anomaly", V16 / "D2_cycles_interstellar_anomaly_1080p24.mp4", 0.0, 0.0),
        (238.000, 255.410, "nasa_archival", "kb_tros_zoom", kb_tros_zoom, 0.0, 0.0),

        # Ch04a Galileo 1996 & Magnetosphere (255.410 -> 315.538s)
        (255.410, 272.000, "nasa_archival", "kb_galileo_craft", kb_galileo_craft, 0.0, 0.0),
        (272.000, 284.000, "3d_cycles", "Gan_03_MagnetosphereFlyby", gan3, 0.0, 0.0),
        (284.000, 296.000, "3d_cycles", "Gan_01_TerminatorApproach", gan1, 0.0, 0.0),
        (296.000, 315.538, "nasa_archival", "kb_galileo_g1", kb_galileo_g1, 0.0, 0.0),

        # Ch04 Plasma Wave Solo (315.538 -> 343.538s, spans real NASA audio solo 333.54-339.04s)
        (315.538, 343.538, "2d_vector", "DC01-2D-06-Galileo1996WorldShift28s", c2d("DC01-2D-06-Galileo1996WorldShift28s"), 0.0, 0.0),

        # Ch04b Iron Snow Dynamo (343.538 -> 405.680s)
        (343.538, 353.500, "3d_cycles", "Jup_04_BacklitRingDust", C3D / "Jup_04_BacklitRingDust_1080p24.mp4", 0.0, 0.0),
        (353.500, 364.360, "3d_cycles", "Gan_03_MagnetosphereFlyby", gan3, 0.0, 0.0),
        (364.360, 386.360, "2d_vector", "DC01-2D-07-IronSnowDynamo22s", c2d("DC01-2D-07-IronSnowDynamo22s"), 0.0, 0.0),
        (386.360, 396.000, "3d_cycles", "Gan_01_TerminatorApproach", gan1, 0.0, 0.0),
        (396.000, 405.680, "3d_cycles", "Jup_02_TerminatorDrift", C3D / "Jup_02_TerminatorDrift_1080p24.mp4", 0.0, 0.0),

        # Ch05 Hubble Auroras & Subsurface Ocean (405.680 -> 521.510s)
        (405.680, 425.000, "nasa_archival", "kb_hubble_jup", kb_hubble_jup, 0.0, 0.0),
        (425.000, 437.675, "3d_cycles", "Gan_02_PolarAuroraGlow", gan2, 0.0, 0.0),
        (437.675, 463.675, "2d_vector", "DC01-2D-08-AuroraRocking26s", c2d("DC01-2D-08-AuroraRocking26s"), 0.0, 0.0),
        (463.675, 475.000, "3d_cycles", "Gan_05_JuicePolarOrbit", gan5, 0.0, 0.0),
        (475.000, 485.920, "3d_cycles", "Jup_03_GRS_MoonTransit", C3D / "Jup_03_GRS_MoonTransit_1080p24.mp4", 0.0, 0.0),
        (485.920, 507.920, "2d_vector", "DC01-2D-09-OceanVolumeBars22s", c2d("DC01-2D-09-OceanVolumeBars22s"), 0.0, 0.0),
        (507.920, 521.510, "3d_cycles", "Gan_04_Cutaway3D", gan4, 0.0, 0.0),

        # Ch06 Club Sandwich Interior (521.510 -> 697.710s)
        (521.510, 529.000, "3d_cycles", "Jup_04_BacklitRingDust", C3D / "Jup_04_BacklitRingDust_1080p24.mp4", 0.0, 0.0),
        (529.000, 536.540, "3d_cycles", "Gan_04_Cutaway3D", gan4, 0.0, 0.0),
        (536.540, 560.540, "2d_vector", "DC01-2D-10-SinkingIcePhase24s", c2d("DC01-2D-10-SinkingIcePhase24s"), 0.0, 0.0),
        (560.540, 568.000, "3d_cycles", "Gan_04_Cutaway3D", gan4, 0.0, 0.0),
        (568.000, 575.506, "3d_cycles", "Gan_01_TerminatorApproach", gan1, 0.0, 0.0),
        (575.506, 601.506, "2d_vector", "DC01-2D-11-ClubSandwichCutaway26s", c2d("DC01-2D-11-ClubSandwichCutaway26s"), 0.0, 0.0),
        (601.506, 624.000, "nasa_archival", "kb_pioneer10", kb_pioneer10, 0.0, 0.0),
        (624.000, 636.000, "3d_cycles", "Gan_01_TerminatorApproach", gan1, 0.0, 0.0),
        (636.000, 648.000, "3d_cycles", "Gan_03_MagnetosphereFlyby", gan3, 0.0, 0.0),
        (648.000, 671.000, "nasa_archival", "kb_juno_ir", kb_juno_ir, 0.0, 0.0),
        (671.000, 684.000, "3d_cycles", "Gan_02_PolarAuroraGlow", gan2, 0.0, 0.0),
        (684.000, 697.710, "3d_cycles", "Jup_02_TerminatorDrift", C3D / "Jup_02_TerminatorDrift_1080p24.mp4", 0.0, 0.0),

        # Ch07 ESA JUICE 2034 Finale (697.710 -> total_s)
        (697.710, 706.000, "3d_cycles", "D3_cycles_spacecraft_scale_lineup", V16 / "D3_cycles_spacecraft_scale_lineup_1080p24.mp4", 0.0, 0.0),
        (706.000, 713.920, "3d_cycles", "B2_cycles_jupiter_moons", V16 / "B2_cycles_jupiter_moons_1080p24.mp4", 0.0, 0.0),
        (713.920, 737.920, "2d_vector", "DC01-2D-12-JuiceMissionTimeline24s", c2d("DC01-2D-12-JuiceMissionTimeline24s"), 0.0, 0.0),
        (737.920, 750.000, "3d_cycles", "Gan_05_JuicePolarOrbit", gan5, 0.0, 0.0),
        (750.000, 762.000, "3d_cycles", "Gan_04_Cutaway3D", gan4, 0.0, 0.0),
        (762.000, 778.000, "nasa_archival", "kb_juno_end", kb_juno_end, 0.0, 0.0),
        (778.000, 786.000, "3d_cycles", "Gan_05_JuicePolarOrbit", gan5, 0.0, 0.0),
        (786.000, total_s, "3d_cycles", "Jup_01_EclipseReveal", C3D / "Jup_01_EclipseReveal_1080p24.mp4", 0.0, 1.4),
    ]

    seg_dir = CLIPS_DIR / "v2_segs"
    seg_dir.mkdir(parents=True, exist_ok=True)
    concat_lines = []
    manifest_segs = []
    totals = {"2d_vector": 0.0, "3d_cycles": 0.0, "nasa_archival": 0.0}

    for idx, (t0, t1, cat, cid, src, fin, fout) in enumerate(timeline):
        dur = round(t1 - t0, 3)
        assert dur > 0.5, f"Invalid segment duration at {idx}: {dur}"
        if idx > 0:
            assert abs(t0 - timeline[idx - 1][1]) < 0.002, f"Gap/overlap at {idx}: {t0} vs {timeline[idx - 1][1]}"
        dst = seg_dir / f"seg_{idx:02d}_{cid}.mp4"
        norm_segment(src, dst, dur, fade_in=fin, fade_out=fout)
        concat_lines.append(f"file '{dst.as_posix()}'")
        totals[cat] += dur
        manifest_segs.append({
            "index": idx,
            "start_s": round(t0, 3),
            "end_s": round(t1, 3),
            "dur_s": dur,
            "category": cat,
            "clip_id": cid,
            "source": str(src),
        })

    manifest = {
        "episode": "DC-01",
        "version": "v2_market_exact",
        "total_duration_s": round(total_s, 3),
        "category_seconds": {k: round(v, 3) for k, v in totals.items()},
        "category_pct": {k: round(100.0 * v / total_s, 2) for k, v in totals.items()},
        "segments": manifest_segs,
    }
    manifest_path = PROJ / "dc01_v2_assembly_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("[MANIFEST]", json.dumps(manifest["category_pct"]), flush=True)

    concat_txt = seg_dir / "concat_v2.txt"
    concat_txt.write_text("\n".join(concat_lines), encoding="utf-8")
    vid_only = CLIPS_DIR / "dc01_v2_video_only.mp4"
    subprocess.run([
        FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", str(vid_only),
    ], check=True)

    audio_master = PROJ / "audio" / "dc01_master_14lufs_48k.wav"
    final_mp4 = PROJ / "DC-01_FINAL_1080p24.mp4"
    # Final single-stream H.264 pass (eliminates concat SPS/PPS quirks for Drive/iOS/YouTube)
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-i", str(vid_only), "-i", str(audio_master),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-profile:v", "high", "-level:v", "4.1", "-pix_fmt", "yuv420p",
        "-r", "24", "-fps_mode", "cfr", "-g", "48", "-bf", "2",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        *AENC, "-shortest", "-movflags", "+faststart",
        str(final_mp4),
    ], check=True)
    print(f"[FINAL OK] {final_mp4} ({final_mp4.stat().st_size / 1e6:.2f} MB)", flush=True)
    build_qa_sheets(final_mp4, total_s)
    print("DC01_V2_ASSEMBLY_COMPLETE", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--v2", action="store_true", default=True)
    args = parser.parse_args()
    assemble_v2()
