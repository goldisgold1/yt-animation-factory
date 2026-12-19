"""DC-02 hero shots: three cinematic Mercury shots for the Dizzy Cosmos hook, rendered with Blender Cycles on a Colab
GPU (owner's rule, 2026-12-17: render on Colab, never on the owner's PC).

Why (04-BUILD-LOG-DC-02.md, "Side-by-side against Space Race"): our 40 s hook scored 2/5 on style and 2/5 on movement
(too many looks, a nearly static opening planet). Theirs is one textless cinematic look with slow camera moves and
parallax depth. These shots are that look: one hard sun (no atmosphere), pure black space, real NASA/USGS data.

Shots (1920x1080, 24 fps, no text, no UI, no lens flare; only a physically plausible glow around very bright pixels):
  hero_crescent_rise      192 frames (8 s). Mercury as a thin crescent opening out of darkness (phase 142 to 128
                          degrees: a lit sliver about 70 px wide growing to 160 px at full size), slow dolly in with a slight drift, NASA star map behind it plus point stars at
                          several depths for parallax. Sun out of frame. For the line about ice in craters where
                          sunlight never reaches.
  hero_sunrise_limb       180 frames (7.5 s). Low orbit over the night side; the Sun rises over the limb while the
                          relief at the terminator catches the first light; slow push. The Sun's top edge clears the
                          limb at frame `contact_frame` (default 60 = 2.5 s): put that frame on the music drop, or change
                          contact_frame (job.json overrides or --set contact_frame=N).
  hero_messenger_flyover  192 frames (8 s). NASA's MESSENGER model (NASA 3D Resources GLB) over the lit surface, the
                          camera tracking it while the ground slides under. For "MESSENGER circled Mercury for years".
  hero_messenger_orbit    192 frames (8 s). MESSENGER from behind and above in its orbit (4,500 km); Mercury's lit
                          near-half disc fills the lower part of the frame; slow drift. "You can orbit it / tiny tugs".
  hero_messenger_lowpass  144 frames (6 s). MESSENGER large in frame skimming 40 km over dark cratered ground near the
                          terminator (Sun 7 degrees up, long shadows), ground soft through f/1.4 depth of field.
  hero_horizon_glide      192 frames (8 s). No spacecraft: a low glide (70 to 55 km) north over sunlit cratered ground
                          near Discovery Rupes, horizon near the top (ground about 86 % of the frame), warm low Sun from
                          the right, faint stars. For the cliffs and hollows chapters.

Data: albedo = USGS MDIS global colour mosaic 665 m (public domain; lon 0 at the centre, north up); relief = USGS
global DEM 665 m (metres = -10759.503 + value / 65535 * 19728.803, same orientation): real geometric displacement plus
bump from the 8K DEM; stars = NASA SVS 4851 star map. The mosaic has black no-data gaps north of about 60 to 84 N and a
dozen small ones down to about 15 N (08-FOOTAGE-READY-DC-02.md). Every shot is framed so the north polar cap is behind
the limb, in shadow or off screen (checked by --mode plan), the visible lit ground lies in gap-free longitudes, and the
material swaps any leftover no-data pixel for the mean albedo (relief from the DEM still shades it).

Run inside Blender 4.3.2 (the build colab/blender_render_job.py installs and the DC-01 rig used on Colab L4/A100):
  blender -b --factory-startup -noaudio --python-exit-code 1 -P dc02_hero_shots.py -- \
      --job job.json --shot hero_crescent_rise --mode preview --out out
Modes:
  plan     geometry checks only (Sun on screen or not, crescent phase, north cap visible and lit, framing). Also runs in
           plain Python without Blender: python colab/dc02_hero_shots.py --mode plan
  preview  the middle frame of each shot at 50 % (--res-pct), so the look is checked before full renders
  frames   the frames in --frames (for example 1,96,192) at --res-pct
  full     a full-size probe frame (light check, time budget), then every frame as 16-bit TIFF and ffmpeg H.264
           (CRF 14, yuv420p, BT.709 tv range) per shot
Tuning without editing code: job.json "overrides": {"<shot>": {"param": value}} or --set param=value (see COMMON and
SHOTS below; for example exposure, sun_strength, displace_exag, bump_exag, phase0, contact_frame, sky_u).

v3 (2026-12-18, after the v2 preview): the crescent was still nearly black because of its geometry, not its light:
seen from 5 to 6.5 planet radii, only the outer 11 to 16 degrees of the lit half are visible (2 to 9 px at 50 %, mostly
in its own relief shadow); phase now 142 to 128. The plan check now ray-casts the lit ground (share of the frame and
widest lit run); every render reads back the lit pixels and FAILS loudly if they are black (--set light_check=0 to
skip); --set debug_light_only=1 renders a plain white planet; a full render first times one full-size probe frame
and lowers samples to fit budget_min (10 min); full-render frames are uncompressed 16-bit TIFF.

v2 (2026-12-18, after the first Colab preview): the planet is plain Lambert plus a Lommel-Seeliger limb term (v1's
Diffuse roughness 1.0 is Cycles' Oren-Nayar, which keeps only about 4 % of the light when backlit: the crescent came
out a pure black disc); the sky is a true spherical lookup (v1 ran past the star map's pole in a corner and drew a
streak); the flyover has craft-only fill and rim lights, a higher Sun, gentler relief, a faint shadow fill, a warmer
albedo and a higher orbit for a sharper map; the sunrise runs 180 frames.

Render settings: Cycles on the GPU (OPTIX, then CUDA, then the CPU), OpenImageDenoise (the OptiX denoiser crashed on
the Colab L4 in DC-01), adaptive sampling (threshold 0.02, at least 16 samples), 3 bounces, persistent data, motion
blur (half-frame shutter), AgX High Contrast, a split-tone (cool shadows, warm highlights, black stays black), a
subtle vignette and a fog glow only above a high threshold.
Samples and time on a Colab L4 (GUESS: the v2 preview took 2.3 to 2.5 s for one 50 % still including the scene upload
and a 0.5 s PNG save; a full-size animation frame should take about 2.5 to 4.5 s. The full render's probe frame lowers
the samples so each shot lands near budget_min, and the job prints the average and the time left after every frame):
  hero_crescent_rise      64 samples, 192 frames, about 8 to 10 min
  hero_sunrise_limb       64 samples, 180 frames, about 7 to 10 min
  hero_messenger_flyover  96 samples, 192 frames, about 9 to 10 min (capped)
  hero_messenger_orbit    64 samples, 192 frames, about 8 to 10 min
  hero_messenger_lowpass  64 samples, 144 frames, about 6 to 9 min (f/1.4 depth of field adds noise, not time)
  hero_horizon_glide      64 samples, 192 frames, about 9 to 10 min (the whole frame is lit ground)
  plus about 1 to 2 min per shot to start (planet mesh, textures, BVH, OptiX kernels, the probe frame).
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import os
import random
import shutil
import subprocess
import sys
import time

try:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix, Quaternion  # type: ignore
    IN_BLENDER = True
except ImportError:  # plain Python: only --mode plan
    bpy = bmesh = Matrix = Quaternion = None
    IN_BLENDER = False

W, H, FPS = 1920, 1080, 24
R_KM = 2439.4  # radius of the USGS DEM datum (km)
DEM_M0, DEM_RANGE_M = -10759.503, 19728.803  # metres = DEM_M0 + value / 65535 * DEM_RANGE_M
SUN_DEG = 1.4  # angular diameter of the Sun seen from Mercury (1.1 to 1.7 degrees over its orbit)
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ASSET_DEFAULTS = {  # used when neither --job nor a path argument names the file (a local run from the repo)
    "albedo": ["studio/public/spacerace_assets/dc02_mercury/usgs_mdis_global_color_665m_8k.jpg",
               "studio/public/spacerace_assets/dc02_mercury/usgs_mdis_global_color_665m_4k.jpg",
               "studio/public/spacerace_assets/dc02_mercury/usgs_mdis_global_665m_4k_grey.jpg",
               "studio/public/spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg"],
    "dem_bump": ["studio/public/spacerace_assets/dc02_mercury/usgs_mercury_dem_665m_v2_8k_16bit_lon0center.png",
                 "studio/public/spacerace_assets/dc02_mercury/usgs_mercury_dem_665m_v2_4k_16bit_lon0center.png"],
    "dem_geom": ["studio/public/spacerace_assets/dc02_mercury/usgs_mercury_dem_665m_v2_4k_16bit_lon0center.png"],
    "stars": ["studio/public/spacerace_assets/textures/nasa_svs4851_starmap_2020_4k_gal.jpg"],
    "glb": ["studio/public/spacerace_assets/3d_models/nasa_3d_messenger_spacecraft.glb"],
}

# ----------------------------------------------------------------------------------------------------------------------
# Parameters. COMMON applies to every shot; SHOTS adds or replaces per shot; job.json overrides and --set come last.
# ----------------------------------------------------------------------------------------------------------------------
COMMON = {
    "samples": 64, "adaptive_threshold": 0.02, "adaptive_min_samples": 16,
    "max_bounces": 3, "diffuse_bounces": 2, "glossy_bounces": 2, "clamp_indirect": 4.0,
    "motion_blur": True, "shutter": 0.5,
    "view_transform": "AgX", "look": "AgX - High Contrast", "exposure": 0.0,
    "sun_strength": 6.0, "sun_color": [1.0, 0.97, 0.93],
    "sun_disk_radiance": 40.0, "corona": 0.0, "corona_falloff": 2.5,
    "glare_threshold": 1.5, "glare_mix": -0.8, "glare_size": 8,
    "split_tone": 1.0, "tone_cool": [0.93, 0.97, 1.07], "tone_warm": [1.05, 1.0, 0.93],
    "tone_lo": 0.015, "tone_hi": 0.25, "vignette": 0.25,
    "albedo_saturation": 0.45, "albedo_gain": 1.0, "gap_fill_rgb": [0.12, 0.115, 0.11],
    "albedo_tint": [1.07, 1.0, 0.88],  # the USGS enhanced colour leans blue; Mercury reads slightly warm brown-grey
    # Diffuse roughness MUST stay 0 (plain Lambert): Cycles' Oren-Nayar at roughness 1 keeps only about 4 % of the
    # light at phase 150 to 160 degrees (backlit), which rendered the v1 crescent as a pure black disc.
    "diffuse_roughness": 0.0,
    "lunar_ls": 1.0, "ls_max": 6.0,  # Lommel-Seeliger (regolith) limb term: thin crescents and limbs stay bright
    "mesh_lon": 2048, "mesh_lat": 1024, "displace_exag": 2.0, "bump_exag": 1.0,
    "ambient_fill": 0.0, "ambient_rgb": [0.90, 0.95, 1.0],  # faint uniform light for non-camera rays (lifts shadows)
    "sky_strength": 0.6, "sky_black": 0.012, "sky_px": 1.0, "sky_u": 0.30, "sky_v": 0.62, "sky_roll": 25.0,
    "sky_map_w": 4096,
    "star_count": 0, "star_seed": 7, "star_px": 1.0, "star_emission": 3.0,
    "ease": 0.35, "clip_start": 0.05, "clip_end": 1.0e7,
    "crf": 14, "x264_preset": "slow",
    # Fine procedural relief (bump only, km-scale pits and grain) for low, close ground where the 1.9 km/pixel maps
    # run out of detail. 0 = off (real data only).
    "detail_amp": 0.0, "detail_size_km": 2.0,
    # Beyond these latitudes the USGS maps are smeared (south) or empty (north): albedo and relief fade to the mean.
    "polar_fade": [78.0, 84.0],
    # Self-checks. min_lit_frac: share of the frame that should be lit ground (plan check warns below it).
    # light_check: after rendering, the mean brightness of the pixels the plan says are lit ground must be above
    # 0.03 (display 0..1), or the job fails loudly. debug_light_only: a plain white Lambert planet (no maps, no bump),
    # to prove the Sun reaches the ground. budget_min: a full render first times one full-size frame and lowers the
    # samples (never below 24) if the shot would run over this many minutes.
    "min_lit_frac": 0.0, "light_check": 1, "debug_light_only": 0, "budget_min": 10.0,
}

SHOTS = {
    "hero_crescent_rise": {
        "kind": "crescent", "frames": 192, "lens": 50.0, "samples": 64, "units_per_km": 1.0,
        "cam_lat": -14.0,         # camera latitude (planet north = +Z); far enough south that the lit north cap stays behind the limb
        "cam_az0": -90.0, "cam_az1": -87.0,   # slight orbit for drift and parallax
        "dist0_R": 6.5, "dist1_R": 5.3,       # dolly in, in planet radii from the centre
        # Sun-planet-camera angle. v1/v2 used 160 to 148: from 5 to 6.5 planet radii away only the outer 11 to 16 degrees
        # of the lit half are visible, a 2 to 9 px sliver at 50 % that its own relief shadows (the "black disc").
        # 142 to 128 gives a lit sliver about 50 px wide at frame 1 growing to about 125 px (full size).
        "phase0": 142.0, "phase1": 128.0, "min_lit_frac": 0.005,
        "sun_beta": 12.0,                     # on-screen angle of the Sun side (0 right, 90 up)
        "planet_screen0": [0.20, -0.10], "planet_screen1": [0.20, -0.02],  # planet centre on screen (-1..1), rising
        "lune_lon": -40.0,                    # planet longitude at the centre of the lit crescent (gap-free band)
        "exposure": 0.5, "displace_exag": 1.0, "bump_exag": 0.5,  # true relief: exaggerated relief shadows a backlit sliver
        "glare_threshold": 1.0,
        "star_count": 700, "star_near": 1.6, "star_far": 14.0,  # point stars from 1.6 to 14 camera distances
        "sky_u": 0.30, "sky_v": 0.62, "sky_roll": 25.0,
    },
    "hero_sunrise_limb": {
        # 180 frames (7.5 s) since v2 so the edit plays it at full speed from 2.07 s; the descent and the lens push keep
        # the per-second rates of the approved v1 preview (144 frames: 220 to 200 km, 35 to 37 mm).
        "kind": "limb", "frames": 180, "lens": 35.0, "lens1": 37.5, "samples": 64, "units_per_km": 1.0,
        "alt0_km": 220.0, "alt1_km": 195.0,   # low orbit (MESSENGER's closest passes were about 200 km), slow descent
        "sun_az": 12.0,                       # Sun azimuth right of the flight direction (degrees)
        "cam_yaw": 4.0, "cam_roll": -2.0,     # look a little toward the Sun; slight tilt
        "contact_frame": 60,                  # frame at which the Sun's top edge clears the limb (the music drop)
        "orbit_deg_per_s": 1.0,               # flight along the orbit (central angle); the Sun ends 1.5 diameters up
        "horizon_y": -0.30,                   # horizon height on screen (-1 bottom, 1 top)
        "target_lat": -33.0, "target_lon": 88.0,   # the ground where the light breaks (Rembrandt basin region)
        "north_hint": [-1.0, 0.0, 0.0],
        "win_deg": 11.0, "dense_step": 0.04, "mesh_lon": 1024, "mesh_lat": 512,
        "exposure": 0.8, "displace_exag": 1.5, "bump_exag": 0.8,
        "corona": 3.0, "glare_threshold": 2.0, "glare_mix": -0.75,
        "star_count": 500, "star_d0_km": 6000.0, "star_d1_km": 60000.0,
        "sky_u": 0.72, "sky_v": 0.58, "sky_roll": -15.0,
    },
    "hero_messenger_flyover": {
        "kind": "flyover", "frames": 192, "lens": 35.0, "samples": 96, "units_per_km": 10.0,
        # 1500 km, not lower: the 8K map is 1.9 km a pixel, so the ground must be far enough for a map pixel to cover
        # about 2 screen pixels (v1 at 800 km: about 3.3, soft). A lower orbit or a longer lens makes it softer.
        "alt_km": 1500.0,
        "nadir_lat": -20.0, "nadir_lon": -30.0, "north_hint": [0.0, 1.0, 0.0],
        "orbit_deg": 4.0,                     # the ground slides 4 degrees (about 170 km) under the spacecraft
        "sun_az": 20.0, "sun_el": 38.0, "physical_sun": True,  # higher Sun: shorter crater shadows (v1 25: ink blots)
        "heading0": 70.0, "heading1": 88.0, "roll0": -4.0, "roll1": 2.0,
        "horizon_y": 0.50,
        "craft_screen": [-0.04, -0.18], "craft_dist0": 13.0, "craft_dist1": 9.5, "craft_span": 6.0,
        "dof_fstop": 5.6,                     # v1 f/2.8 blurred the ground a further 2 px
        # Craft-only lights (light linking; their 1/d^2 falloff also keeps them off the planet): a soft fill from the
        # camera side and a warm rim from behind, as a fraction of the Sun's irradiance. The sunshade still shades the body.
        "craft_fill": 0.20, "craft_rim": 0.35, "craft_fill_dist": 14.0, "craft_rim_dist": 12.0,
        "sun_strength": 3.0, "exposure": -0.6, "displace_exag": 0.4, "bump_exag": 0.7,
        "ambient_fill": 0.04,                 # lifts crater shadows to dark grey instead of ink black
        "glossy_bounces": 3, "max_bounces": 4,
        "sky_strength": 0.4, "sky_u": 0.18, "sky_v": 0.40, "sky_roll": 10.0, "min_lit_frac": 0.4,
    },
    # Picture v3 (stills market check: no 3D spacecraft yet, too many small objects on black, too few bright frames).
    "hero_messenger_orbit": {  # "you can orbit it / tiny tugs on every pass"
        "kind": "orbit", "frames": 192, "lens": 35.0, "samples": 64, "units_per_km": 1.0,
        "alt_km": 4500.0,                     # MESSENGER's orbit ran 200 to 15,000 km; Mercury fills the lower half
        "heading0": 84.0, "heading1": 94.0, "pitch0": 24.0, "pitch1": 21.0, "roll0": -3.0, "roll1": 2.0,
        "craft_screen": [0.06, 0.30], "craft_dist0": 12.5, "craft_dist1": 10.0, "craft_span": 6.0,
        "planet_screen": [-0.35, -1.0],       # planet centre at the bottom edge, left: its lit half sits mid-frame
        "target_lat": -30.0, "target_lon": -45.0,  # ground under the camera (gap-free; north pole beyond the limb)
        "sun_back": 5.0,                      # Sun from screen right, tilted a little away from the camera: a near-half disc
        "physical_sun": True, "orbit_deg": 2.0,
        "craft_fill": 0.20, "craft_rim": 0.35, "craft_fill_dist": 14.0, "craft_rim_dist": 12.0,
        "dof_fstop": 8.0, "sun_strength": 3.0, "exposure": -0.4, "displace_exag": 1.0, "bump_exag": 0.7,
        "ambient_fill": 0.03, "sky_strength": 0.5, "sky_u": 0.30, "sky_v": 0.55, "sky_roll": -20.0, "min_lit_frac": 0.12,
    },
    "hero_messenger_lowpass": {  # "MESSENGER's final low passes"
        "kind": "flyover", "frames": 144, "lens": 35.0, "samples": 64, "units_per_km": 100.0,
        "alt_km": 40.0,                       # final passes went down to about 25 km
        "nadir_lat": -25.0, "nadir_lon": 10.0, "north_hint": [0.0, 1.0, 0.0],
        "orbit_deg": 2.0,                     # fast, low pass: the ground streams under the craft
        "sun_az": 35.0, "sun_el": 7.0, "physical_sun": False,  # near the terminator: long shadows (Sun 7 deg up)
        "heading0": 78.0, "heading1": 92.0, "roll0": 3.0, "roll1": -2.0,
        "horizon_y": 0.55,
        "craft_screen": [0.0, -0.08], "craft_dist0": 7.5, "craft_dist1": 6.2, "craft_span": 6.0,
        "dof_fstop": 1.4,                     # the ground goes soft (about 14 px), so map pixels never show
        "craft_fill": 0.20, "craft_rim": 0.40, "craft_fill_dist": 10.0, "craft_rim_dist": 9.0,
        "win_deg": 12.0, "win_ahead_deg": 4.0, "dense_step": 0.04, "mesh_lon": 1024, "mesh_lat": 512,
        "sun_strength": 4.0, "exposure": 0.0, "displace_exag": 1.0, "bump_exag": 0.8, "ambient_fill": 0.02,
        "detail_amp": 0.015, "sky_strength": 0.35, "sky_u": 0.62, "sky_v": 0.45, "sky_roll": 15.0, "min_lit_frac": 0.15,
    },
    "hero_horizon_glide": {  # cliffs and hollows chapters: "still on the move", "something evaporating"
        "kind": "glide", "frames": 192, "lens": 35.0, "samples": 64, "units_per_km": 1.0,
        "alt0_km": 70.0, "alt1_km": 55.0,     # gliding lower and forward (lower: the 1.9 km map pixels blow up)
        "track_deg": 1.5,                     # about 64 km over 8 s
        "target_lat": -50.0, "target_lon": -40.0,  # rugged cratered terrain near Discovery Rupes, flying north
        "sun_az": 80.0, "sun_el": 12.0,       # warm, low, from the right; out of frame
        "sun_color": [1.0, 0.92, 0.82],
        "cam_yaw": 0.0, "roll0": -2.0, "roll1": 1.0, "horizon_y": 0.75,  # ground fills about 85 % of the frame
        "win_deg": 9.0, "dense_step": 0.03, "mesh_lon": 1024, "mesh_lat": 512,
        "sun_strength": 4.0, "exposure": 0.0, "displace_exag": 1.5, "bump_exag": 0.8, "ambient_fill": 0.02,
        "detail_amp": 0.02, "detail_size_km": 2.0,
        "sky_strength": 0.35, "sky_u": 0.40, "sky_v": 0.60, "sky_roll": 0.0, "min_lit_frac": 0.6,
    },
}


def params_for(name: str, job: dict | None, sets: list[str] | None) -> dict:
    if name not in SHOTS:
        raise SystemExit(f"unknown shot {name}; known: {', '.join(SHOTS)}")
    P = copy.deepcopy(COMMON)
    P.update(copy.deepcopy(SHOTS[name]))
    if job:
        P.update(copy.deepcopy((job.get("overrides") or {}).get(name, {})))
        if job.get("albedo_mean_rgb"):
            P["gap_fill_rgb"] = list(job["albedo_mean_rgb"])
    for kv in sets or []:
        k, _, v = kv.partition("=")
        try:
            P[k.strip()] = json.loads(v)
        except json.JSONDecodeError:
            P[k.strip()] = v
    P["name"] = name
    return P


# ----------------------------------------------------------------------------------------------------------------------
# Small vector maths (pure Python, so --mode plan runs without Blender). Matrices are row-major 3x3 tuples.
# ----------------------------------------------------------------------------------------------------------------------
def v_add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def v_sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def v_mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def v_dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def v_cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def v_len(a): return math.sqrt(v_dot(a, a))
def lerp(a, b, t): return a + (b - a) * t


def v_norm(a):
    n = v_len(a)
    return (a[0] / n, a[1] / n, a[2] / n) if n > 1e-12 else (0.0, 0.0, 0.0)


def m_cols(x, y, z):
    return ((x[0], y[0], z[0]), (x[1], y[1], z[1]), (x[2], y[2], z[2]))


def m_col(m, i): return (m[0][i], m[1][i], m[2][i])
def m_T(m): return tuple(tuple(m[c][r] for c in range(3)) for r in range(3))
def m_vec(m, v): return tuple(m[r][0] * v[0] + m[r][1] * v[1] + m[r][2] * v[2] for r in range(3))
def m_mul(a, b): return tuple(tuple(sum(a[r][k] * b[k][c] for k in range(3)) for c in range(3)) for r in range(3))


def rot_axis(axis, ang):
    x, y, z = v_norm(axis)
    c, s, t = math.cos(ang), math.sin(ang), 1 - math.cos(ang)
    return ((t * x * x + c, t * x * y - s * z, t * x * z + s * y),
            (t * x * y + s * z, t * y * y + c, t * y * z - s * x),
            (t * x * z - s * y, t * y * z + s * x, t * z * z + c))


def rot_between(a, b):
    """Rotation that maps unit vector a onto unit vector b (the shortest one)."""
    ax = v_cross(a, b)
    s, c = v_len(ax), v_dot(a, b)
    if s < 1e-12:
        if c > 0:
            return ((1, 0, 0), (0, 1, 0), (0, 0, 1))
        perp = v_norm(v_cross(a, (1, 0, 0) if abs(a[0]) < 0.9 else (0, 1, 0)))
        return rot_axis(perp, math.pi)
    return rot_axis(ax, math.atan2(s, c))


def quat_from_m(m):
    tr = m[0][0] + m[1][1] + m[2][2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        return (0.25 * s, (m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s)
    if m[0][0] > m[1][1] and m[0][0] > m[2][2]:
        s = math.sqrt(1.0 + m[0][0] - m[1][1] - m[2][2]) * 2
        return ((m[2][1] - m[1][2]) / s, 0.25 * s, (m[0][1] + m[1][0]) / s, (m[0][2] + m[2][0]) / s)
    if m[1][1] > m[2][2]:
        s = math.sqrt(1.0 + m[1][1] - m[0][0] - m[2][2]) * 2
        return ((m[0][2] - m[2][0]) / s, (m[0][1] + m[1][0]) / s, 0.25 * s, (m[1][2] + m[2][1]) / s)
    s = math.sqrt(1.0 + m[2][2] - m[0][0] - m[1][1]) * 2
    return ((m[1][0] - m[0][1]) / s, (m[0][2] + m[2][0]) / s, (m[1][2] + m[2][1]) / s, 0.25 * s)


def sph(lat_deg, lon_deg):
    la, lo = math.radians(lat_deg), math.radians(lon_deg)
    return (math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))


def latlon(v):
    v = v_norm(v)
    return math.degrees(math.asin(max(-1.0, min(1.0, v[2])))), math.degrees(math.atan2(v[1], v[0]))


def orient(lat, lon, n_w, north_hint):
    """Planet rotation that puts surface point (lat, lon) on world direction n_w with local north toward north_hint."""
    r_l = sph(lat, lon)
    la, lo = math.radians(lat), math.radians(lon)
    t_l = (-math.sin(la) * math.cos(lo), -math.sin(la) * math.sin(lo), math.cos(la))
    n_w = v_norm(n_w)
    h = v_norm(v_sub(north_hint, v_mul(n_w, v_dot(north_hint, n_w))))
    return m_mul(m_cols(n_w, h, v_cross(n_w, h)), m_T(m_cols(r_l, t_l, v_cross(r_l, t_l))))


def ease(t, a):
    return (1 - a) * t + a * (0.5 - 0.5 * math.cos(math.pi * t))


def roll_basis(X, Y, f, roll):
    """Turn the camera's right/up vectors about the forward axis by roll (radians, positive = counter-clockwise)."""
    c, s = math.cos(roll), math.sin(roll)
    return v_add(v_mul(X, c), v_mul(Y, s)), v_add(v_mul(X, -s), v_mul(Y, c))


def tan_half(lens):
    tx = 18.0 / lens  # 36 mm sensor width, horizontal fit
    return tx, tx * H / W


def screen_offset(B, ox, oy, tx, ty):
    """Rotate camera basis B so that what was dead ahead appears at screen position (ox, oy)."""
    q = v_norm((ox * tx, oy * ty, -1.0))
    return m_mul(B, rot_between(q, (0.0, 0.0, -1.0)))


def axis_samples(n, lo, hi, periodic, win=None):
    """Sorted sample positions (degrees) on (lo, hi): n even cells, plus a dense window (centre, half width, step)."""
    step = (hi - lo) / n
    pts = [lo + (i + 0.5) * step for i in range(n)]
    if win:
        c, hw, ds = win

        def inside(x):
            d = x - c
            if periodic:
                d = (d + 180.0) % 360.0 - 180.0
            return abs(d) <= hw

        pts = [x for x in pts if not inside(x)]
        for k in range(int(round(2 * hw / ds)) + 1):
            x = c - hw + k * ds
            if periodic:
                x = (x - lo) % (hi - lo) + lo
            elif not (lo < x < hi):
                continue
            pts.append(x)
    pts.sort()
    out = []
    for x in pts:
        if not out or x - out[-1] > 1e-6:
            out.append(x)
    return out


# ----------------------------------------------------------------------------------------------------------------------
# Shot plans: everything per frame (camera, Sun, planet orientation, stars) as plain numbers.
# ----------------------------------------------------------------------------------------------------------------------
def make_stars(P, cam_mean, fwd_mean, d0, d1, lens):
    rng = random.Random(P["star_seed"])
    tx, ty = tan_half(lens)
    half = math.atan(math.hypot(tx, ty)) + math.radians(6)
    pix = 2 * math.atan(tx) / W
    a = v_norm(v_cross(fwd_mean, (0, 0, 1) if abs(fwd_mean[2]) < 0.9 else (1, 0, 0)))
    b = v_cross(fwd_mean, a)
    palette = [((0.80, 0.88, 1.0), 0.25), ((1.0, 1.0, 1.0), 0.40), ((1.0, 0.93, 0.80), 0.25), ((1.0, 0.80, 0.62), 0.10)]
    stars = []
    for _ in range(int(P["star_count"])):
        cos_t = 1 - rng.random() * (1 - math.cos(half))
        th, ph = math.acos(cos_t), rng.random() * 2 * math.pi
        d = v_norm(v_add(v_mul(fwd_mean, math.cos(th)), v_add(v_mul(a, math.sin(th) * math.cos(ph)), v_mul(b, math.sin(th) * math.sin(ph)))))
        dist = d0 * (d1 / d0) ** rng.random()
        bright = 10 ** (-0.4 * rng.uniform(0.0, 5.0))
        x, acc = rng.random(), 0.0
        rgb = palette[-1][0]
        for col, wgt in palette:
            acc += wgt
            if x <= acc:
                rgb = col
                break
        radius = P["star_px"] * 0.5 * pix * dist * (0.8 + 0.6 * math.sqrt(bright))
        stars.append((v_add(cam_mean, v_mul(d, dist)), radius, rgb, bright))
    return stars


def sky_spec(P, B_mid, lens):
    """The star map as seen through the shot: angles from the shot's mean view axis are magnified by k (so a 4K map
    gives about one map pixel per screen pixel), then looked up on the sphere around the map point (sky_u, sky_v).
    A true spherical lookup: v1 used (u, v) linear in the angles, which ran past the map's pole in the corners and
    stretched its polar rows into streaks."""
    X, Y, Z = m_col(B_mid, 0), m_col(B_mid, 1), m_col(B_mid, 2)
    X, Y = roll_basis(X, Y, v_mul(Z, -1), math.radians(P["sky_roll"]))
    tx, _ = tan_half(lens)
    hfov = 2 * math.degrees(math.atan(tx))
    k = (W / hfov) / (P["sky_map_w"] / 360.0) / P["sky_px"]
    lon, lat = (P["sky_u"] - 0.5) * 2 * math.pi, (P["sky_v"] - 0.5) * math.pi
    c = (math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))
    up_m = (-math.sin(lat) * math.cos(lon), -math.sin(lat) * math.sin(lon), math.cos(lat))
    right_m = v_cross(up_m, c)  # east, so the map reads left to right on screen as in v1
    return {"right": X, "up": Y, "back": Z, "k": k, "u0": P["sky_u"], "v0": P["sky_v"], "lens": lens,
            "c": c, "up_m": up_m, "right_m": right_m}


def sky_lookup(sk, d):
    """Map (u, v) of world direction d, exactly as the world shader computes it."""
    x, y, z = v_dot(d, sk["right"]), v_dot(d, sk["up"]), v_dot(d, sk["back"])
    rho = math.hypot(x, y)
    a2 = min(sk["k"] * math.atan2(rho, -z), math.pi)
    s = math.sin(a2) / max(rho, 1e-6)
    dm = v_add(v_add(v_mul(sk["right_m"], s * x), v_mul(sk["up_m"], s * y)), v_mul(sk["c"], math.cos(a2)))
    la, lo = latlon(dm)
    return 0.5 + lo / 360.0, 0.5 + la / 180.0, la


def plan_crescent(P):
    N = P["frames"]
    R = R_KM * P["units_per_km"]
    lat_c = math.radians(P["cam_lat"])
    tx, ty = tan_half(P["lens"])
    fr = []
    for i in range(N):
        t = i / (N - 1) if N > 1 else 0.5
        e = ease(t, P["ease"])
        dist = lerp(P["dist0_R"], P["dist1_R"], e) * R
        az_c = math.radians(lerp(P["cam_az0"], P["cam_az1"], e))
        C = (math.cos(lat_c) * math.cos(az_c), math.cos(lat_c) * math.sin(az_c), math.sin(lat_c))
        phase = math.radians(lerp(P["phase0"], P["phase1"], e))
        delta = math.acos(max(-1.0, min(1.0, math.cos(phase) / math.cos(lat_c))))
        az_s = az_c + delta  # the Sun stays in the planet's equatorial plane, as on the real Mercury
        S = (math.cos(az_s), math.sin(az_s), 0.0)
        f = v_mul(C, -1.0)
        u0 = v_norm(v_sub(S, v_mul(f, v_dot(S, f))))
        w = v_cross(u0, f)
        beta = math.radians(P["sun_beta"])
        X = v_sub(v_mul(u0, math.cos(beta)), v_mul(w, math.sin(beta)))
        Y = v_add(v_mul(u0, math.sin(beta)), v_mul(w, math.cos(beta)))
        B = m_cols(X, Y, v_mul(f, -1.0))
        ox = lerp(P["planet_screen0"][0], P["planet_screen1"][0], e)
        oy = lerp(P["planet_screen0"][1], P["planet_screen1"][1], e)
        B = screen_offset(B, ox, oy, tx, ty)
        fr.append({"cam": v_mul(C, dist), "B": B, "S": S, "lens": P["lens"]})
    # Turn the planet about its axis so the lit crescent (mid frame) sits on longitude lune_lon.
    mid = fr[N // 2]
    cam, S = mid["cam"], mid["S"]
    xs = ys = 0.0
    for k in range(720):
        a = math.radians(k * 0.5)
        n = (math.cos(a), math.sin(a), 0.0)
        if v_dot(n, cam) > R and v_dot(n, S) > 0:
            xs, ys = xs + math.cos(a), ys + math.sin(a)
    lune_az = math.atan2(ys, xs)
    lam = lune_az - math.radians(P["lune_lon"])
    rot = rot_axis((0, 0, 1), lam)
    for x in fr:
        x["rot"] = rot
    cam_mean = v_mul(v_add(fr[0]["cam"], fr[-1]["cam"]), 0.5)
    fwd_mean = v_norm(v_mul(cam_mean, -1.0))
    dmean = v_len(cam_mean)
    stars = make_stars(P, cam_mean, fwd_mean, P["star_near"] * dmean, P["star_far"] * dmean, P["lens"]) if P["star_count"] else []
    lons = axis_samples(P["mesh_lon"], -180.0, 180.0, True)
    lats = axis_samples(P["mesh_lat"], -90.0, 90.0, False)
    return {"frames": fr, "center": (0.0, 0.0, 0.0), "R": R, "lons": lons, "lats": lats, "stars": stars,
            "sky": sky_spec(P, mid["B"], P["lens"]), "craft": None, "dof": None,
            "animated_sun": True, "animated_planet": False, "animated_lens": False}


def plan_limb(P):
    N = P["frames"]
    upk = P["units_per_km"]
    R = R_KM * upk
    psi = math.radians(P["sun_az"])
    S = (math.sin(psi), math.cos(psi), 0.0)
    r_s = math.radians(SUN_DEG / 2)
    fc = int(P["contact_frame"])

    def alt(i):
        return lerp(P["alt0_km"], P["alt1_km"], i / (N - 1)) * upk

    def dip(h):
        return math.acos(R / (R + h))

    d_c = dip(alt(fc - 1))
    gam_c = math.asin(min(1.0, math.sin(d_c + r_s) / math.cos(psi)))
    rate = math.radians(P["orbit_deg_per_s"]) / FPS
    fr = []
    for i in range(N):
        t = i / (N - 1)
        lens = lerp(P["lens"], P.get("lens1", P["lens"]), ease(t, P["ease"]))
        tx, ty = tan_half(lens)
        h = alt(i)
        gam = gam_c + rate * (fc - (i + 1))
        n_c = (0.0, -math.sin(gam), math.cos(gam))
        t_fwd = (0.0, math.cos(gam), math.sin(gam))
        pitch = dip(h) + math.atan(P["horizon_y"] * ty)
        h_dir = m_vec(rot_axis(n_c, -math.radians(P["cam_yaw"])), t_fwd)
        f = v_norm(v_sub(v_mul(h_dir, math.cos(pitch)), v_mul(n_c, math.sin(pitch))))
        X = v_norm(v_cross(f, n_c))
        Y = v_cross(X, f)
        X, Y = roll_basis(X, Y, f, math.radians(P["cam_roll"]))
        fr.append({"cam": v_mul(n_c, R + h), "B": m_cols(X, Y, v_mul(f, -1.0)), "S": S, "lens": lens})
    # The ground where the light breaks at contact (toward the Sun's azimuth) gets the chosen region.
    n_cc = (0.0, -math.sin(gam_c), math.cos(gam_c))
    hv = v_norm(v_sub(S, v_mul(n_cc, v_dot(S, n_cc))))
    n_h = v_norm(v_add(v_mul(n_cc, math.cos(d_c)), v_mul(hv, math.sin(d_c))))
    rot = orient(P["target_lat"], P["target_lon"], n_h, tuple(P["north_hint"]))
    for x in fr:
        x["rot"] = rot
    cam_mean = fr[N // 2]["cam"]
    fwd_mean = v_mul(m_col(fr[N // 2]["B"], 2), -1.0)
    stars = make_stars(P, cam_mean, fwd_mean, P["star_d0_km"] * upk, P["star_d1_km"] * upk, P["lens"]) if P["star_count"] else []
    wlat = P["win_deg"]
    wlon = min(60.0, wlat / max(0.2, math.cos(math.radians(P["target_lat"]))))
    lons = axis_samples(P["mesh_lon"], -180.0, 180.0, True, (P["target_lon"], wlon, P["dense_step"]))
    lats = axis_samples(P["mesh_lat"], -90.0, 90.0, False, (P["target_lat"], wlat, P["dense_step"]))
    return {"frames": fr, "center": (0.0, 0.0, 0.0), "R": R, "lons": lons, "lats": lats, "stars": stars,
            "sky": sky_spec(P, fr[N // 2]["B"], P["lens"]), "craft": None, "dof": None,
            "animated_sun": False, "animated_planet": False, "animated_lens": P.get("lens1", P["lens"]) != P["lens"],
            "contact_frame": fc}


def plan_flyover(P):
    N = P["frames"]
    upk = P["units_per_km"]
    R = R_KM * upk
    alt = P["alt_km"] * upk
    Pc = (0.0, 0.0, -(R + alt))
    R0 = orient(P["nadir_lat"], P["nadir_lon"], (0, 0, 1), tuple(P["north_hint"]))
    rots = [m_mul(rot_axis((1, 0, 0), math.radians(P["orbit_deg"]) * i / (N - 1)), R0) for i in range(N)]
    az, el = math.radians(P["sun_az"]), math.radians(P["sun_el"])
    S = (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))
    if P["physical_sun"]:  # the Sun in the planet's equatorial plane, as on the real Mercury
        Nw = m_vec(rots[N // 2], (0, 0, 1))
        S = v_norm(v_sub(S, v_mul(Nw, v_dot(S, Nw))))
    d = math.acos(R / (R + alt))
    fr = []
    fwds = (0.0, 0.0, 0.0)
    for i in range(N):
        t = i / (N - 1)
        e = ease(t, P["ease"])
        tx, ty = tan_half(P["lens"])
        hd = math.radians(lerp(P["heading0"], P["heading1"], e))
        pitch = d + math.atan(P["horizon_y"] * ty)
        f = (math.cos(pitch) * math.cos(hd), math.cos(pitch) * math.sin(hd), -math.sin(pitch))
        X = v_norm(v_cross(f, (0, 0, 1)))
        Y = v_cross(X, f)
        X, Y = roll_basis(X, Y, f, math.radians(lerp(P["roll0"], P["roll1"], e)))
        B = m_cols(X, Y, v_mul(f, -1.0))
        sx, sy = P["craft_screen"]
        ray = m_vec(B, v_norm((sx * tx, sy * ty, -1.0)))
        dist = lerp(P["craft_dist0"], P["craft_dist1"], e)
        fr.append({"cam": v_mul(ray, -dist), "B": B, "S": S, "lens": P["lens"], "rot": rots[i]})
        fwds = v_add(fwds, f)
    v_mean = v_norm(fwds)
    A = v_cross(S, v_mean)
    if v_len(A) < 1e-3:
        A = v_cross(S, (0, 0, 1))
    A = v_norm(A)
    craft_rot = m_cols(S, A, v_cross(S, A))  # columns: where the craft's sun axis, panel axis and third axis point
    # Craft-only lights: fill from the camera side (up and left of the lens), rim from behind the craft and above.
    Bm = fr[N // 2]["B"]
    u_c = v_norm(fr[N // 2]["cam"])
    fill_pos = v_mul(v_norm(v_add(u_c, v_add(v_mul(m_col(Bm, 1), 0.5), v_mul(m_col(Bm, 0), -0.4)))), P["craft_fill_dist"])
    rim_pos = v_mul(v_norm(v_add(v_mul(u_c, -1.0), (0.0, 0.0, 0.6))), P["craft_rim_dist"])
    if P.get("win_deg"):  # low passes: a dense patch of mesh over the ground in view (north of the nadir)
        clat, clon = P["nadir_lat"] + P.get("win_ahead_deg", 0.0), P["nadir_lon"]
        wl = P["win_deg"]
        lons = axis_samples(P["mesh_lon"], -180.0, 180.0, True, (clon, min(60.0, wl / max(0.2, math.cos(math.radians(clat)))), P["dense_step"]))
        lats = axis_samples(P["mesh_lat"], -90.0, 90.0, False, (clat, wl, P["dense_step"]))
    else:
        lons = axis_samples(P["mesh_lon"], -180.0, 180.0, True)
        lats = axis_samples(P["mesh_lat"], -90.0, 90.0, False)
    return {"frames": fr, "center": Pc, "R": R, "lons": lons, "lats": lats, "stars": [],
            "sky": sky_spec(P, fr[N // 2]["B"], P["lens"]),
            "craft": {"rot": craft_rot, "span": P["craft_span"], "fill_pos": fill_pos, "rim_pos": rim_pos},
            "dof": {"fstop": P["dof_fstop"]}, "animated_sun": False, "animated_planet": True, "animated_lens": False}


def camera_basis(heading, pitch, roll):
    """Camera looking along compass heading (radians from +X toward +Y), pitched down, rolled; world up +Z."""
    f = (math.cos(pitch) * math.cos(heading), math.cos(pitch) * math.sin(heading), -math.sin(pitch))
    X = v_norm(v_cross(f, (0, 0, 1)))
    Y = v_cross(X, f)
    X, Y = roll_basis(X, Y, f, roll)
    return m_cols(X, Y, v_mul(f, -1.0)), f


def plan_orbit(P):
    """MESSENGER from behind and above in its orbit; Mercury's lit half-to-crescent disc fills the lower half."""
    N = P["frames"]
    upk = P["units_per_km"]
    R = R_KM * upk
    D = R + P["alt_km"] * upk
    tx, ty = tan_half(P["lens"])
    fr = []
    fwds = (0.0, 0.0, 0.0)
    for i in range(N):
        e = ease(i / (N - 1), P["ease"])
        B, f = camera_basis(math.radians(lerp(P["heading0"], P["heading1"], e)), math.radians(lerp(P["pitch0"], P["pitch1"], e)),
                            math.radians(lerp(P["roll0"], P["roll1"], e)))
        sx, sy = P["craft_screen"]
        ray = m_vec(B, v_norm((sx * tx, sy * ty, -1.0)))
        fr.append({"cam": v_mul(ray, -lerp(P["craft_dist0"], P["craft_dist1"], e)), "B": B, "lens": P["lens"]})
        fwds = v_add(fwds, f)
    mid = fr[N // 2]
    px, py = P["planet_screen"]
    Pc = v_add(mid["cam"], v_mul(m_vec(mid["B"], v_norm((px * tx, py * ty, -1.0))), D))
    sub = v_norm(v_sub(mid["cam"], Pc))
    right, up = m_col(mid["B"], 0), m_col(mid["B"], 1)
    rot0 = orient(P["target_lat"], P["target_lon"], sub, up)
    a = math.radians(P["sun_back"])
    S = v_norm(v_add(v_mul(right, math.cos(a)), v_mul(v_mul(sub, -1.0), math.sin(a))))
    if P["physical_sun"]:
        Nw = m_vec(rot0, (0, 0, 1))
        S = v_norm(v_sub(S, v_mul(Nw, v_dot(S, Nw))))
    for i, x in enumerate(fr):
        x["S"] = S
        x["rot"] = m_mul(rot_axis(right, math.radians(P["orbit_deg"]) * i / (N - 1)), rot0)
    v_mean = v_norm(fwds)
    A = v_norm(v_cross(S, v_mean))
    u_c = v_norm(mid["cam"])
    fill_pos = v_mul(v_norm(v_add(u_c, v_add(v_mul(up, 0.5), v_mul(right, -0.4)))), P["craft_fill_dist"])
    rim_pos = v_mul(v_norm(v_add(v_mul(u_c, -1.0), (0.0, 0.0, 0.6))), P["craft_rim_dist"])
    return {"frames": fr, "center": Pc, "R": R, "lons": axis_samples(P["mesh_lon"], -180.0, 180.0, True),
            "lats": axis_samples(P["mesh_lat"], -90.0, 90.0, False), "stars": [],
            "sky": sky_spec(P, mid["B"], P["lens"]),
            "craft": {"rot": m_cols(S, A, v_cross(S, A)), "span": P["craft_span"], "fill_pos": fill_pos, "rim_pos": rim_pos},
            "dof": {"fstop": P["dof_fstop"]}, "animated_sun": False, "animated_planet": True, "animated_lens": False}


def plan_glide(P):
    """No spacecraft: a low glide north over sunlit cratered ground, horizon near the top, low warm Sun from the side."""
    N = P["frames"]
    upk = P["units_per_km"]
    R = R_KM * upk
    rot = orient(P["target_lat"], P["target_lon"], (0, 0, 1), (0, 1, 0))  # mid-track ground at +Z, north is +Y
    psi, el = math.radians(P["sun_az"]), math.radians(P["sun_el"])
    S = (math.cos(el) * math.sin(psi), math.cos(el) * math.cos(psi), math.sin(el))
    span = math.radians(P["track_deg"])
    tx, ty = tan_half(P["lens"])
    fr = []
    for i in range(N):
        t = i / (N - 1)
        e = ease(t, P["ease"])
        beta = lerp(-span / 2, span / 2, t)  # constant ground speed
        h = lerp(P["alt0_km"], P["alt1_km"], e) * upk
        n_c = (0.0, math.sin(beta), math.cos(beta))
        fwd = (0.0, math.cos(beta), -math.sin(beta))
        pitch = math.acos(R / (R + h)) + math.atan(P["horizon_y"] * ty)
        h_dir = m_vec(rot_axis(n_c, -math.radians(P["cam_yaw"])), fwd)
        f = v_norm(v_sub(v_mul(h_dir, math.cos(pitch)), v_mul(n_c, math.sin(pitch))))
        X = v_norm(v_cross(f, n_c))
        Y = v_cross(X, f)
        X, Y = roll_basis(X, Y, f, math.radians(lerp(P["roll0"], P["roll1"], e)))
        fr.append({"cam": v_mul(n_c, R + h), "B": m_cols(X, Y, v_mul(f, -1.0)), "S": S, "lens": P["lens"], "rot": rot})
    # dense mesh over the ground in view: from under the camera to the horizon, centred a half horizon ahead
    d = math.acos(R / (R + P["alt0_km"] * upk))
    clat, clon = latlon(m_vec(m_T(rot), (0.0, math.sin(d / 2), math.cos(d / 2))))
    wl = P["win_deg"]
    lons = axis_samples(P["mesh_lon"], -180.0, 180.0, True, (clon, min(60.0, wl / max(0.2, math.cos(math.radians(clat)))), P["dense_step"]))
    lats = axis_samples(P["mesh_lat"], -90.0, 90.0, False, (clat, wl, P["dense_step"]))
    return {"frames": fr, "center": (0.0, 0.0, 0.0), "R": R, "lons": lons, "lats": lats, "stars": [],
            "sky": sky_spec(P, fr[N // 2]["B"], P["lens"]), "craft": None, "dof": None,
            "animated_sun": False, "animated_planet": False, "animated_lens": False}


PLANNERS = {"crescent": plan_crescent, "limb": plan_limb, "flyover": plan_flyover, "orbit": plan_orbit, "glide": plan_glide}


def make_plan(P):
    plan = PLANNERS[P["kind"]](P)
    plan["P"] = P
    return plan


# ----------------------------------------------------------------------------------------------------------------------
# Checks (printed for every mode, and saved in the result JSON).
# ----------------------------------------------------------------------------------------------------------------------
def project(fr, v, is_dir):
    tx, ty = tan_half(fr["lens"])
    c = m_vec(m_T(fr["B"]), v if is_dir else v_sub(v, fr["cam"]))
    if c[2] >= 0:
        return None
    return (c[0] / -c[2] / tx, c[1] / -c[2] / ty)


def ray_hits_sphere(o, d, c, r):
    oc = v_sub(o, c)
    b = v_dot(oc, d)
    q = v_dot(oc, oc) - r * r
    return b * b - q >= 0 and (-b + math.sqrt(max(0.0, b * b - q))) > 0


def cap_counts(plan, fr, lat_lo, lat_hi):
    vis_lit = vis_dark = 0
    lat = lat_lo
    while lat <= lat_hi:
        for k in range(120):
            n = m_vec(fr["rot"], sph(lat, -180 + k * 3))
            p = v_add(plan["center"], v_mul(n, plan["R"]))
            if v_dot(n, v_sub(fr["cam"], p)) <= 0:
                continue
            s = project(fr, p, False)
            if s is None or abs(s[0]) > 1 or abs(s[1]) > 1:
                continue
            if v_dot(n, fr["S"]) > 0:
                vis_lit += 1
            else:
                vis_dark += 1
        lat += 2.0
    return vis_lit, vis_dark


def lit_grid(plan, fr, nx=192, ny=108):
    """Ray-cast a coarse grid through the frame against the smooth planet: share of the frame that is lit ground
    (normal toward the Sun), the widest lit run along a row in full-size pixels, and the share that is planet."""
    tx, ty = tan_half(fr["lens"])
    B, cam, S, Pc, R = fr["B"], fr["cam"], fr["S"], plan["center"], plan["R"]
    oc = v_sub(cam, Pc)
    qq = v_dot(oc, oc) - R * R
    lit = planet = 0
    best = 0
    for j in range(ny):
        sy = 1 - (j + 0.5) / ny * 2
        run = 0
        for i in range(nx):
            sx = (i + 0.5) / nx * 2 - 1
            d = m_vec(B, v_norm((sx * tx, sy * ty, -1.0)))
            b = v_dot(oc, d)
            disc = b * b - qq
            if disc < 0 or -b - math.sqrt(disc) <= 0:
                run = 0
                continue
            t = -b - math.sqrt(disc)
            n = v_mul(v_add(oc, v_mul(d, t)), 1.0 / R)
            planet += 1
            if v_dot(n, S) > 0.0:
                lit += 1
                run += 1
                best = max(best, run)
            else:
                run = 0
    return lit / (nx * ny), best * W / nx, planet / (nx * ny)


def check_plan(plan):
    P = plan["P"]
    N = P["frames"]
    idxs = [0, N // 2, N - 1]
    if plan.get("contact_frame"):
        idxs = sorted(set(idxs + [plan["contact_frame"] - 1]))
    lines = []
    lit_fracs = []
    R, Pc = plan["R"], plan["center"]
    for i in idxs:
        fr = plan["frames"][i]
        cam, S = fr["cam"], fr["S"]
        _, ty = tan_half(fr["lens"])
        tocen = v_sub(Pc, cam)
        dist = v_len(tocen)
        parts = [f"frame {i + 1}"]
        ang_r = math.degrees(math.asin(min(1.0, R / dist)))
        parts.append(f"planet radius {ang_r:.1f} deg ({ang_r / math.degrees(math.atan(ty)):.2f} of half-height)")
        pc = project(fr, Pc, False)
        if pc:
            parts.append(f"centre on screen ({pc[0]:+.2f}, {pc[1]:+.2f})")
        s = project(fr, S, True)
        hidden = ray_hits_sphere(cam, S, Pc, R)
        if hidden:
            parts.append("Sun behind the planet")
        elif s and abs(s[0]) < 1.05 and abs(s[1]) < 1.05:
            parts.append(f"SUN IN FRAME at ({s[0]:+.2f}, {s[1]:+.2f})")
        else:
            parts.append("Sun out of frame" + (f" ({s[0]:+.2f}, {s[1]:+.2f})" if s else " (behind the camera)"))
        if P["kind"] == "crescent":
            ph = math.degrees(math.acos(max(-1, min(1, v_dot(S, v_norm(v_sub(cam, Pc)))))))
            parts.append(f"phase {ph:.1f} deg")
        lit_frac, run_px, _ = lit_grid(plan, fr)
        lit_fracs.append(lit_frac)
        parts.append(f"LIT GROUND {100 * lit_frac:.1f} % of frame, widest lit run {run_px:.0f} px (full size)")
        if P["kind"] in ("limb", "glide"):
            up = v_norm(v_sub(cam, Pc))
            el = math.degrees(math.asin(v_dot(S, up)))
            dp = math.degrees(math.acos(R / v_len(v_sub(cam, Pc))))
            parts.append(f"altitude {(v_len(v_sub(cam, Pc)) - R) / P['units_per_km']:.0f} km, "
                         f"Sun centre {(el + dp) / SUN_DEG:+.2f} diameters above the horizon")
        if P["kind"] in ("flyover", "orbit"):
            cs = project(fr, (0.0, 0.0, 0.0), False) or (float("nan"), float("nan"))
            down = v_norm(v_sub(Pc, (0.0, 0.0, 0.0)))
            nad = latlon(m_vec(m_T(fr["rot"]), v_mul(down, -1.0)))
            inc = math.degrees(math.acos(max(-1, min(1, -v_dot(S, down)))))
            parts.append(f"craft on screen ({cs[0]:+.2f}, {cs[1]:+.2f}), altitude {(v_len(Pc) - R) / P['units_per_km']:.0f} km, "
                         f"nadir {nad[0]:.1f}, {nad[1]:.1f}, Sun {90 - inc:.0f} deg above the ground there")
        cap = cap_counts(plan, fr, 58.0, 90.0)
        south = cap_counts(plan, fr, -90.0, -78.0)
        parts.append(f"north cap (58N+) points on screen: {cap[0]} lit, {cap[1]} dark; south polar rows lit: {south[0]}")
        lines.append("; ".join(parts))
    sk = plan["sky"]
    lats = []
    for i in (0, N // 2, N - 1):
        fr = plan["frames"][i]
        tx, ty = tan_half(fr["lens"])
        for cx in (-1, 0, 1):
            for cy in (-1, 0, 1):
                lats.append(sky_lookup(sk, m_vec(fr["B"], v_norm((cx * tx, cy * ty, -1.0))))[2])
    lines.append(f"sky: zoom {sk['k']:.2f}, star-map latitudes on screen {min(lats):+.0f}..{max(lats):+.0f} deg")
    if max(abs(x) for x in lats) > 80:
        lines.append("WARNING: the sky reaches the star map's polar rows (smeared); move sky_v toward 0.5")
    if P.get("min_lit_frac", 0) > 0 and min(lit_fracs) < P["min_lit_frac"]:
        lines.append(f"WARNING: lit ground covers only {100 * min(lit_fracs):.1f} % of some checked frame "
                     f"(this shot wants at least {100 * P['min_lit_frac']:.1f} %)")
    lines.append(f"planet mesh {len(plan['lons'])} x {len(plan['lats'])} = {len(plan['lons']) * len(plan['lats']) / 1e6:.2f} M vertices; "
                 f"{len(plan['stars'])} point stars")
    warn = [ln for ln in lines if "SUN IN FRAME" in ln and P["kind"] != "limb"]
    lit_cap = [ln for ln in lines if "north cap (58N+) points on screen: 0 lit" not in ln and "north cap" in ln]
    if lit_cap:
        lines.append("WARNING: lit north-cap ground is on screen in some checked frame (the mosaic has no data there)")
    if warn:
        lines.append("WARNING: the Sun is in frame (this shot should keep it out)")
    return lines


# ----------------------------------------------------------------------------------------------------------------------
# Blender scene
# ----------------------------------------------------------------------------------------------------------------------
def log(msg):
    print(">>> " + msg, flush=True)


def set_any(node, name, value, inputs=()):
    """Set a node property, or the input socket that replaced it in newer Blender versions."""
    if hasattr(node, name):
        try:
            setattr(node, name, value)
            return True
        except Exception:
            pass
    for nm in inputs or (name,):
        for s in node.inputs:
            if s.name.lower() == nm.lower():
                try:
                    s.default_value = value
                    return True
                except Exception:
                    pass
    log(f"WARN could not set {node.bl_idname}.{name}")
    return False


def setup_render(scene, P, res_pct):
    c = scene.cycles
    scene.render.engine = "CYCLES"
    c.samples = int(P["samples"])
    c.use_adaptive_sampling = True
    c.adaptive_threshold = float(P["adaptive_threshold"])
    c.adaptive_min_samples = int(P["adaptive_min_samples"])
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    if hasattr(c, "denoising_use_gpu"):
        c.denoising_use_gpu = True
    c.max_bounces = int(P["max_bounces"])
    c.diffuse_bounces = int(P["diffuse_bounces"])
    c.glossy_bounces = int(P["glossy_bounces"])
    c.transmission_bounces = 0
    c.volume_bounces = 0
    c.transparent_max_bounces = 4
    c.sample_clamp_indirect = float(P["clamp_indirect"])
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.seed = 0
    c.use_animated_seed = True
    r = scene.render
    r.use_persistent_data = True
    r.fps = FPS
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, int(res_pct)
    r.use_motion_blur = bool(P["motion_blur"])
    r.motion_blur_shutter = float(P["shutter"])
    r.film_transparent = False
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "16"
    r.image_settings.compression = 15
    r.use_overwrite = True
    r.use_compositing = True
    vs = scene.view_settings
    try:
        vs.view_transform = P["view_transform"]
    except TypeError:
        log(f"WARN view transform {P['view_transform']} missing, using Filmic")
        vs.view_transform = "Filmic"
    try:
        vs.look = P["look"]
    except TypeError:
        log(f"WARN look {P['look']} missing, using None")
        vs.look = "None"
    vs.exposure = float(P["exposure"])
    vs.gamma = 1.0


def setup_device(scene, want):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    if want == "CPU":
        order = []
    elif want in ("auto", "", None):
        order = ["OPTIX", "CUDA"]
    else:  # the asked-for backend first, then the other one, then the CPU
        order = [want] + [b for b in ("OPTIX", "CUDA") if b != want]
    for be in order:
        try:
            prefs.compute_device_type = be
        except Exception:
            continue
        try:
            prefs.refresh_devices()
        except Exception:
            prefs.get_devices()
        devs = [d for d in prefs.devices if d.type == be]
        if devs:
            for d in prefs.devices:
                d.use = d.type == be
            scene.cycles.device = "GPU"
            log(f"DEVICE {be}: {[d.name for d in devs]}")
            return {"device": be, "names": [d.name for d in devs]}
    scene.cycles.device = "CPU"
    if hasattr(scene.cycles, "denoising_use_gpu"):
        scene.cycles.denoising_use_gpu = False
    log("DEVICE CPU (no GPU found or CPU asked for): expect a very slow render")
    return {"device": "CPU", "names": []}


def new_node(nt, kind, **props):
    n = nt.nodes.new(kind)
    for k, v in props.items():
        setattr(n, k, v)
    return n


def math_node(nt, op, a=None, b=None, c=None):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for idx, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[idx].default_value = float(v)
        else:
            nt.links.new(v, n.inputs[idx])
    return n.outputs["Value"]


def load_image(path, data=False):
    img = bpy.data.images.load(path, check_existing=True)
    if data:
        img.colorspace_settings.name = "Non-Color"
    return img


def uv_from_dir(nt, vec_socket):
    """Equirectangular (u, v) of a direction: lon = atan2(y, x), lat = asin(z); u = 0.5 + lon / 2pi, v = 0.5 + lat / pi.
    Matches the USGS maps (longitude 0 at the centre, east to the right, north up)."""
    nrm = nt.nodes.new("ShaderNodeVectorMath")
    nrm.operation = "NORMALIZE"
    nt.links.new(vec_socket, nrm.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(nrm.outputs["Vector"], sep.inputs[0])
    lon = math_node(nt, "ARCTAN2", sep.outputs["Y"], sep.outputs["X"])
    u = math_node(nt, "MULTIPLY_ADD", lon, 1.0 / (2 * math.pi), 0.5)
    zc = math_node(nt, "MAXIMUM", math_node(nt, "MINIMUM", sep.outputs["Z"], 1.0), -1.0)
    v = math_node(nt, "MULTIPLY_ADD", math_node(nt, "ARCSINE", zc), 1.0 / math.pi, 0.5)
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(u, comb.inputs["X"])
    nt.links.new(v, comb.inputs["Y"])
    return comb.outputs["Vector"]


def sun_vector_node(nt, plan):
    """CombineXYZ holding the direction to the Sun, keyed every frame when the Sun moves (shot 1)."""
    sv = nt.nodes.new("ShaderNodeCombineXYZ")
    frames = plan["frames"]
    for i in (range(len(frames)) if plan["animated_sun"] else [0]):
        for ax, val in zip("XYZ", frames[i]["S"]):
            sv.inputs[ax].default_value = val
            if plan["animated_sun"]:
                sv.inputs[ax].keyframe_insert("default_value", frame=i + 1)
    if plan["animated_sun"]:
        linear_keys(nt)
    return sv


def mercury_material(P, assets, plan):
    mat = bpy.data.materials.new("M_Mercury")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Roughness"].default_value = float(P["diffuse_roughness"])
    nt.links.new(diff.outputs["BSDF"], out.inputs["Surface"])
    if int(P.get("debug_light_only", 0)):
        # Light test: plain white Lambert, no maps, no bump. Lit ground must come out bright grey.
        diff.inputs["Color"].default_value = (0.6, 0.6, 0.6, 1.0)
        log("DEBUG light only: plain white Lambert planet")
        return mat
    tc = nt.nodes.new("ShaderNodeTexCoord")
    uv = uv_from_dir(nt, tc.outputs["Object"])
    # Polar fade: beyond polar_fade[0] degrees latitude the USGS maps are smeared or empty; fade to plain ground.
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs[0])
    pfm = nt.nodes.new("ShaderNodeMapRange")
    pfm.clamp = True
    pfm.inputs["From Min"].default_value = P["polar_fade"][0] / 180.0
    pfm.inputs["From Max"].default_value = P["polar_fade"][1] / 180.0
    nt.links.new(math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", sep.outputs["Y"], 0.5)), pfm.inputs["Value"])
    pf = pfm.outputs["Result"]
    alb = new_node(nt, "ShaderNodeTexImage", interpolation="Linear", extension="REPEAT")
    alb.image = load_image(assets["albedo"])
    nt.links.new(uv, alb.inputs["Vector"])
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = float(P["albedo_saturation"])
    nt.links.new(alb.outputs["Color"], hs.inputs["Color"])
    # No-data pixels (black in the mosaic) take the mean albedo, so a leftover gap reads as plain ground.
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(alb.outputs["Color"], bw.inputs["Color"])
    gm = nt.nodes.new("ShaderNodeMapRange")
    gm.clamp = True
    gm.inputs["From Min"].default_value = 0.0008
    gm.inputs["From Max"].default_value = 0.004
    nt.links.new(bw.outputs["Val"], gm.inputs["Value"])
    fill = tuple(P["gap_fill_rgb"]) + (1.0,)
    gap = new_node(nt, "ShaderNodeMix", data_type="RGBA")
    gap.inputs[6].default_value = fill
    nt.links.new(gm.outputs["Result"], gap.inputs["Factor"])
    nt.links.new(hs.outputs["Color"], gap.inputs[7])
    polar = new_node(nt, "ShaderNodeMix", data_type="RGBA")
    nt.links.new(pf, polar.inputs["Factor"])
    nt.links.new(gap.outputs[2], polar.inputs[6])
    polar.inputs[7].default_value = fill
    gain = new_node(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    gain.inputs["Factor"].default_value = 1.0
    g = float(P["albedo_gain"])
    tint = P["albedo_tint"]
    gain.inputs[7].default_value = (g * tint[0], g * tint[1], g * tint[2], 1.0)
    nt.links.new(polar.outputs[2], gain.inputs[6])
    col = gain.outputs[2]
    ls = float(P["lunar_ls"])
    if ls > 0:
        # Lommel-Seeliger, the regolith law of the Moon and Mercury: radiance ~ mu0 / (mu0 + mu). The Diffuse BSDF
        # supplies mu0 (Lambert), so the albedo is scaled by 2 / (mu0 + mu): 1 head-on, up to 2x near the limb, which
        # keeps a thin crescent and a limb bright instead of fading out as pure Lambert does.
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sv = sun_vector_node(nt, plan)
        d_s = nt.nodes.new("ShaderNodeVectorMath")
        d_s.operation = "DOT_PRODUCT"
        nt.links.new(geo.outputs["Normal"], d_s.inputs[0])
        nt.links.new(sv.outputs["Vector"], d_s.inputs[1])
        d_v = nt.nodes.new("ShaderNodeVectorMath")
        d_v.operation = "DOT_PRODUCT"
        nt.links.new(geo.outputs["Normal"], d_v.inputs[0])
        nt.links.new(geo.outputs["Incoming"], d_v.inputs[1])
        mu0 = math_node(nt, "MAXIMUM", d_s.outputs["Value"], 0.0)
        mu = math_node(nt, "MAXIMUM", d_v.outputs["Value"], 0.0)
        f = math_node(nt, "MINIMUM", math_node(nt, "DIVIDE", 2.0, math_node(nt, "ADD", math_node(nt, "ADD", mu0, mu), 0.02)),
                      float(P["ls_max"]))
        f = math_node(nt, "MULTIPLY_ADD", math_node(nt, "SUBTRACT", f, 1.0), ls, 1.0)
        sc = nt.nodes.new("ShaderNodeVectorMath")
        sc.operation = "SCALE"
        nt.links.new(col, sc.inputs[0])
        nt.links.new(f, sc.inputs["Scale"])
        col = sc.outputs["Vector"]
    nt.links.new(col, diff.inputs["Color"])
    # Relief for shading: the 8K DEM (0..1 over its 19.7 km range), faded at the poles, plus optional fine pits.
    height = None
    if assets.get("dem_bump"):
        dem = new_node(nt, "ShaderNodeTexImage", interpolation="Cubic", extension="REPEAT")
        dem.image = load_image(assets["dem_bump"], data=True)
        nt.links.new(uv, dem.inputs["Vector"])
        hmix = new_node(nt, "ShaderNodeMix", data_type="FLOAT")
        nt.links.new(pf, hmix.inputs[0])
        nt.links.new(dem.outputs["Color"], hmix.inputs[2])
        hmix.inputs[3].default_value = 0.55
        height = hmix.outputs[0]
    amp = float(P["detail_amp"])
    if amp > 0:
        size = float(P["detail_size_km"]) * P["units_per_km"]
        parts = []
        for scale, wgt in ((1.0 / size, 0.6), (1.0 / (size * 0.37), 0.3)):
            vor = new_node(nt, "ShaderNodeTexVoronoi", feature="F1", distance="EUCLIDEAN")
            vor.inputs["Scale"].default_value = scale
            nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
            parts.append(math_node(nt, "MULTIPLY", vor.outputs["Distance"], wgt))
        noi = nt.nodes.new("ShaderNodeTexNoise")
        noi.inputs["Scale"].default_value = 1.0 / (size * 0.15)
        noi.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
        parts.append(math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", noi.outputs["Fac"], 0.5), 0.4))
        det = math_node(nt, "ADD", math_node(nt, "ADD", parts[0], parts[1]), parts[2])
        det = math_node(nt, "MULTIPLY", det, amp)
        height = det if height is None else math_node(nt, "ADD", height, det)
    if height is not None and float(P["bump_exag"]) > 0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 1.0
        bump.inputs["Distance"].default_value = DEM_RANGE_M / 1000.0 * P["units_per_km"] * float(P["bump_exag"])
        nt.links.new(height, bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], diff.inputs["Normal"])
    return mat


def load_dem_m(path):
    import numpy as np
    if path.lower().endswith(".npy"):
        a = np.load(path).astype(np.float32)
    else:  # a 16-bit PNG through Blender (rows bottom-up in Blender, so flip)
        img = load_image(path, data=True)
        w, h = img.size
        buf = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(buf)
        a = buf.reshape(h, w, 4)[::-1, :, 0] * 65535.0
        bpy.data.images.remove(img)
    return DEM_M0 + a / 65535.0 * DEM_RANGE_M


def sample_dem(dem, lats_deg, lons_deg):
    import numpy as np
    hd, wd = dem.shape
    rr = (90.0 - lats_deg) * hd / 180.0 - 0.5
    cc = (lons_deg + 180.0) * wd / 360.0 - 0.5
    r0 = np.floor(rr).astype(np.int64)
    fr = (rr - r0)[:, None]
    ra, rb = np.clip(r0, 0, hd - 1), np.clip(r0 + 1, 0, hd - 1)
    c0 = np.floor(cc).astype(np.int64)
    fc = (cc - c0)[None, :]
    ca, cb = c0 % wd, (c0 + 1) % wd
    top = dem[ra][:, ca] * (1 - fc) + dem[ra][:, cb] * fc
    bot = dem[rb][:, ca] * (1 - fc) + dem[rb][:, cb] * fc
    return top * (1 - fr) + bot * fr


def planet_arrays(lons_deg, lats_deg, dem_m, R, upk, exag):
    """Closed latitude/longitude sphere (vertices on the given longitudes and latitudes, one vertex per pole),
    displaced along the radius by the DEM. Longitude 0 on +X, east toward +Y, north +Z (as the shader expects).
    Returns float32 vertices (n, 3), int32 loop vertex indices, int32 face loop starts, and the faces by kind."""
    import numpy as np
    lons = np.asarray(lons_deg, dtype=np.float64)
    lats = np.asarray(lats_deg, dtype=np.float64)
    nlon, nlat = len(lons), len(lats)
    h = sample_dem(dem_m, lats, lons) / 1000.0 if (dem_m is not None and exag) else np.zeros((nlat, nlon))
    r = R + h * upk * exag
    lo, la = np.radians(lons)[None, :], np.radians(lats)[:, None]
    xyz = np.stack([r * np.cos(la) * np.cos(lo), r * np.cos(la) * np.sin(lo), r * np.sin(la) * np.ones_like(lo)], -1)
    verts = np.concatenate([xyz.reshape(-1, 3), [[0, 0, -(R + h[0].mean() * upk * exag)], [0, 0, R + h[-1].mean() * upk * exag]]])
    verts = verts.astype(np.float32)
    s_pole, n_pole = nlat * nlon, nlat * nlon + 1
    j = np.arange(nlon)
    j1 = (j + 1) % nlon
    i = np.arange(nlat - 1)[:, None]
    quads = np.stack([i * nlon + j, i * nlon + j1, (i + 1) * nlon + j1, (i + 1) * nlon + j], -1).reshape(-1, 4)
    top = (nlat - 1) * nlon
    tri_s = np.stack([np.full(nlon, s_pole), j1, j], -1)
    tri_n = np.stack([top + j, top + j1, np.full(nlon, n_pole)], -1)
    loops = np.concatenate([quads.ravel(), tri_s.ravel(), tri_n.ravel()]).astype(np.int32)
    starts = np.concatenate([np.arange(len(quads)) * 4, len(quads) * 4 + np.arange(2 * nlon) * 3]).astype(np.int32)
    return verts, loops, starts, (quads, tri_s, tri_n)


def planet_mesh(name, lons_deg, lats_deg, dem_m, R, upk, exag):
    import numpy as np
    verts, loops, starts, (quads, tri_s, tri_n) = planet_arrays(lons_deg, lats_deg, dem_m, R, upk, exag)
    nlon, nlat = len(lons_deg), len(lats_deg)
    nf = len(starts)
    me = bpy.data.meshes.new(name)
    try:
        me.vertices.add(len(verts))
        me.vertices.foreach_set("co", verts.ravel())
        me.loops.add(len(loops))
        me.loops.foreach_set("vertex_index", loops)
        me.polygons.add(nf)
        me.polygons.foreach_set("loop_start", starts)
        me.update(calc_edges=True)
        ok = len(me.polygons) == nf and len(me.vertices) == len(verts)
    except Exception as exc:  # older or newer mesh API: the slow, sure path
        log(f"WARN fast mesh build failed ({exc}); using from_pydata")
        ok = False
    if not ok:
        bpy.data.meshes.remove(me)
        me = bpy.data.meshes.new(name)
        faces = [tuple(q) for q in quads.tolist()] + [tuple(t) for t in tri_s.tolist()] + [tuple(t) for t in tri_n.tolist()]
        me.from_pydata(verts.tolist(), [], faces)
    me.polygons.foreach_set("use_smooth", np.ones(nf, dtype=bool))
    me.update()
    if me.validate(verbose=False):
        log("WARN planet mesh needed repairs (Mesh.validate)")
    log(f"planet mesh {nlon} x {nlat}: {len(me.vertices):,} vertices, {len(me.polygons):,} faces")
    return me


def key_quat(obj, m, frame, prev):
    q = quat_from_m(m)
    if prev is not None and sum(a * b for a, b in zip(q, prev)) < 0:
        q = tuple(-x for x in q)
    obj.rotation_quaternion = q
    obj.keyframe_insert("rotation_quaternion", frame=frame)
    return q


def linear_keys(idblock):
    ad = getattr(idblock, "animation_data", None)
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def sun_matrix(S):
    z = v_norm(S)
    x = v_norm(v_cross((0, 0, 1) if abs(z[2]) < 0.95 else (1, 0, 0), z))
    return m_cols(x, v_cross(z, x), z)  # the lamp shines along its -Z, so its +Z points at the Sun


def build_world(scene, plan, P, assets):
    world = bpy.data.worlds.new("Space")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nrm = nt.nodes.new("ShaderNodeVectorMath")
    nrm.operation = "NORMALIZE"
    nt.links.new(tc.outputs["Generated"], nrm.inputs[0])  # in a world shader, Generated is the ray direction
    d = nrm.outputs["Vector"]
    sk = plan["sky"]
    dots = []
    for vec in (sk["right"], sk["up"], sk["back"]):
        dn = nt.nodes.new("ShaderNodeVectorMath")
        dn.operation = "DOT_PRODUCT"
        nt.links.new(d, dn.inputs[0])
        dn.inputs[1].default_value = vec
        dots.append(dn.outputs["Value"])
    x, y, z = dots
    # Angle from the shot's mean view axis, magnified by k (one star-map pixel on about one screen pixel; a 4K map
    # stretched over a 35 to 50 mm view would be blurry), turned into a direction around the map point (sky_u, sky_v)
    # and looked up on the sphere (sky_lookup() is the same maths in Python, used by the plan checks).
    img = load_image(assets["stars"])
    k = (W / (2 * math.degrees(math.atan(18.0 / sk["lens"])))) / (img.size[0] / 360.0) / float(P["sky_px"])
    rho = math_node(nt, "SQRT", math_node(nt, "ADD", math_node(nt, "MULTIPLY", x, x), math_node(nt, "MULTIPLY", y, y)))
    alpha = math_node(nt, "MINIMUM", math_node(nt, "MULTIPLY", math_node(nt, "ARCTAN2", rho, math_node(nt, "MULTIPLY", z, -1.0)), k), math.pi)
    s = math_node(nt, "DIVIDE", math_node(nt, "SINE", alpha), math_node(nt, "MAXIMUM", rho, 1e-6))
    terms = []
    for amount, vec in ((math_node(nt, "MULTIPLY", s, x), sk["right_m"]), (math_node(nt, "MULTIPLY", s, y), sk["up_m"]),
                        (math_node(nt, "COSINE", alpha), sk["c"])):
        sc = nt.nodes.new("ShaderNodeVectorMath")
        sc.operation = "SCALE"
        sc.inputs[0].default_value = vec
        nt.links.new(amount, sc.inputs["Scale"])
        terms.append(sc.outputs["Vector"])
    acc = terms[0]
    for t in terms[1:]:
        add = nt.nodes.new("ShaderNodeVectorMath")
        add.operation = "ADD"
        nt.links.new(acc, add.inputs[0])
        nt.links.new(t, add.inputs[1])
        acc = add.outputs["Vector"]
    tex = new_node(nt, "ShaderNodeTexImage", interpolation="Linear", extension="REPEAT")
    tex.image = img
    nt.links.new(uv_from_dir(nt, acc), tex.inputs["Vector"])
    blk = new_node(nt, "ShaderNodeMix", data_type="RGBA", blend_type="SUBTRACT", clamp_result=True)
    blk.inputs["Factor"].default_value = 1.0
    b = float(P["sky_black"])
    blk.inputs[7].default_value = (b, b, b, 1.0)  # crush the map's grainy floor so space stays black
    nt.links.new(tex.outputs["Color"], blk.inputs[6])
    sky = nt.nodes.new("ShaderNodeVectorMath")
    sky.operation = "SCALE"
    sky.inputs["Scale"].default_value = float(P["sky_strength"])
    nt.links.new(blk.outputs[2], sky.inputs[0])
    # Sun disk and corona, visible only to camera rays (the Sun lamp does the lighting).
    sv = sun_vector_node(nt, plan)
    cs = nt.nodes.new("ShaderNodeVectorMath")
    cs.operation = "DOT_PRODUCT"
    nt.links.new(d, cs.inputs[0])
    nt.links.new(sv.outputs["Vector"], cs.inputs[1])
    ang = math_node(nt, "ARCCOSINE", math_node(nt, "MAXIMUM", math_node(nt, "MINIMUM", cs.outputs["Value"], 1.0), -1.0))
    r_s = math.radians(SUN_DEG / 2)
    edge = nt.nodes.new("ShaderNodeMapRange")
    edge.clamp = True
    edge.inputs["From Min"].default_value = r_s * 0.96
    edge.inputs["From Max"].default_value = r_s * 1.04
    nt.links.new(ang, edge.inputs["Value"])
    disk = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", 1.0, edge.outputs["Result"]), float(P["sun_disk_radiance"]))
    ratio = math_node(nt, "MAXIMUM", math_node(nt, "DIVIDE", ang, r_s), 1.0)
    corona = math_node(nt, "MULTIPLY", math_node(nt, "POWER", ratio, -float(P["corona_falloff"])), float(P["corona"]))
    col = sky.outputs["Vector"]
    for amount, rgb in ((disk, (1.0, 0.97, 0.92)), (corona, (1.0, 0.90, 0.78))):
        sc = nt.nodes.new("ShaderNodeVectorMath")
        sc.operation = "SCALE"
        sc.inputs[0].default_value = rgb
        nt.links.new(amount, sc.inputs["Scale"])
        add = nt.nodes.new("ShaderNodeVectorMath")
        add.operation = "ADD"
        nt.links.new(col, add.inputs[0])
        nt.links.new(sc.outputs["Vector"], add.inputs[1])
        col = add.outputs["Vector"]
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(col, bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    black = nt.nodes.new("ShaderNodeBackground")  # what non-camera rays see: black, or a faint uniform fill
    amb = float(P["ambient_fill"])
    black.inputs["Color"].default_value = tuple(amb * c for c in P["ambient_rgb"]) + (1.0,)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(black.outputs["Background"], mix.inputs[1])
    nt.links.new(bg.outputs["Background"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    if hasattr(world, "cycles") and hasattr(world.cycles, "sampling_method"):
        world.cycles.sampling_method = "NONE"  # the sky lights nothing; skip its importance map
    if plan["animated_sun"]:
        linear_keys(nt)
    log(f"world: star map {img.size[0]}x{img.size[1]}, sky zoom {k:.2f}")


def build_planet(scene, plan, P, assets):
    dem = load_dem_m(assets["dem_geom"]) if assets.get("dem_geom") and P["displace_exag"] else None
    me = planet_mesh("Mercury", plan["lons"], plan["lats"], dem, plan["R"], P["units_per_km"], float(P["displace_exag"]))
    me.materials.append(mercury_material(P, assets, plan))
    ob = bpy.data.objects.new("Mercury", me)
    scene.collection.objects.link(ob)
    ob.location = plan["center"]
    ob.rotation_mode = "QUATERNION"
    if hasattr(ob, "cycles"):
        for prop in ("shadow_terminator_geometry_offset", "shadow_terminator_offset"):
            if hasattr(ob.cycles, prop):
                setattr(ob.cycles, prop, 0.1)
    frames = plan["frames"]
    if plan["animated_planet"]:
        prev = None
        for i, fr in enumerate(frames):
            prev = key_quat(ob, fr["rot"], i + 1, prev)
        linear_keys(ob)
    else:
        ob.rotation_quaternion = quat_from_m(frames[0]["rot"])
    return ob


def build_sun(scene, plan, P):
    ld = bpy.data.lights.new("Sun", type="SUN")
    ld.energy = float(P["sun_strength"])
    ld.color = tuple(P["sun_color"])
    ld.angle = math.radians(SUN_DEG)
    ob = bpy.data.objects.new("Sun", ld)
    scene.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    frames = plan["frames"]
    if plan["animated_sun"]:
        prev = None
        for i, fr in enumerate(frames):
            prev = key_quat(ob, sun_matrix(fr["S"]), i + 1, prev)
        linear_keys(ob)
    else:
        ob.rotation_quaternion = quat_from_m(sun_matrix(frames[0]["S"]))
    return ob


def build_camera(scene, plan, P, focus=None):
    cd = bpy.data.cameras.new("Cam")
    cd.sensor_width = 36.0
    cd.sensor_fit = "AUTO"
    cd.clip_start = float(P["clip_start"])
    cd.clip_end = float(P["clip_end"])
    cd.lens = plan["frames"][0]["lens"]
    ob = bpy.data.objects.new("Cam", cd)
    scene.collection.objects.link(ob)
    scene.camera = ob
    ob.rotation_mode = "QUATERNION"
    prev = None
    for i, fr in enumerate(plan["frames"]):
        ob.location = fr["cam"]
        ob.keyframe_insert("location", frame=i + 1)
        prev = key_quat(ob, fr["B"], i + 1, prev)
        if plan["animated_lens"]:
            cd.lens = fr["lens"]
            cd.keyframe_insert("lens", frame=i + 1)
    linear_keys(ob)
    linear_keys(cd)
    if plan.get("dof") and focus is not None:
        cd.dof.use_dof = True
        cd.dof.focus_object = focus
        cd.dof.aperture_fstop = float(plan["dof"]["fstop"])
    return ob


def build_stars(scene, plan, P):
    bm = bmesh.new()
    layer = bm.verts.layers.float_color.new("star")
    for pos, radius, rgb, bright in plan["stars"]:
        res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=radius, matrix=Matrix.Translation(pos), calc_uvs=False)
        for vert in res["verts"]:
            vert[layer] = (rgb[0] * bright, rgb[1] * bright, rgb[2] * bright, 1.0)
    me = bpy.data.meshes.new("Stars")
    bm.to_mesh(me)
    bm.free()
    mat = bpy.data.materials.new("M_Stars")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    at = new_node(nt, "ShaderNodeAttribute", attribute_name="star", attribute_type="GEOMETRY")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = float(P["star_emission"])
    nt.links.new(at.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    if hasattr(mat, "cycles") and hasattr(mat.cycles, "emission_sampling"):
        mat.cycles.emission_sampling = "NONE"  # the stars light nothing
    me.materials.append(mat)
    ob = bpy.data.objects.new("Stars", me)
    scene.collection.objects.link(ob)
    for prop in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        if hasattr(ob, prop):
            setattr(ob, prop, False)
    log(f"{len(plan['stars'])} point stars")


def snap_axis(v):
    i = max(range(3), key=lambda k: abs(v[k]))
    out = [0.0, 0.0, 0.0]
    out[i] = 1.0 if v[i] >= 0 else -1.0
    return tuple(out)


def build_craft(scene, plan, P, assets):
    """Import the NASA MESSENGER GLB, scale it to craft_span, turn its sunshade to the Sun and its solar panels across
    the view. The GLB is Draco-compressed with WebP textures (Blender's glTF importer reads both)."""
    from mathutils import Vector  # type: ignore
    path = assets.get("glb")
    if not path or not os.path.exists(path):
        raise SystemExit(f"MESSENGER GLB not found ({path}); pass --glb or add it to the job")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    if not meshes:
        raise SystemExit(f"no meshes imported from {path}")
    bpy.context.view_layer.update()
    lo, hi = [1e18] * 3, [-1e18] * 3
    centres = {}
    for o in meshes:
        olo, ohi = [1e18] * 3, [-1e18] * 3
        for corner in o.bound_box:
            wc = o.matrix_world @ Vector(corner)
            for k in range(3):
                lo[k], hi[k] = min(lo[k], wc[k]), max(hi[k], wc[k])
                olo[k], ohi[k] = min(olo[k], wc[k]), max(ohi[k], wc[k])
        centres[o.name] = tuple((olo[k] + ohi[k]) / 2 for k in range(3))
    centre = tuple((lo[k] + hi[k]) / 2 for k in range(3))
    dims = tuple(hi[k] - lo[k] for k in range(3))
    shade = [o for o in meshes if "heatshield" in o.name.lower() or "sunshade" in o.name.lower()]
    sun_axis = snap_axis(v_sub(centres[shade[0].name], centre)) if shade else (1.0, 0.0, 0.0)
    order = sorted(range(3), key=lambda k: -dims[k])
    panel_axis = [0.0, 0.0, 0.0]
    panel_axis[order[0] if abs(sun_axis[order[0]]) < 0.5 else order[1]] = 1.0
    panel_axis = tuple(panel_axis)
    scale = float(plan["craft"]["span"]) / max(dims)
    norm = bpy.data.objects.new("CraftNorm", None)
    scene.collection.objects.link(norm)
    norm.scale = (scale, scale, scale)
    norm.location = tuple(-c * scale for c in centre)
    rig = bpy.data.objects.new("CraftRig", None)
    scene.collection.objects.link(rig)
    rig.rotation_mode = "QUATERNION"
    local = m_cols(sun_axis, panel_axis, v_cross(sun_axis, panel_axis))
    rig.rotation_quaternion = quat_from_m(m_mul(plan["craft"]["rot"], m_T(local)))
    norm.parent = rig
    newset = set(new)
    for o in new:
        if o.parent is None or o.parent not in newset:
            o.parent = norm
    # Materials: the GLB ships everything non-metallic. Foil and silver parts become metal, the sunshade cloth matte.
    dark = bpy.data.materials.new("M_Craft_Dark")
    dark.use_nodes = True
    dark.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.055, 1.0)
    tris = missing = 0
    for o in meshes:
        tris += sum(max(0, len(p.vertices) - 2) for p in o.data.polygons)
        if len(o.data.materials) == 0:
            o.data.materials.append(dark)  # the GLB's root helper box has no material
            missing += 1
        for idx, m in enumerate(o.data.materials):
            if m is None:
                o.data.materials[idx] = dark
                missing += 1
                continue
            bs = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.use_nodes else None
            if bs is None:
                continue
            nm = m.name.lower()
            if "foil" in nm or "slv" in nm:
                bs.inputs["Metallic"].default_value = 0.9
                bs.inputs["Roughness"].default_value = 0.3
            elif "heatshield" in nm:
                bs.inputs["Roughness"].default_value = 0.85
            else:
                bs.inputs["Roughness"].default_value = min(0.6, bs.inputs["Roughness"].default_value)
    images = [i for i in bpy.data.images if i.size[0] > 0 and i.name not in ("Render Result", "Viewer Node")]
    qa = {"meshes": len(meshes), "triangles": tris, "dims_before_scale": [round(x, 3) for x in dims],
          "sun_axis_local": sun_axis, "panel_axis_local": panel_axis, "sunshade_found": bool(shade),
          "slots_given_dark_material": missing, "images_loaded": len(images)}
    qa["craft_lights"] = craft_lights(scene, plan, P, rig, meshes)
    log(f"craft QA {qa}")
    return rig, qa


def craft_lights(scene, plan, P, rig, meshes):
    """Soft fill (camera side) and warm rim (behind) on the spacecraft only, so the body, blanket and antennas read
    while the sunshade still shades the body from the Sun. Light linking keeps them off the planet; at about 12 units
    from the craft and 15,000 from the ground, their falloff would do so anyway."""
    coll = bpy.data.collections.new("CraftOnly")
    for o in meshes:
        coll.objects.link(o)
    done = []
    for name, key, dkey, colr, size in (("CraftFill", "fill_pos", "craft_fill", (0.85, 0.90, 1.0), 8.0),
                                         ("CraftRim", "rim_pos", "craft_rim", (1.0, 0.90, 0.78), 4.0)):
        frac = float(P[dkey])
        if frac <= 0:
            continue
        pos = plan["craft"][key]
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "DISK"
        ld.size = size
        ld.color = colr
        # irradiance at the craft = frac x the Sun's (an area light of power W gives about W / (pi d^2) head-on)
        ld.energy = frac * float(P["sun_strength"]) * math.pi * v_dot(pos, pos)
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.location = pos
        tr = lo.constraints.new("TRACK_TO")
        tr.target = rig
        tr.track_axis = "TRACK_NEGATIVE_Z"
        tr.up_axis = "UP_Y"
        if hasattr(lo, "visible_camera"):
            lo.visible_camera = False
        linked = False
        try:
            lo.light_linking.receiver_collection = coll
            linked = True
        except AttributeError:
            log("WARN no light linking in this Blender; the craft lights rely on falloff alone")
        done.append({"light": name, "watts": round(ld.energy, 1), "linked": linked})
    return done


def build_compositor(scene, P, res_pct):
    import numpy as np
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    rl = tree.nodes.new("CompositorNodeRLayers")
    gl = tree.nodes.new("CompositorNodeGlare")
    set_any(gl, "glare_type", "FOG_GLOW")
    set_any(gl, "quality", "MEDIUM")
    set_any(gl, "threshold", float(P["glare_threshold"]), ("Threshold",))
    set_any(gl, "mix", float(P["glare_mix"]))
    set_any(gl, "size", int(P["glare_size"]))
    tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
    img_out = gl.outputs["Image"]
    s = float(P["split_tone"])
    if s > 0:  # cool shadows, warm highlights; a multiply, so black stays black
        lum = tree.nodes.new("CompositorNodeRGBToBW")
        tree.links.new(img_out, lum.inputs[0])
        mr = tree.nodes.new("CompositorNodeMapRange")
        mr.use_clamp = True
        mr.inputs["From Min"].default_value = float(P["tone_lo"])
        mr.inputs["From Max"].default_value = float(P["tone_hi"])
        tree.links.new(lum.outputs[0], mr.inputs["Value"])
        tint = tree.nodes.new("CompositorNodeMixRGB")
        tint.blend_type = "MIX"
        tint.inputs[1].default_value = tuple(1 + s * (c - 1) for c in P["tone_cool"]) + (1.0,)
        tint.inputs[2].default_value = tuple(1 + s * (c - 1) for c in P["tone_warm"]) + (1.0,)
        tree.links.new(mr.outputs[0], tint.inputs[0])
        mul = tree.nodes.new("CompositorNodeMixRGB")
        mul.blend_type = "MULTIPLY"
        mul.inputs[0].default_value = 1.0
        tree.links.new(img_out, mul.inputs[1])
        tree.links.new(tint.outputs[0], mul.inputs[2])
        img_out = mul.outputs[0]
    vig = float(P["vignette"])
    if vig > 0:  # like the Remotion grade (Cinematic.tsx): edges darken from 55 % of the way to the corners
        w, h = int(W * res_pct / 100), int(H * res_pct / 100)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx + 0.5) / w * 2 - 1) ** 2 + ((yy + 0.5) / h * 2 - 1) ** 2) / math.sqrt(2)
        f = 1 - 0.55 * vig * np.clip((r - 0.55) / 0.45, 0, 1)
        rgba = np.stack([f, f, f, np.ones_like(f)], -1).astype(np.float32)
        vimg = bpy.data.images.new("Vignette", w, h, alpha=False, float_buffer=True)
        vimg.pixels.foreach_set(rgba.ravel())
        vn = tree.nodes.new("CompositorNodeImage")
        vn.image = vimg
        mul2 = tree.nodes.new("CompositorNodeMixRGB")
        mul2.blend_type = "MULTIPLY"
        mul2.inputs[0].default_value = 1.0
        tree.links.new(img_out, mul2.inputs[1])
        tree.links.new(vn.outputs["Image"], mul2.inputs[2])
        img_out = mul2.outputs[0]
    comp = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(img_out, comp.inputs["Image"])


def build_scene(plan, P, assets, res_pct, device):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    setup_render(scene, P, res_pct)
    dev = setup_device(scene, device)
    scene.frame_start, scene.frame_end = 1, P["frames"]
    build_world(scene, plan, P, assets)
    build_planet(scene, plan, P, assets)
    build_sun(scene, plan, P)
    focus, qa = None, None
    if plan.get("craft"):
        focus, qa = build_craft(scene, plan, P, assets)
    build_camera(scene, plan, P, focus)
    if plan["stars"]:
        build_stars(scene, plan, P)
    build_compositor(scene, P, res_pct)
    return scene, dev, qa


# ----------------------------------------------------------------------------------------------------------------------
# Rendering and encoding
# ----------------------------------------------------------------------------------------------------------------------
def png_settings(scene):
    st = scene.render.image_settings
    st.file_format = "PNG"
    st.color_mode = "RGB"
    st.color_depth = "16"
    st.compression = 15


def render_stills(scene, frames, out_dir, name, res_pct):
    png_settings(scene)
    paths, times = [], []
    for f in frames:
        scene.frame_set(f)
        p = os.path.join(out_dir, f"{name}_f{f:04d}_{res_pct}pct.png")
        scene.render.filepath = p
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        times.append(time.time() - t0)
        log(f"frame {f} rendered in {times[-1]:.1f} s -> {p}")
        paths.append(p)
    return paths, times


def light_check(plan, png, frame):
    """Mean brightness (display 0..1) of the pixels that the plan's geometry says are lit, visible ground, read back
    from the rendered PNG. FAIL if that ground is black (the v1/v2 crescent bug), SKIP if too little is in view."""
    import numpy as np
    img = load_image(png, data=True)
    w, h = img.size
    buf = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(buf)
    bpy.data.images.remove(img)
    lum = buf.reshape(h, w, 4)[::-1, :, :3] @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    ys, xs, lit, dark = lit_mask(plan, frame, w, h)
    L = lum[ys, xs]
    out = {"frame": frame, "lit_px": int(lit.sum()), "lit_mean": round(float(L[lit].mean()), 4) if lit.any() else None,
           "night_mean": round(float(L[dark].mean()), 4) if dark.any() else None}
    if out["lit_px"] < 30:
        out["status"] = "SKIP (too little lit ground in this frame)"
    else:
        out["status"] = "PASS" if out["lit_mean"] > 0.03 else "FAIL"
    log(f"LIGHT CHECK {out['status']}: lit ground mean {out['lit_mean']} over {out['lit_px']} samples, night side {out['night_mean']}")
    return out


def lit_mask(plan, frame, w, h, step=2):
    """Pixels (every step-th) where the plan's smooth planet is lit, visible ground (away from the terminator and the
    limb), and where it is night side. Pure numpy, so it is tested without Blender."""
    import numpy as np
    fr = plan["frames"][frame - 1]
    ys, xs = np.mgrid[0:h:step, 0:w:step]
    tx, ty = tan_half(fr["lens"])
    d = np.stack([((xs + 0.5) / w * 2 - 1) * tx, (1 - (ys + 0.5) / h * 2) * ty, -np.ones(xs.shape)], -1)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    dw = d @ np.array(fr["B"]).T
    oc = np.array(fr["cam"]) - np.array(plan["center"])
    R = plan["R"]
    b = dw @ oc
    disc = b * b - (oc @ oc - R * R)
    t = -b - np.sqrt(np.maximum(disc, 0.0))
    hit = (disc > 0) & (t > 0)
    n = (oc + dw * t[..., None]) / R
    ns = n @ np.array(fr["S"])
    nv = -(n * dw).sum(-1)
    return ys, xs, hit & (ns > 0.1) & (nv > 0.05), hit & (ns < -0.1) & (nv > 0.05)


def render_full(scene, out_dir, name, P):
    fdir = os.path.join(out_dir, "frames")
    os.makedirs(fdir, exist_ok=True)
    st = scene.render.image_settings  # uncompressed 16-bit TIFF: a 16-bit PNG costs about 2 s a frame to save
    st.file_format = "TIFF"
    st.color_mode = "RGB"
    st.color_depth = "16"
    if hasattr(st, "tiff_codec"):
        st.tiff_codec = "NONE"
    scene.render.filepath = os.path.join(fdir, "f_####")
    total = P["frames"]
    st = {"t0": time.time(), "last": time.time(), "n": 0}

    def on_write(*_args):
        now = time.time()
        st["n"] += 1
        avg = (now - st["t0"]) / st["n"]
        log(f"frame {st['n']}/{total} {now - st['last']:.1f} s (average {avg:.1f} s, about {avg * (total - st['n']) / 60:.1f} min left)")
        st["last"] = now

    bpy.app.handlers.render_write.append(on_write)
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    secs = time.time() - t0
    bpy.app.handlers.render_write.remove(on_write)
    return fdir, secs


def encode(fdir, mp4, P):
    ff = shutil.which("ffmpeg")
    if not ff:
        log("WARN ffmpeg not found; frames kept, no MP4")
        return False
    cmd = [ff, "-v", "error", "-y", "-framerate", str(FPS), "-start_number", "1", "-i", os.path.join(fdir, "f_%04d.tif"),
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264",
           "-preset", str(P["x264_preset"]), "-crf", str(P["crf"]), "-colorspace", "bt709", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", mp4]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        log(f"WARN ffmpeg failed: {r.stderr[-800:]}")
        return False
    log(f"encoded {mp4} ({os.path.getsize(mp4) / 1e6:.1f} MB)")
    return True


# ----------------------------------------------------------------------------------------------------------------------
# Entry
# ----------------------------------------------------------------------------------------------------------------------
def resolve_assets(args, job, job_dir):
    out = {}
    for key, cands in ASSET_DEFAULTS.items():
        val = getattr(args, key, None)
        if not val and job and (job.get("assets") or {}).get(key):
            val = os.path.join(job_dir, job["assets"][key])
        if not val:
            val = next((os.path.join(REPO, c) for c in cands if os.path.exists(os.path.join(REPO, c))), None)
        out[key] = val
    return out


def parse(argv):
    ap = argparse.ArgumentParser(description="DC-02 hero shots (see the module docstring)")
    ap.add_argument("--job", default="")
    ap.add_argument("--shot", action="append", default=[], help="shot name (repeat, or a comma list); default all")
    ap.add_argument("--mode", default="preview", choices=["plan", "preview", "frames", "full"])
    ap.add_argument("--frames", default="", help="frames for --mode frames, e.g. 1,96,192")
    ap.add_argument("--res-pct", type=int, default=0, help="resolution percent (preview default 50, others 100)")
    ap.add_argument("--out", default="out_dc02_hero")
    ap.add_argument("--device", default="", help="auto, OPTIX, CUDA or CPU (default: job.json or auto)")
    ap.add_argument("--set", action="append", default=[], help="param=value (JSON value), for every shot in this run")
    ap.add_argument("--no-encode", action="store_true")
    for key in ASSET_DEFAULTS:
        ap.add_argument("--" + key.replace("_", "-"), dest=key, default="")
    return ap.parse_args(argv)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    args = parse(argv)
    job, job_dir = None, os.getcwd()
    if args.job:
        job = json.load(open(args.job, encoding="utf-8"))
        job_dir = os.path.dirname(os.path.abspath(args.job))
    shots = [s for item in args.shot for s in item.split(",") if s] or (job or {}).get("shots") or list(SHOTS)
    if args.mode != "plan" and not IN_BLENDER:
        raise SystemExit("rendering needs Blender: blender -b --factory-startup -P dc02_hero_shots.py -- ...; "
                         "plain Python runs only --mode plan")
    device = args.device or (job or {}).get("device") or "auto"
    os.makedirs(args.out, exist_ok=True)
    for name in shots:
        P = params_for(name, job, args.set)
        plan = make_plan(P)
        checks = check_plan(plan)
        print(f"=== {name} ({P['frames']} frames, {P['frames'] / FPS:.1f} s) ===", flush=True)
        for ln in checks:
            log("CHECK " + ln)
        result = {"shot": name, "mode": args.mode, "params": P, "checks": checks}
        if args.mode == "plan":
            continue
        assets = resolve_assets(args, job, job_dir)
        missing = [k for k in ("albedo", "stars") if not assets.get(k)]
        if missing:
            raise SystemExit(f"missing assets {missing}")
        res_pct = args.res_pct or (50 if args.mode == "preview" else 100)
        sdir = os.path.join(args.out, name)
        os.makedirs(sdir, exist_ok=True)
        t_build = time.time()
        scene, dev, qa = build_scene(plan, P, assets, res_pct, device)
        result.update({"blender": bpy.app.version_string, "device": dev, "res_pct": res_pct, "assets": assets,
                       "build_s": round(time.time() - t_build, 1), "craft_qa": qa, "samples": P["samples"]})
        log(f"scene built in {result['build_s']} s")
        rpath = os.path.join(sdir, f"{name}_result.json")
        if args.mode in ("preview", "frames"):
            frames = [int(x) for x in args.frames.split(",") if x.strip()] if args.mode == "frames" else [(P["frames"] + 1) // 2]
            paths, times = render_stills(scene, frames, sdir, name, res_pct)
            checks_l = [light_check(plan, pth, f) for pth, f in zip(paths, frames)] if int(P["light_check"]) else []
            result.update({"stills": paths, "still_s": [round(t, 1) for t in times], "light_check": checks_l})
            if times:  # rough: a full-size frame costs about 3x a 50 % one (fixed costs do not scale)
                est = times[-1] * (100.0 / res_pct) ** 2 * 0.75 * P["frames"] / 60
                result["full_estimate_min"] = round(est, 1)
                log(f"rough upper bound for the full render of {name}: about {est:.0f} min ({P['frames']} frames)")
        else:
            # Probe: the middle frame at full size first. It proves the lighting before minutes are spent (fails loudly
            # if lit ground is black) and times one frame, lowering the samples if the shot would run over budget.
            mid = (P["frames"] + 1) // 2
            paths, times = render_stills(scene, [mid], sdir, name + "_probe", res_pct)
            lc = light_check(plan, paths[0], mid) if int(P["light_check"]) else {"status": "off"}
            result.update({"light_check": [lc], "probe_s": round(times[0], 1), "stills": paths})
            if lc.get("status") == "FAIL":
                json.dump(result, open(rpath, "w", encoding="utf-8"), indent=1, default=str)
                log(f"LIGHT CHECK FAILED for {name}: the lit ground renders black; not rendering {P['frames']} frames")
                raise SystemExit(3)
            proj = times[0] * 0.9 * P["frames"] / 60
            budget = float(P["budget_min"])
            if proj > budget and scene.cycles.samples > 24:
                new_s = max(24, int(scene.cycles.samples * budget / proj))
                log(f"probe frame {times[0]:.1f} s: about {proj:.0f} min for {P['frames']} frames, over the {budget:.0f} min "
                    f"budget; samples {scene.cycles.samples} -> {new_s}")
                scene.cycles.samples = new_s
                result["samples"] = new_s
            else:
                log(f"probe frame {times[0]:.1f} s: about {proj:.0f} min for {P['frames']} frames")
            fdir, secs = render_full(scene, sdir, name, P)
            mp4 = os.path.join(sdir, f"{name}_1080p24.mp4")
            enc = False if args.no_encode else encode(fdir, mp4, P)
            result.update({"render_s": round(secs, 1), "s_per_frame": round(secs / P["frames"], 2),
                           "frames_dir": fdir, "mp4": mp4 if enc else None})
            log(f"{name}: {P['frames']} frames in {secs / 60:.1f} min ({secs / P['frames']:.2f} s a frame)")
        json.dump(result, open(rpath, "w", encoding="utf-8"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    code = main()
    if not IN_BLENDER:
        raise SystemExit(code)
