"""
Modular DC-01 (Ganymede, 15:07) Render, BT.709 tv Assembly, Final Mux & 16-Spot Visual QA.
Usage:
  python scripts/render_and_assemble_dc01.py --pilot   # Render Ch01 Mini-Pilot (0:00-0:44) first + 4 QA frames
  python scripts/render_and_assemble_dc01.py --full    # Render remaining 11 clips + assemble all 7 chapters + mux + QA
"""
import argparse
import json
import os
import shutil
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
BUNDLE = STUDIO / "out" / "dc01_bundle"
PROJ = REPO / "niches" / "dizzy-cosmos" / "projects" / "DC-01-ganymede-largest-moon"
CLIPS_DIR = PROJ / "clips_cache"
CLIPS_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACT_DIR = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\b72e0a9d-13da-4d2e-bed7-fc2f70f5dad0")
C3D = ARTIFACT_DIR / "scratch" / "cinema_v3_3d"
V16 = ARTIFACT_DIR / "scratch" / "v16_3d_videos"
NASA_DIR = STUDIO / "public" / "spacerace_assets" / "dc01_ganymede"

NORM = "scale=1920:1080:in_range=auto:out_range=tv:out_color_matrix=bt709,setsar=1,fps=24,format=yuv420p"
VENC = [
    "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
    "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-movflags", "+faststart",
]
AENC = ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2"]

REMOTION_COMPS = [
    "DC01-3D-GanymedeTerminator12s",
    "DC01-3D-GanymedeMagnetosphere14s",
    "DC01-3D-GanymedeAuroraClose12s",
    "DC01-3D-JuiceGanymedeOrbit12s",
    "DC01-2D-PlanetScale18s",
    "DC01-2D-LaplaceResonance18s",
    "DC01-2D-GalileoRegioMap16s",
    "DC01-2D-Galileo1996WorldShift22s",
    "DC01-2D-AuroraRocking18s",
    "DC01-2D-OceanVolumeBars15s",
    "DC01-2D-ClubSandwichCutaway22s",
    "DC01-2D-JuiceScoreboard16s",
]


def render_remotion_comp(comp_id: str) -> Path:
    out_mp4 = CLIPS_DIR / f"{comp_id}.mp4"
    if out_mp4.exists() and out_mp4.stat().st_size > 100000:
        print(f"[SKIP] Already rendered: {comp_id}")
        return out_mp4
    print(f">>> Rendering Remotion {comp_id} ...", flush=True)
    cmd = [
        "npx.cmd", "remotion", "render", str(BUNDLE), comp_id, str(out_mp4),
        "--gl=angle", "--hardware-acceleration=if-possible", "--concurrency=4",
        "--crf=17", "--pixel-format=yuv420p", "--log=error",
    ]
    subprocess.run(cmd, cwd=str(STUDIO), check=True)
    print(f"[OK] {comp_id}: {out_mp4.stat().st_size/1e6:.2f} MB", flush=True)
    return out_mp4


def build_ken_burns_clip(img_path: Path, out_mp4: Path, dur_s: float, credit: str, zoom_dir: str = "in") -> Path:
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        return out_mp4
    frames = int(round(dur_s * 24))
    font = "C\\:/Windows/Fonts/segoeui.ttf"
    cred = credit.replace(":", "\\:").replace("'", "")
    if zoom_dir == "in":
        z_expr = f"1.04+0.12*on/{frames}"
        x_expr = "iw/2-(iw/zoom/2)"
    else:
        z_expr = f"1.16-0.12*on/{frames}"
        x_expr = f"(iw-iw/zoom)*on/{frames}"
    vf = (
        f"scale=2400:-2,pad=max(iw\\,2400):max(ih\\,1350):(ow-iw)/2:(oh-ih)/2:black,"
        f"zoompan=z='{z_expr}':x='{x_expr}':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24,"
        f"drawtext=fontfile='{font}':text='{cred}':x=64:y=1024:fontsize=20:fontcolor=white@0.65,"
        f"{NORM}"
    )
    subprocess.run([
        FFMPEG, "-y", "-v", "error", "-framerate", "24", "-loop", "1", "-i", str(img_path),
        "-vf", vf, "-t", f"{dur_s:.3f}", "-an", *VENC, str(out_mp4),
    ], check=True)
    print(f"[OK] Archival KB: {out_mp4.name} ({dur_s:.1f}s)", flush=True)
    return out_mp4


def norm_segment(src: Path, dst: Path, dur_s: float, start_s: float = 0.0, fade_in: float = 0.0, fade_out: float = 0.0) -> Path:
    vf_parts = [NORM]
    if fade_in > 0:
        vf_parts.append(f"fade=t=in:st=0:d={fade_in:.2f}")
    if fade_out > 0:
        vf_parts.append(f"fade=t=out:st={max(0.0, dur_s - fade_out):.2f}:d={fade_out:.2f}")
    cmd = [FFMPEG, "-y", "-v", "error"]
    if start_s > 0:
        cmd += ["-ss", f"{start_s:.3f}"]
    cmd += ["-stream_loop", "-1", "-i", str(src), "-t", f"{dur_s:.3f}", "-vf", ",".join(vf_parts), "-an", *VENC, str(dst)]
    subprocess.run(cmd, check=True)
    return dst


def build_pilot():
    """Assemble Ch01_Hook (0:00-0:44.6s) Mini-Pilot with 1.1s soft dissolves + mixed audio."""
    gan_3d = render_remotion_comp("DC01-3D-GanymedeTerminator12s")
    meta = json.loads((PROJ / "words.json").read_text(encoding="utf-8"))
    ch2_s = [c["start_s"] for c in meta["chapters"] if c["chapter"] == "ch02"][0]
    pilot_dur = round(ch2_s, 3)

    j1 = C3D / "Jup_01_EclipseReveal_1080p24.mp4"
    j2 = C3D / "Jup_02_TerminatorDrift_1080p24.mp4"
    j3 = C3D / "Jup_03_GRS_MoonTransit_1080p24.mp4"
    b2 = V16 / "B2_cycles_jupiter_moons_1080p24.mp4"
    aud = PROJ / "audio" / "dc01_master_14lufs_48k.wav"

    # 12.1 + 9.0 + 8.0 + 12.0 + 8.0 - 4*1.1 = 44.7s
    fc = (
        f"[0:v]{NORM},settb=1/24000[v0];"
        f"[1:v]{NORM},settb=1/24000[v1];"
        f"[2:v]{NORM},settb=1/24000[v2];"
        f"[3:v]{NORM},settb=1/24000[v3];"
        f"[4:v]{NORM},settb=1/24000[v4];"
        f"[v0][v1]xfade=transition=fade:duration=1.1:offset=10.9[x01];"
        f"[x01][v2]xfade=transition=fade:duration=1.1:offset=18.8[x02];"
        f"[x02][v3]xfade=transition=fade:duration=1.1:offset=25.7[x03];"
        f"[x03][v4]xfade=transition=fade:duration=1.1:offset=36.6,format=yuv420p[vout]"
    )
    pilot_mp4 = CLIPS_DIR / "Ch01_MiniPilot_1080p24.mp4"
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-i", str(j1), "-i", str(j2), "-i", str(j3), "-i", str(gan_3d), "-i", str(b2), "-i", str(aud),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "5:a:0", "-t", f"{pilot_dur:.3f}",
        *VENC, *AENC, str(pilot_mp4),
    ], check=True)
    print(f"[OK] Mini-Pilot Ch01: {pilot_mp4} ({pilot_dur:.2f}s, {pilot_mp4.stat().st_size/1e6:.2f} MB)")

    # Extract 4 pilot QA frames into 2x2 sheet
    frames_out = []
    for idx, ts in enumerate([2.0, 14.0, 29.0, 40.0]):
        fp = CLIPS_DIR / f"pilot_f{idx}.jpg"
        subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(pilot_mp4), "-frames:v", "1", str(fp)], check=True)
        frames_out.append(Image.open(fp).resize((960, 540), Image.Resampling.LANCZOS))
    sheet = Image.new("RGB", (1920, 1080), (10, 10, 14))
    for i, im in enumerate(frames_out):
        sheet.paste(im, ((i % 2) * 960, (i // 2) * 540))
    sheet_p = ARTIFACT_DIR / "DC01_MiniPilot_4Spot_QA.jpg"
    sheet.save(sheet_p, quality=92)
    print(f"[OK] Pilot QA Sheet: {sheet_p}")


def build_full():
    meta = json.loads((PROJ / "words.json").read_text(encoding="utf-8"))
    total_dur = float(meta["total_dur_s"])
    ch = {c["chapter"]: c for c in meta["chapters"]}
    plasma = meta["nasa_plasma_window"]

    # 1. Render all 12 Remotion compositions sequentially
    comp_paths = {}
    for cid in REMOTION_COMPS:
        comp_paths[cid] = render_remotion_comp(cid)

    # Free dc01_bundle immediately after Remotion renders complete!
    if BUNDLE.exists():
        shutil.rmtree(BUNDLE, ignore_errors=True)
        print("[OK] Cleaned out/dc01_bundle")

    # 2. Build public-domain NASA archival Ken-Burns clips (20% archival layer)
    kb_juno = build_ken_burns_clip(NASA_DIR / "pia25015_junocam_close.jpg", CLIPS_DIR / "KB_Juno_PJ34_18s.mp4", 18.0, "Credit: NASA / JPL-Caltech / SwRI / MSSS (Juno PJ34, June 2021)", "in")
    kb_galileo_moon = build_ken_burns_clip(NASA_DIR / "pia00716_galileo_ganymede.jpg", CLIPS_DIR / "KB_Galileo_G1_16s.mp4", 16.0, "Credit: NASA / JPL / DLR (Galileo G1 Global Mosaic)", "out")
    kb_usgs_sweep = build_ken_burns_clip(NASA_DIR / "ganymede_usgs_4k.jpg", CLIPS_DIR / "KB_USGS_Furrows_18s.mp4", 18.0, "Credit: NASA / JPL / USGS Astrogeology (Ganymede Global Mosaic)", "out")
    kb_galileo_craft = build_ken_burns_clip(NASA_DIR / "pia00342_galileo_spacecraft.jpg", CLIPS_DIR / "KB_Galileo_Craft_16s.mp4", 16.0, "Credit: NASA Historical Archive (Galileo Spacecraft)", "in")
    kb_juno_out = build_ken_burns_clip(NASA_DIR / "pia25015_junocam_close.jpg", CLIPS_DIR / "KB_Juno_PJ34_Out_16s.mp4", 16.0, "Credit: NASA / JPL-Caltech / SwRI / MSSS (Juno PJ34, 1,038 km Flyby)", "out")

    # 3. Assemble exact timeline segments covering 0.00s -> total_dur (907.42s)
    # Use Ch01_MiniPilot video stream for 0..ch02.start_s, then ordered curated sequence per chapter
    ch1_end = ch["ch02"]["start_s"]
    ch2_end = ch["ch03"]["start_s"]
    ch3_end = ch["ch04a"]["start_s"]
    ch4_end = ch["ch05"]["start_s"]
    ch5_end = ch["ch06"]["start_s"]
    ch6_end = ch["ch07"]["start_s"]

    # Helper to fill a chapter window [t_start, t_end] cleanly from an ordered playlist of (path, target_dur)
    def fill_window(tag: str, t0: float, t1: float, playlist):
        dur_needed = round(t1 - t0, 3)
        seg_files = []
        acc = 0.0
        idx = 0
        while acc < dur_needed - 0.05:
            src, pref_d = playlist[idx % len(playlist)]
            take = min(pref_d, round(dur_needed - acc, 3))
            if take < 0.25:
                break
            out_s = CLIPS_DIR / f"seg_{tag}_{idx:02d}.mp4"
            fi = 0.35 if (idx == 0 and tag != "ch01") else 0.0
            fo = 1.60 if (tag == "ch07" and acc + take >= dur_needed - 0.1) else 0.0
            norm_segment(src, out_s, take, fade_in=fi, fade_out=fo)
            seg_files.append(out_s)
            acc = round(acc + take, 3)
            idx += 1
        return seg_files

    all_segs = []
    # Ch01 (0 -> ch1_end): use smooth 0-hard-cut Mini-Pilot video
    ch01_vid = CLIPS_DIR / "seg_ch01_00.mp4"
    norm_segment(CLIPS_DIR / "Ch01_MiniPilot_1080p24.mp4", ch01_vid, ch1_end)
    all_segs.append(ch01_vid)

    # Ch02: First Domino (Magnetosphere -> Scale Ruler -> Ring Dust -> Laplace Resonance -> Io -> Europa -> Ganymede)
    all_segs += fill_window("ch02", ch1_end, ch2_end, [
        (comp_paths["DC01-3D-GanymedeMagnetosphere14s"], 14.0),
        (comp_paths["DC01-2D-PlanetScale18s"], 18.0),
        (C3D / "Jup_04_BacklitRingDust_1080p24.mp4", 12.0),
        (comp_paths["DC01-2D-LaplaceResonance18s"], 18.0),
        (V16 / "D4_cycles_io_volcanic_caldera_1080p24.mp4", 11.0),
        (C3D / "Eur_05_AlabasterIceFlyby_1080p24.mp4", 12.0),
        (comp_paths["DC01-3D-GanymedeTerminator12s"], 12.0),
        (comp_paths["DC01-2D-PlanetScale18s"], 16.0),
        (V16 / "B2_cycles_jupiter_moons_1080p24.mp4", 10.0),
        (comp_paths["DC01-2D-LaplaceResonance18s"], 14.0),
    ])

    # Ch03: Two-Faced Crust & 7,800km Ancient Cataclysm
    all_segs += fill_window("ch03", ch2_end, ch3_end, [
        (kb_juno, 16.0),
        (kb_galileo_moon, 15.0),
        (comp_paths["DC01-2D-GalileoRegioMap16s"], 16.0),
        (comp_paths["DC01-3D-GanymedeTerminator12s"], 12.0),
        (V16 / "A1_cycles_moon_terminator_1080p24.mp4", 12.0),
        (kb_usgs_sweep, 16.0),
        (V16 / "D2_cycles_interstellar_anomaly_1080p24.mp4", 12.0),
        (comp_paths["DC01-2D-GalileoRegioMap16s"], 16.0),
    ])

    # Ch04: 1996 Galileo World Shift + Real NASA Plasma-Wave Audio aligned right inside WorldShift22s!
    # Split Ch04 cleanly around plasma window so DC01-2D-Galileo1996WorldShift22s plays across the real NASA audio solo!
    ws_start = round(plasma["start_s"] - 11.0, 3)  # Wave activates at p=0.48 (~10.6s into 22s clip) -> matches plasma solo!
    ws_end = round(ws_start + 22.0, 3)
    all_segs += fill_window("ch04_pre", ch3_end, ws_start, [
        (kb_galileo_craft, 16.0),
        (V16 / "B1_cycles_nasa_lro_flyby_1080p24.mp4", 12.0),
        (comp_paths["DC01-3D-GanymedeMagnetosphere14s"], 14.0),
        (kb_galileo_moon, 14.0),
        (V16 / "D1_cycles_earth_dipole_orbits_1080p24.mp4", 12.0),
        (C3D / "Jup_02_TerminatorDrift_1080p24.mp4", 10.0),
    ])
    all_segs += fill_window("ch04_ws", ws_start, ws_end, [
        (comp_paths["DC01-2D-Galileo1996WorldShift22s"], 22.0),
    ])
    all_segs += fill_window("ch04_post", ws_end, ch4_end, [
        (comp_paths["DC01-3D-GanymedeMagnetosphere14s"], 14.0),
        (V16 / "D1_cycles_earth_dipole_orbits_1080p24.mp4", 12.0),
        (comp_paths["DC01-3D-GanymedeAuroraClose12s"], 12.0),
        (C3D / "Jup_03_GRS_MoonTransit_1080p24.mp4", 12.0),
        (comp_paths["DC01-3D-GanymedeMagnetosphere14s"], 14.0),
        (comp_paths["DC01-3D-GanymedeAuroraClose12s"], 12.0),
    ])

    # Ch05: Hubble Rocking Auroras (6 deg vs 2 deg) & 100km Ocean
    all_segs += fill_window("ch05", ch4_end, ch5_end, [
        (comp_paths["DC01-3D-GanymedeAuroraClose12s"], 12.0),
        (comp_paths["DC01-2D-AuroraRocking18s"], 18.0),
        (V16 / "D1_cycles_earth_dipole_orbits_1080p24.mp4", 12.0),
        (comp_paths["DC01-2D-AuroraRocking18s"], 18.0),
        (comp_paths["DC01-2D-OceanVolumeBars15s"], 15.0),
        (V16 / "C1_cycles_europa_3d_cutaway_1080p24.mp4", 14.0),
        (kb_galileo_moon, 16.0),
        (comp_paths["DC01-2D-OceanVolumeBars15s"], 15.0),
        (comp_paths["DC01-3D-GanymedeAuroraClose12s"], 14.0),
    ])

    # Ch06: Ice That Sinks, Multi-Decker Club Sandwich & Juno PJ34
    all_segs += fill_window("ch06", ch5_end, ch6_end, [
        (V16 / "C1_cycles_europa_3d_cutaway_1080p24.mp4", 14.0),
        (comp_paths["DC01-2D-ClubSandwichCutaway22s"], 22.0),
        (V16 / "D4_cycles_io_volcanic_caldera_1080p24.mp4", 14.0),
        (comp_paths["DC01-2D-ClubSandwichCutaway22s"], 22.0),
        (kb_juno, 18.0),
        (kb_usgs_sweep, 18.0),
        (comp_paths["DC01-3D-GanymedeMagnetosphere14s"], 14.0),
        (C3D / "Jup_04_BacklitRingDust_1080p24.mp4", 14.0),
        (kb_juno_out, 16.0),
        (comp_paths["DC01-2D-ClubSandwichCutaway22s"], 22.0),
        (comp_paths["DC01-3D-GanymedeTerminator12s"], 14.0),
        (comp_paths["DC01-3D-GanymedeAuroraClose12s"], 14.0),
    ])

    # Ch07: ESA JUICE 2034 Permanent Orbit & Chilling Cosmic Payoff
    all_segs += fill_window("ch07", ch6_end, total_dur, [
        (V16 / "D3_cycles_spacecraft_scale_lineup_1080p24.mp4", 12.0),
        (comp_paths["DC01-2D-JuiceScoreboard16s"], 16.0),
        (V16 / "B1_cycles_nasa_lro_flyby_1080p24.mp4", 12.0),
        (comp_paths["DC01-3D-JuiceGanymedeOrbit12s"], 12.0),
        (comp_paths["DC01-2D-JuiceScoreboard16s"], 16.0),
        (comp_paths["DC01-3D-GanymedeMagnetosphere14s"], 14.0),
        (comp_paths["DC01-3D-JuiceGanymedeOrbit12s"], 12.0),
        (C3D / "Jup_01_EclipseReveal_1080p24.mp4", 18.0),
    ])

    concat_txt = CLIPS_DIR / "concat_list.txt"
    concat_txt.write_text("\n".join(f"file '{str(p)}'" for p in all_segs) + "\n", encoding="utf-8")

    # 4. Stream-copy concat all uniformly normalized BT.709 tv 1080p24 segments + mux mastered -14 LUFS audio
    final_mp4 = PROJ / "DC-01_FINAL_1080p24.mp4"
    master_wav = PROJ / "audio" / "dc01_master_14lufs_48k.wav"
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-i", str(master_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", *AENC,
        "-movflags", "+faststart", "-shortest",
        str(final_mp4),
    ], check=True)
    print(f"[OK] FINAL MASTER: {final_mp4} ({final_mp4.stat().st_size/1e6:.2f} MB)", flush=True)

    # 5. Pass 1 ffprobe verification + Pass 2 16-Spot 1080p & 360px Visual QA sheets
    probe = json.loads(subprocess.check_output([
        FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(final_mp4)
    ], text=True))
    v_stream = [s for s in probe["streams"] if s["codec_type"] == "video"][0]
    a_stream = [s for s in probe["streams"] if s["codec_type"] == "audio"][0]
    qa_info = {
        "file": str(final_mp4),
        "size_mb": round(final_mp4.stat().st_size / 1e6, 2),
        "duration_s": round(float(probe["format"]["duration"]), 2),
        "video": {
            "codec": v_stream.get("codec_name"),
            "width": v_stream.get("width"),
            "height": v_stream.get("height"),
            "fps": v_stream.get("r_frame_rate"),
            "pix_fmt": v_stream.get("pix_fmt"),
            "color_range": v_stream.get("color_range"),
            "color_space": v_stream.get("color_space"),
        },
        "audio": {
            "codec": a_stream.get("codec_name"),
            "sample_rate": a_stream.get("sample_rate"),
            "channels": a_stream.get("channels"),
        },
    }
    (PROJ / "dc01_ffprobe_qa.json").write_text(json.dumps(qa_info, indent=2), encoding="utf-8")
    print(json.dumps(qa_info, indent=2))

    # Extract 16 evenly spaced frames across full 15:07 runtime + 360px phone check
    dur_f = qa_info["duration_s"]
    sheet_16 = Image.new("RGB", (1920, 1080), (10, 10, 14))
    phone_sheet = Image.new("RGB", (1440, 810), (10, 10, 14))
    for i in range(16):
        ts = 4.0 + (i / 15.0) * (dur_f - 8.0)
        fp = CLIPS_DIR / f"qa16_{i:02d}.jpg"
        subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(final_mp4), "-frames:v", "1", str(fp)], check=True)
        im = Image.open(fp)
        sheet_16.paste(im.resize((480, 270), Image.Resampling.LANCZOS), ((i % 4) * 480, (i // 4) * 270))
        phone_sheet.paste(im.resize((360, 202), Image.Resampling.LANCZOS), ((i % 4) * 360, (i // 4) * 202))
    s16_p = ARTIFACT_DIR / "DC01_QA_16Spot_ContactSheet.jpg"
    p360_p = ARTIFACT_DIR / "DC01_QA_Phone360_Sheet.jpg"
    sheet_16.save(s16_p, quality=92)
    phone_sheet.save(p360_p, quality=90)
    print(f"[OK] 16-Spot Sheet: {s16_p}")
    print(f"[OK] Phone 360px Sheet: {p360_p}")
    print("DC01_FULL_BUILD_PASS")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--full", action="store_true")
    args = ap.parse_args()
    if args.pilot:
        build_pilot()
    if args.full:
        build_full()
