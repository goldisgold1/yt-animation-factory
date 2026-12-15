"""
Assemble all 4 Zero-Slop Step 5 1080p24 BT.709 tv masters + 3 1:1 Side-by-Side review MP4s.
Usage:
  python scripts/assemble_step5_v2_masters.py --layer2-only   # Mux 2D-01 (30s) + BrandSkin (42s)
  python scripts/assemble_step5_v2_masters.py --all           # Mux all 4 + 3 SBS comparisons
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, r"C:\Users\Administrator\.gemini\config\skills\recreate-animation-style\tools")
import extract_negative_style_budget as ensb

FFMPEG = ensb.FFMPEG
BRAIN = r"C:\Users\Administrator\.gemini\antigravity\brain\b72e0a9d-13da-4d2e-bed7-fc2f70f5dad0"
SCRATCH = os.path.join(BRAIN, "scratch")
HOOK_DIR = os.path.join(SCRATCH, "step5_hook_sliceA")
D2_DIR = os.path.join(SCRATCH, "layer2_step4a_2d02")
D1_DIR = os.path.join(SCRATCH, "layer2_step4a_2d01")
WC_DIR = os.path.join(SCRATCH, "layer2_whole_channel")
C3D_DIR = os.path.join(SCRATCH, "cinema_v3_3d")
COMP_DIR = os.path.join(SCRATCH, "spacerace_22_study", "master_1080p_clips")

NORM = "scale=1920:1080:in_range=auto:out_range=tv:out_color_matrix=bt709,setsar=1,fps=24,format=yuv420p"
VENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-movflags", "+faststart"]
AENC = ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2"]


def build_sbs(left_mp4: str, right_mp4: str, out_mp4: str, left_lbl: str, right_lbl: str, footer_lbl: str):
    font = "C\\:/Windows/Fonts/arialbd.ttf"
    ll = left_lbl.replace(":", "\\:")
    rl = right_lbl.replace(":", "\\:")
    fl = footer_lbl.replace(":", "\\:")
    fc = (
        f"[0:v]scale=940:528:in_range=auto:out_range=tv:out_color_matrix=bt709,setsar=1,fps=24,format=yuv420p[l];"
        f"[1:v]scale=940:528:in_range=auto:out_range=tv:out_color_matrix=bt709,setsar=1,fps=24,format=yuv420p[r];"
        f"color=c=0x080C14:s=1920x1080:r=24:d=30.0[bg];"
        f"[bg][l]overlay=16:276[b1];"
        f"[b1][r]overlay=964:276[b2];"
        f"[b2]drawtext=fontfile='{font}':text='{ll}':x=30:y=220:fontsize=26:fontcolor=0x58B8FF,"
        f"drawtext=fontfile='{font}':text='{rl}':x=978:y=220:fontsize=26:fontcolor=0xFFB830,"
        f"drawtext=fontfile='{font}':text='{fl}':x=30:y=842:fontsize=22:fontcolor=0xC8D4E6,"
        f"format=yuv420p[vout]"
    )
    cmd = [
        FFMPEG, "-y", "-v", "error",
        "-i", left_mp4, "-i", right_mp4,
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "0:a:0",
        "-t", "30.0",
        *VENC, *AENC, out_mp4,
    ]
    subprocess.run(cmd, check=True)
    print(f"[OK] SBS: {out_mp4} ({os.path.getsize(out_mp4)/1e6:.2f} MB)")


def assemble_2d01():
    raw = os.path.join(D1_DIR, "Step4B_2D01_OrbitalVector_raw_30s.mp4")
    aud = os.path.join(D1_DIR, "master_2d01_cinema_30s_48k.wav")
    out = os.path.join(D1_DIR, "Step4B_2D01_OrbitalVector_30s_1080p24.mp4")
    subprocess.run([
        FFMPEG, "-y", "-v", "error", "-i", raw, "-i", aud,
        "-vf", NORM, "-map", "0:v:0", "-map", "1:a:0", "-t", "30.0",
        *VENC, *AENC, out,
    ], check=True)
    print(f"[OK] 2D-01 Master: {out} ({os.path.getsize(out)/1e6:.2f} MB)")
    sbs = os.path.join(D1_DIR, "Step4B_2D01_vs_SpaceRace_SliceB_SBS_30s.mp4")
    build_sbs(
        out,
        os.path.join(COMP_DIR, "comp_full_sliceB_pluto_body_30s.mp4"),
        sbs,
        "LEFT: DIZZY COSMOS - LAYER 2 (2D-01 ORBITAL V2)",
        "RIGHT: @TheSpaceRaceYT (SLICE B 1080p MASTER)",
        "ZERO-SLOP V2 | 1 ACTIVE PURPLE PILL | 850-CLUSTER KUIPER BELT | ORCHESTRAL VAULT AUDIO",
    )


def assemble_brand42():
    raw = os.path.join(WC_DIR, "DizzyCosmos_BrandSkin_Layer2_raw_42s.mp4")
    aud = os.path.join(WC_DIR, "master_dizzy_brand_42s_48k.wav")
    out = os.path.join(WC_DIR, "DizzyCosmos_BrandSkin_Layer2_Showcase_42s_1080p24.mp4")
    subprocess.run([
        FFMPEG, "-y", "-v", "error", "-i", raw, "-i", aud,
        "-vf", NORM, "-map", "0:v:0", "-map", "1:a:0", "-t", "42.0",
        *VENC, *AENC, out,
    ], check=True)
    print(f"[OK] BrandSkin 42s Master: {out} ({os.path.getsize(out)/1e6:.2f} MB)")


def assemble_hook():
    j1 = os.path.join(C3D_DIR, "Jup_01_EclipseReveal_1080p24.mp4")
    j2 = os.path.join(C3D_DIR, "Jup_02_TerminatorDrift_1080p24.mp4")
    j3 = os.path.join(C3D_DIR, "Jup_03_GRS_MoonTransit_1080p24.mp4")
    j4 = os.path.join(C3D_DIR, "Jup_04_BacklitRingDust_1080p24.mp4")
    aud = os.path.join(HOOK_DIR, "master_hook_cinema_30s_48k.wav")
    out = os.path.join(HOOK_DIR, "Step5_Hook_CinemaJupiter_30s_1080p24.mp4")

    # 12.17 + 9.0 + 8.0 + 6.5 = 35.67s minus 3 * 1.1s dissolves = 32.37s -> trim cleanly to 30.000s
    # Note: settb=1/24000 MUST come AFTER fps=24!
    fc = (
        f"[0:v]{NORM},settb=1/24000[v0];"
        f"[1:v]{NORM},settb=1/24000[v1];"
        f"[2:v]{NORM},settb=1/24000[v2];"
        f"[3:v]{NORM},settb=1/24000[v3];"
        f"[v0][v1]xfade=transition=fade:duration=1.1:offset=11.0[x01];"
        f"[x01][v2]xfade=transition=fade:duration=1.1:offset=18.85[x02];"
        f"[x02][v3]xfade=transition=fade:duration=1.1:offset=24.80,format=yuv420p[vout]"
    )
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-i", j1, "-i", j2, "-i", j3, "-i", j4, "-i", aud,
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "4:a:0", "-t", "30.0",
        *VENC, *AENC, out,
    ], check=True)
    print(f"[OK] Hook Master: {out} ({os.path.getsize(out)/1e6:.2f} MB)")
    sbs = os.path.join(HOOK_DIR, "Step5_Hook_CinemaJupiter_vs_SpaceRace_SliceA_SBS_30s.mp4")
    build_sbs(
        out,
        os.path.join(COMP_DIR, "comp_full_sliceA_jupiter_hook_30s.mp4"),
        sbs,
        "LEFT: DIZZY COSMOS - JUNOCAM CINEMA JUPITER V3",
        "RIGHT: @TheSpaceRaceYT (SLICE A 1080p MASTER)",
        "STEP 5 ZERO-SLOP V3 | 0 HARD CUTS | 100% ORBITAL JUNOCAM JUPITER + BACKLIT RING DUST",
    )


def assemble_2d02():
    s18 = os.path.join(D2_DIR, "Step4B_2D02_size18s.mp4")
    l4a = os.path.join(C3D_DIR, "Lun_04A_DescentWide_1080p24.mp4")
    l4b = os.path.join(C3D_DIR, "Lun_04B_FootpadMacro_1080p24.mp4")
    p4 = os.path.join(D2_DIR, "Step4B_2D02_physics4s.mp4")
    aud = os.path.join(D2_DIR, "master_2d02_cinema_30s_48k.wav")
    out = os.path.join(D2_DIR, "Step4B_2D02_SizeAndPhysics_30s_1080p24.mp4")

    # Exact Slice C timing: 0..18.2s Size Stage | 18.2..22.6s Wide NASA LM Descent (4.4s) | 22.6..26.0s Macro Footpad (3.4s) | 26.0..30.0s Physics (4.0s)
    fc = (
        f"[0:v]trim=start=0:duration=18.2,setpts=PTS-STARTPTS,{NORM}[v0];"
        f"[1:v]trim=start=0:duration=4.4,setpts=PTS-STARTPTS,{NORM}[v1];"
        f"[2:v]trim=start=0:duration=3.4,setpts=PTS-STARTPTS,{NORM}[v2];"
        f"[3:v]trim=start=0:duration=4.0,setpts=PTS-STARTPTS,{NORM}[v3];"
        f"[v0][v1][v2][v3]concat=n=4:v=1:a=0,format=yuv420p[vout]"
    )
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-i", s18, "-i", l4a, "-i", l4b, "-i", p4, "-i", aud,
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "4:a:0", "-t", "30.0",
        *VENC, *AENC, out,
    ], check=True)
    print(f"[OK] 2D-02 Master: {out} ({os.path.getsize(out)/1e6:.2f} MB)")
    sbs = os.path.join(D2_DIR, "Step4B_2D02_vs_SpaceRace_SliceC_SBS_30s.mp4")
    build_sbs(
        out,
        os.path.join(COMP_DIR, "comp_full_sliceC_artemis_edit_30s.mp4"),
        sbs,
        "LEFT: DIZZY COSMOS - 2D-02 CUTOUTS + NASA LM GLB V3",
        "RIGHT: @TheSpaceRaceYT (SLICE C 1080p MASTER)",
        "STEP 4B ZERO-SLOP V3 | 3D CUTOUTS + ANCHORED STARSHIP | NASA APOLLO LM GLB | 0s FROZEN TAIL",
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--layer2-only", action="store_true")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    assemble_2d01()
    assemble_brand42()
    if args.all or not args.layer2_only:
        assemble_hook()
        assemble_2d02()
    print("=== ASSEMBLY COMPLETE ===")


if __name__ == "__main__":
    main()
