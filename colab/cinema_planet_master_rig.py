"""
Dizzy Cosmos Master Blender 4.3.2 Cycles Cinema Planet & Lander Rig v3 (Colab Pro+ L4 OPTIX).
Usage:
  python3 cinema_planet_master_rig.py stills   # Picture-First 1080p still gate (7 hero stills + QA JSON -> /content/cinema_v3_stills.zip)
  python3 cinema_planet_master_rig.py videos   # Full 7-shot 1080p24 cinema clips (-> /content/cinema_v3_videos.zip)

7 Hero Cinema Shots:
  1. Jup_01_EclipseReveal      (216f = 9.00s @ 24fps): Pulled-back orbital eclipse reveal (88%-96% vacuum black) with animated 0.53-deg sun
  2. Jup_02_TerminatorDrift    (192f = 8.00s @ 24fps): Medium-wide orbital terminator glide (72%-76% black) raking banded storm eddies
  3. Jup_03_GRS_MoonTransit    (192f = 8.00s @ 24fps): Close GRS push-in (36%-42% black) with backlit foreground Europa + warm Jupiter-shine rim
  4. Jup_04_BacklitRingDust    (192f = 8.00s @ 24fps): Equatorial orbital sweep (25%-32% black) through 1,800 3D backlit gossamer ring grains
  5. Eur_05_AlabasterIceFlyby  (168f = 7.00s @ 24fps): Reusable vault flyby over crisp alabaster-white/pale-cyan Europa ice crust
  6. Lun_04A_DescentWide       (120f = 5.00s @ 24fps): Official NASA Apollo Lunar Module .glb banked powered descent over 520x520 Shackleton DEM
  7. Lun_04B_FootpadMacro      ( 96f = 4.00s @ 24fps): Low-angle macro close-up beside crinkled gold Kapton descent stage & footpad touchdown
"""
import os
import re
import shutil
import subprocess
import sys
import zipfile
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
MODE = sys.argv[1] if len(sys.argv) > 1 else "stills"
IS_WIN = (os.name == "nt")
WORK = os.environ.get("DC_WORK_DIR", "/content/blender_work")
ASSETS = os.environ.get("DC_ASSETS_DIR", os.path.join(WORK, "assets"))
BLENDER_BIN = os.environ.get("DC_BLENDER_BIN", "/content/blender-4.3.2-linux-x64/blender")
OUT_ROOT = os.environ.get("DC_CINEMA_OUT", "/content/cinema_v3_out")
OUT_STILLS = os.path.join(OUT_ROOT, "stills")
OUT_VIDEOS = os.path.join(OUT_ROOT, "videos")
DEFAULT_ZIP_STILLS = os.path.join(OUT_ROOT, "cinema_v3_stills.zip") if IS_WIN else "/content/cinema_v3_stills.zip"
DEFAULT_ZIP_VIDEOS = os.path.join(OUT_ROOT, "cinema_v3_videos.zip") if IS_WIN else "/content/cinema_v3_videos.zip"
ZIP_STILLS = os.environ.get("DC_ZIP_STILLS", DEFAULT_ZIP_STILLS)
ZIP_VIDEOS = os.environ.get("DC_ZIP_VIDEOS", DEFAULT_ZIP_VIDEOS)

os.makedirs(WORK, exist_ok=True)
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(OUT_STILLS, exist_ok=True)
os.makedirs(OUT_VIDEOS, exist_ok=True)

# 1. Ensure Blender 4.3.2 is installed on Colab VM (or present at DC_BLENDER_BIN on Windows)
if not os.path.exists(BLENDER_BIN):
    if IS_WIN:
        raise FileNotFoundError(f"Blender binary not found at {BLENDER_BIN}. Set DC_BLENDER_BIN to your Windows blender.exe.")
    print(">>> Installing Blender 4.3.2 Linux x64 ...", flush=True)
    tb = "/content/blender-4.3.2-linux-x64.tar.xz"
    subprocess.run(
        ["curl", "-s", "-L", "-f", "-o", tb, "https://download.blender.org/release/Blender4.3/blender-4.3.2-linux-x64.tar.xz"],
        check=True,
    )
    subprocess.run(["tar", "-xf", tb, "-C", "/content"], check=True)
    os.remove(tb)

# 2. Pull verified NASA / 14K Juno / 4K Europa / 20m LOLA DEM / Official NASA Apollo LM .glb assets
DOWNLOADS = [
    ("jupiter_14k_cassini_juno.jpg", "https://upload.wikimedia.org/wikipedia/commons/6/6b/Jupiter_map_by_Askaniy.jpg"),
    ("europa_color_4k.jpg", "https://raw.githubusercontent.com/goldisgold1/yt-animation-factory/niche/dizzy-cosmos/studio/public/spacerace_assets/textures/europa_color_4k.jpg"),
    ("Apollo_Lunar_Module.glb", "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Apollo%20Lunar%20Module/Apollo%20Lunar%20Module.glb"),
]
if not IS_WIN:
    DOWNLOADS.extend([
        ("lroc_color_8k.tif", "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_8k.tif"),
        ("ldem_85s_20m.jp2", "https://pds-geosciences.wustl.edu/lro/lro-l-lola-3-rdr-v1/lrolol_1xxx/data/lola_gdr/polar/jp2/ldem_85s_20m.jp2"),
    ])
for fn, url in DOWNLOADS:
    dst = os.path.join(ASSETS, fn)
    if not os.path.exists(dst) or os.path.getsize(dst) < 80000:
        print(f">>> Downloading {fn} ...", flush=True)
        subprocess.run(["curl", "-s", "-L", "-f", "-A", "DizzyCosmosResearch/1.0", "-o", dst, url], check=True)
        print(f"    Saved {fn}: {os.path.getsize(dst):,} bytes", flush=True)

# 3. Ensure 520x520 Float32 Shackleton Crater real DEM exists
dem_npy = os.path.join(ASSETS, "shackleton_real_dem_520.npy")
if not os.path.exists(dem_npy):
    if IS_WIN:
        win_lola = os.environ.get(
            "DC_WIN_LOLA_PNG",
            r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory\studio\public\spacerace_assets\textures\nasa_lola_height_2k.png",
        )
        print(f">>> Generating 520x520 Shackleton DEM from {win_lola} ...", flush=True)
        im = Image.open(win_lola).convert("F")
        iw, ih = im.size
        if iw >= 520 and ih >= 520:
            x0 = (iw - 520) // 2
            y0 = (ih - 520) // 2
            im = im.crop((x0, y0, x0 + 520, y0 + 520))
        else:
            im = im.resize((520, 520), Image.Resampling.BILINEAR)
        arr = np.array(im, dtype=np.float32)
        lo, hi = np.percentile(arr, [0.5, 99.5])
        norm = np.clip((arr - lo) / max(hi - lo, 1e-5), 0.0, 1.0).astype(np.float32)
        np.save(dem_npy, norm)
    else:
        if not shutil.which("gdalinfo"):
            subprocess.run(["apt-get", "-qq", "update"], check=True)
            subprocess.run(["apt-get", "-qq", "install", "-y", "gdal-bin"], check=True)
        jp2_path = os.path.join(ASSETS, "ldem_85s_20m.jp2")
        info = subprocess.check_output(["gdalinfo", jp2_path], text=True)
        m = re.search(r"Size is (\d+),\s*(\d+)", info)
        W, H = int(m.group(1)), int(m.group(2))
        crop = 2600
        xoff = max(0, W // 2 - crop // 2 + 80)
        yoff = max(0, H // 2 - crop // 2 - 80)
        tif_f32 = os.path.join(ASSETS, "shackleton_crop_520_f32.tif")
        subprocess.run(
            [
                "gdal_translate", "-q", "-of", "GTiff", "-ot", "Float32",
                "-r", "cubicspline",
                "-srcwin", str(xoff), str(yoff), str(crop), str(crop),
                "-outsize", "520", "520",
                jp2_path, tif_f32,
            ],
            check=True,
        )
        arr = np.array(Image.open(tif_f32), dtype=np.float32)
        valid = arr[(arr > -25000) & (arr < 25000) & np.isfinite(arr)]
        med = float(np.median(valid))
        arr = np.where((arr > -25000) & (arr < 25000) & np.isfinite(arr), arr, med)
        lo, hi = np.percentile(arr, [0.5, 99.5])
        norm = np.clip((arr - lo) / max(hi - lo, 1e-5), 0.0, 1.0).astype(np.float32)
        np.save(dem_npy, norm)

# 4. Write internal Blender bpy script
bpy_path = os.path.join(WORK, "cinema_planet_master_bpy.py")
bpy_src = r'''
import bpy
import bmesh
import json
import math
import os
import sys
import numpy as np
from mathutils import Vector, Matrix, Euler

ASSETS = os.environ.get("DC_ASSETS_DIR", "/content/blender_work/assets")
OUT_ROOT = os.environ.get("DC_CINEMA_OUT", "/content/cinema_v3_out")
OUT_STILLS = os.path.join(OUT_ROOT, "stills")
OUT_VIDEOS = os.path.join(OUT_ROOT, "videos")
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "stills"
ONLY_RAW = os.environ.get("DC_ONLY_SHOTS", "").strip()
ONLY_TOKENS = [t.strip().lower() for t in ONLY_RAW.split(",") if t.strip()]

os.makedirs(OUT_STILLS, exist_ok=True)
os.makedirs(OUT_VIDEOS, exist_ok=True)


def should_run_shot(slug):
    if not ONLY_TOKENS:
        return True
    sl = slug.lower()
    return any(sl == tok or sl.startswith(tok) for tok in ONLY_TOKENS)


def fix_terminator(obj, val=0.12):
    if hasattr(obj, "cycles"):
        if hasattr(obj.cycles, "shadow_terminator_geometry_offset"):
            obj.cycles.shadow_terminator_geometry_offset = val
        if hasattr(obj.cycles, "shadow_terminator_shading_offset"):
            obj.cycles.shadow_terminator_shading_offset = val


def set_bezier(obj):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'


def add_cinema_compositor(scene, glare_thresh=1.08, glare_mix=-0.72, glare_size=7, fast_video=False):
    scene.use_nodes = True
    ct = scene.node_tree
    ct.nodes.clear()
    rl = ct.nodes.new("CompositorNodeRLayers")
    gl = ct.nodes.new("CompositorNodeGlare")
    gl.glare_type = 'FOG_GLOW'
    gl.quality = 'MEDIUM' if fast_video else 'HIGH'
    gl.threshold = glare_thresh
    gl.mix = glare_mix
    gl.size = glare_size
    comp = ct.nodes.new("CompositorNodeComposite")
    ct.links.new(rl.outputs["Image"], gl.inputs["Image"])
    ct.links.new(gl.outputs["Image"], comp.inputs["Image"])


def setup_cycles_gpu(
    samples=112,
    res_x=1920,
    res_y=1080,
    motion_blur=True,
    glare_thresh=1.08,
    glare_mix=-0.72,
    exposure=0.26,
):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    is_vid = (samples < 80)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.018 if is_vid else 0.010
    scene.cycles.use_denoising = True
    scene.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    if hasattr(scene.cycles, "denoising_use_gpu"):
        scene.cycles.denoising_use_gpu = True
    if hasattr(scene.render, "use_persistent_data"):
        scene.render.use_persistent_data = True
    scene.cycles.volume_bounces = 0
    scene.cycles.max_bounces = 6 if is_vid else 8
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 3.0
    scene.render.use_motion_blur = motion_blur
    scene.render.motion_blur_shutter = 0.45
    scene.render.fps = 24
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - High Contrast'
    scene.view_settings.exposure = exposure

    prefs = bpy.context.preferences.addons['cycles'].preferences
    gpu_locked = False
    for backend in ['OPTIX', 'CUDA']:
        prefs.compute_device_type = backend
        if hasattr(prefs, "refresh_devices"):
            prefs.refresh_devices()
        elif hasattr(prefs, "get_devices"):
            prefs.get_devices()
        matching = [d for d in prefs.devices if d.type == backend]
        if matching:
            for d in prefs.devices:
                d.use = (d.type == backend)
            gpu_locked = True
            print(f">>> CYCLES GPU LOCKED: {backend} -> {[d.name for d in matching]}", flush=True)
            break
    if not gpu_locked:
        if os.environ.get("DC_ALLOW_CPU") == "1":
            scene.cycles.device = 'CPU'
            scene.cycles.denoiser = 'OPENIMAGEDENOISE'
            if hasattr(scene.cycles, "denoising_use_gpu"):
                scene.cycles.denoising_use_gpu = False
            scene.cycles.samples = min(samples, 32)
            scene.cycles.adaptive_threshold = 0.028
            print(f">>> CYCLES CPU FALLBACK ACTIVE (DC_ALLOW_CPU=1, samples={scene.cycles.samples})", flush=True)
        else:
            raise RuntimeError(f"NO NVIDIA GPU LOCKED! Devices: {[(d.name, d.type) for d in prefs.devices]}")

    world = bpy.data.worlds.new("SpaceVoid")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.0, 0.0, 0.0, 1.0)
        bg.inputs[1].default_value = 0.0
    add_cinema_compositor(scene, glare_thresh=glare_thresh, glare_mix=glare_mix, fast_video=is_vid)
    return scene


def add_starfield_world(scene, strength=0.45):
    wn = scene.world.node_tree
    bg = wn.nodes.get("Background")
    tc = wn.nodes.new("ShaderNodeTexCoord")

    v1 = wn.nodes.new("ShaderNodeTexVoronoi")
    v1.inputs["Scale"].default_value = 84.0
    wn.links.new(tc.outputs["Generated"], v1.inputs["Vector"])
    r1 = wn.nodes.new("ShaderNodeMapRange")
    r1.interpolation_type = 'SMOOTHSTEP'
    r1.inputs["From Min"].default_value = 0.018
    r1.inputs["From Max"].default_value = 0.0
    wn.links.new(v1.outputs["Distance"], r1.inputs["Value"])
    sep1 = wn.nodes.new("ShaderNodeSeparateColor")
    wn.links.new(v1.outputs["Color"], sep1.inputs["Color"])
    sp1 = wn.nodes.new("ShaderNodeMapRange")
    sp1.interpolation_type = 'SMOOTHSTEP'
    sp1.inputs["From Min"].default_value = 0.78
    sp1.inputs["From Max"].default_value = 0.99
    wn.links.new(sep1.outputs["Red"], sp1.inputs["Value"])
    m1 = wn.nodes.new("ShaderNodeMath")
    m1.operation = 'MULTIPLY'
    wn.links.new(r1.outputs["Result"], m1.inputs[0])
    wn.links.new(sp1.outputs["Result"], m1.inputs[1])

    v2 = wn.nodes.new("ShaderNodeTexVoronoi")
    v2.inputs["Scale"].default_value = 195.0
    wn.links.new(tc.outputs["Generated"], v2.inputs["Vector"])
    r2 = wn.nodes.new("ShaderNodeMapRange")
    r2.interpolation_type = 'SMOOTHSTEP'
    r2.inputs["From Min"].default_value = 0.020
    r2.inputs["From Max"].default_value = 0.0
    wn.links.new(v2.outputs["Distance"], r2.inputs["Value"])
    sep2 = wn.nodes.new("ShaderNodeSeparateColor")
    wn.links.new(v2.outputs["Color"], sep2.inputs["Color"])
    sp2 = wn.nodes.new("ShaderNodeMapRange")
    sp2.interpolation_type = 'SMOOTHSTEP'
    sp2.inputs["From Min"].default_value = 0.62
    sp2.inputs["From Max"].default_value = 0.97
    wn.links.new(sep2.outputs["Blue"], sp2.inputs["Value"])
    m2 = wn.nodes.new("ShaderNodeMath")
    m2.operation = 'MULTIPLY'
    wn.links.new(r2.outputs["Result"], m2.inputs[0])
    wn.links.new(sp2.outputs["Result"], m2.inputs[1])
    m2d = wn.nodes.new("ShaderNodeMath")
    m2d.operation = 'MULTIPLY'
    m2d.inputs[1].default_value = 0.30
    wn.links.new(m2.outputs["Value"], m2d.inputs[0])

    add_s = wn.nodes.new("ShaderNodeMath")
    add_s.operation = 'ADD'
    wn.links.new(m1.outputs["Value"], add_s.inputs[0])
    wn.links.new(m2d.outputs["Value"], add_s.inputs[1])

    scol = wn.nodes.new("ShaderNodeMix")
    scol.data_type = 'RGBA'
    scol.inputs[6].default_value = (0.0, 0.0, 0.0, 1.0)
    scol.inputs[7].default_value = (0.86, 0.91, 1.0, 1.0)
    wn.links.new(add_s.outputs["Value"], scol.inputs["Factor"])
    wn.links.new(scol.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = strength


def make_cam(scene, name, loc, target_loc, lens=50.0, dof_fstop=None, dof_dist=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.04
    cd.clip_end = 1500.0
    if dof_fstop is not None:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = dof_fstop
        if dof_dist is not None:
            cd.dof.focus_distance = dof_dist
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    co.location = loc
    tgt = bpy.data.objects.new(name + "_Target", None)
    scene.collection.objects.link(tgt)
    tgt.location = target_loc
    tr = co.constraints.new('TRACK_TO')
    tr.target = tgt
    tr.track_axis = 'TRACK_NEGATIVE_Z'
    tr.up_axis = 'UP_Y'
    scene.camera = co
    return co, tgt


def aim_sun(scene, name, direction_vec, energy=6.0, color=(1.0, 0.97, 0.93), angle_deg=0.53):
    ld = bpy.data.lights.new(name, type='SUN')
    ld.energy = energy
    ld.color = color
    ld.angle = math.radians(angle_deg)
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    rot_q = (-Vector(direction_vec).normalized()).to_track_quat('-Z', 'Y')
    lo.rotation_euler = rot_q.to_euler()
    return lo


def keyframe_sun_vec_node(comb_node, frame_to_dir):
    for f, d in frame_to_dir:
        v = Vector(d).normalized()
        comb_node.inputs["X"].default_value = v.x
        comb_node.inputs["Y"].default_value = v.y
        comb_node.inputs["Z"].default_value = v.z
        comb_node.inputs["X"].keyframe_insert("default_value", frame=f)
        comb_node.inputs["Y"].keyframe_insert("default_value", frame=f)
        comb_node.inputs["Z"].keyframe_insert("default_value", frame=f)


# ==============================================================================
# 1. PIXEL-CALIBRATED JUNOCAM DUAL-MASK JUPITER MATERIAL
# ==============================================================================
def build_cinema_jupiter_mat(name, sun_dir_keyframes):
    mj = bpy.data.materials.new(name)
    mj.use_nodes = True
    nt = mj.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.90
    bs.inputs["Specular IOR Level"].default_value = 0.015
    bs.inputs["Subsurface Weight"].default_value = 0.0

    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(f"{ASSETS}/jupiter_14k_cassini_juno.jpg")

    # Separate R - B dual mask (warm_m 0.14..0.40) isolating terracotta storms from cool cobalt-teal belts
    sep_c = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(ti.outputs["Color"], sep_c.inputs["Color"])
    rb_sub = nt.nodes.new("ShaderNodeMath")
    rb_sub.operation = 'SUBTRACT'
    nt.links.new(sep_c.outputs["Red"], rb_sub.inputs[0])
    nt.links.new(sep_c.outputs["Blue"], rb_sub.inputs[1])
    warm_m = nt.nodes.new("ShaderNodeMapRange")
    warm_m.interpolation_type = 'SMOOTHSTEP'
    warm_m.inputs["From Min"].default_value = 0.14
    warm_m.inputs["From Max"].default_value = 0.40
    nt.links.new(rb_sub.outputs["Value"], warm_m.inputs["Value"])

    # Gamma 1.64 base contrast lift
    gm = nt.nodes.new("ShaderNodeGamma")
    gm.inputs["Gamma"].default_value = 1.64
    nt.links.new(ti.outputs["Color"], gm.inputs["Color"])

    # Cool belt branch: Hue=0.494, Sat=0.90, Val=0.76, multiplied (Factor=0.64) with cobalt-teal (0.38, 0.66, 0.98)
    hs_cool = nt.nodes.new("ShaderNodeHueSaturation")
    hs_cool.inputs["Hue"].default_value = 0.494
    hs_cool.inputs["Saturation"].default_value = 0.90
    hs_cool.inputs["Value"].default_value = 0.76
    nt.links.new(gm.outputs["Color"], hs_cool.inputs["Color"])

    cool_tint = nt.nodes.new("ShaderNodeMix")
    cool_tint.data_type = 'RGBA'
    cool_tint.blend_type = 'MULTIPLY'
    cool_tint.inputs["Factor"].default_value = 0.64
    cool_tint.inputs[7].default_value = (0.38, 0.66, 0.98, 1.0)
    nt.links.new(hs_cool.outputs["Color"], cool_tint.inputs[6])

    # Warm GRS/storm branch: Hue=0.484, Sat=1.12, Val=0.80
    hs_warm = nt.nodes.new("ShaderNodeHueSaturation")
    hs_warm.inputs["Hue"].default_value = 0.484
    hs_warm.inputs["Saturation"].default_value = 1.12
    hs_warm.inputs["Value"].default_value = 0.80
    nt.links.new(gm.outputs["Color"], hs_warm.inputs["Color"])

    # Combine cool and warm branches via R-B mask -> BrightContrast(Bright=-0.02, Contrast=0.32)
    j_col_mix = nt.nodes.new("ShaderNodeMix")
    j_col_mix.data_type = 'RGBA'
    nt.links.new(warm_m.outputs["Result"], j_col_mix.inputs["Factor"])
    nt.links.new(cool_tint.outputs[2], j_col_mix.inputs[6])
    nt.links.new(hs_warm.outputs["Color"], j_col_mix.inputs[7])

    bc = nt.nodes.new("ShaderNodeBrightContrast")
    bc.inputs["Bright"].default_value = -0.02
    bc.inputs["Contrast"].default_value = 0.32
    nt.links.new(j_col_mix.outputs[2], bc.inputs["Color"])

    # 2-octave zonal turbulence overlay (Factor=0.14)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp1 = nt.nodes.new("ShaderNodeMapping")
    mp1.inputs["Scale"].default_value = (22.0, 76.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp1.inputs["Vector"])
    nturb1 = nt.nodes.new("ShaderNodeTexNoise")
    nturb1.inputs["Scale"].default_value = 5.8
    nturb1.inputs["Detail"].default_value = 14.0
    nturb1.inputs["Distortion"].default_value = 2.6
    nt.links.new(mp1.outputs["Vector"], nturb1.inputs["Vector"])

    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (48.0, 152.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp2.inputs["Vector"])
    nturb2 = nt.nodes.new("ShaderNodeTexNoise")
    nturb2.inputs["Scale"].default_value = 9.2
    nturb2.inputs["Detail"].default_value = 12.0
    nturb2.inputs["Distortion"].default_value = 1.9
    nt.links.new(mp2.outputs["Vector"], nturb2.inputs["Vector"])

    turb_mix = nt.nodes.new("ShaderNodeMix")
    turb_mix.data_type = 'RGBA'
    turb_mix.inputs["Factor"].default_value = 0.35
    nt.links.new(nturb1.outputs["Color"], turb_mix.inputs[6])
    nt.links.new(nturb2.outputs["Color"], turb_mix.inputs[7])

    turb_fac = nt.nodes.new("ShaderNodeMath")
    turb_fac.operation = 'MULTIPLY_ADD'
    turb_fac.inputs[1].default_value = 0.35
    nt.links.new(nturb2.outputs["Fac"], turb_fac.inputs[0])
    nt.links.new(nturb1.outputs["Fac"], turb_fac.inputs[2])

    ov = nt.nodes.new("ShaderNodeMix")
    ov.data_type = 'RGBA'
    ov.blend_type = 'OVERLAY'
    ov.inputs["Factor"].default_value = 0.14
    nt.links.new(bc.outputs["Color"], ov.inputs[6])
    nt.links.new(turb_mix.outputs[2], ov.inputs[7])

    # Steep Minnaert gas-giant limb darkening
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42
    ld_cr = nt.nodes.new("ShaderNodeValToRGB")
    ld_cr.color_ramp.elements[0].position = 0.0
    ld_cr.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    ld_cr.color_ramp.elements[1].position = 0.995
    ld_cr.color_ramp.elements[1].color = (0.012, 0.018, 0.038, 1.0)
    m1 = ld_cr.color_ramp.elements.new(0.52)
    m1.color = (0.89, 0.90, 0.92, 1.0)
    m2 = ld_cr.color_ramp.elements.new(0.80)
    m2.color = (0.35, 0.39, 0.48, 1.0)
    m3 = ld_cr.color_ramp.elements.new(0.93)
    m3.color = (0.09, 0.12, 0.19, 1.0)
    nt.links.new(lw.outputs["Facing"], ld_cr.inputs["Fac"])

    ld_mix = nt.nodes.new("ShaderNodeMix")
    ld_mix.data_type = 'RGBA'
    ld_mix.blend_type = 'MULTIPLY'
    ld_mix.inputs["Factor"].default_value = 1.0
    nt.links.new(ov.outputs[2], ld_mix.inputs[6])
    nt.links.new(ld_cr.outputs["Color"], ld_mix.inputs[7])

    # Dynamic Sun-vector terminator extinction so night hemisphere stays 0.000 pure pitch black
    sun_vec = nt.nodes.new("ShaderNodeCombineXYZ")
    keyframe_sun_vec_node(sun_vec, sun_dir_keyframes)
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    dt = nt.nodes.new("ShaderNodeVectorMath")
    dt.operation = 'DOT_PRODUCT'
    nt.links.new(gn.outputs["Normal"], dt.inputs[0])
    nt.links.new(sun_vec.outputs["Vector"], dt.inputs[1])
    tm_r = nt.nodes.new("ShaderNodeMapRange")
    tm_r.interpolation_type = 'SMOOTHSTEP'
    tm_r.inputs["From Min"].default_value = -0.05
    tm_r.inputs["From Max"].default_value = 0.09
    nt.links.new(dt.outputs["Value"], tm_r.inputs["Value"])

    day_col = nt.nodes.new("ShaderNodeMix")
    day_col.data_type = 'RGBA'
    day_col.inputs[6].default_value = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(tm_r.outputs["Result"], day_col.inputs["Factor"])
    nt.links.new(ld_mix.outputs[2], day_col.inputs[7])
    nt.links.new(day_col.outputs[2], bs.inputs["Base Color"])

    spec_m = nt.nodes.new("ShaderNodeMath")
    spec_m.operation = 'MULTIPLY'
    spec_m.inputs[1].default_value = 0.015
    nt.links.new(tm_r.outputs["Result"], spec_m.inputs[0])
    nt.links.new(spec_m.outputs["Value"], bs.inputs["Specular IOR Level"])

    # Storm-eddy bump (Strength=0.24)
    mh = nt.nodes.new("ShaderNodeMath")
    mh.operation = 'MULTIPLY_ADD'
    mh.inputs[1].default_value = 0.26
    nt.links.new(turb_fac.outputs["Value"], mh.inputs[0])
    nt.links.new(ti.outputs["Color"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.24
    bp.inputs["Distance"].default_value = 0.016
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return mj


def add_cinema_rayleigh_shell(scene, jup_obj, radius, sun_dir_keyframes, strength=0.68):
    # Sunlit-only Rayleigh cyan rim (strength=0.68, 0.000 on night side)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=radius * 1.0055, location=jup_obj.location)
    sh = bpy.context.active_object
    sh.name = jup_obj.name + "_RayleighShell"
    bpy.ops.object.shade_smooth()
    sh.visible_shadow = False
    sh.parent = jup_obj
    sh.matrix_parent_inverse = jup_obj.matrix_world.inverted()

    ms = bpy.data.materials.new("M_" + sh.name)
    ms.use_nodes = True
    nt = ms.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.36, 0.74, 1.0, 1.0)

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.30
    in_r = nt.nodes.new("ShaderNodeMapRange")
    in_r.interpolation_type = 'SMOOTHSTEP'
    in_r.inputs["From Min"].default_value = 0.62
    in_r.inputs["From Max"].default_value = 0.90
    out_r = nt.nodes.new("ShaderNodeMapRange")
    out_r.interpolation_type = 'SMOOTHSTEP'
    out_r.inputs["From Min"].default_value = 0.996
    out_r.inputs["From Max"].default_value = 0.80
    nt.links.new(lw.outputs["Facing"], in_r.inputs["Value"])
    nt.links.new(lw.outputs["Facing"], out_r.inputs["Value"])

    spow = nt.nodes.new("ShaderNodeMath")
    spow.operation = 'POWER'
    spow.inputs[1].default_value = 4.2
    nt.links.new(out_r.outputs["Result"], spow.inputs[0])

    senv = nt.nodes.new("ShaderNodeMath")
    senv.operation = 'MULTIPLY'
    nt.links.new(in_r.outputs["Result"], senv.inputs[0])
    nt.links.new(spow.outputs["Value"], senv.inputs[1])

    gn = nt.nodes.new("ShaderNodeNewGeometry")
    sun_vec = nt.nodes.new("ShaderNodeCombineXYZ")
    keyframe_sun_vec_node(sun_vec, sun_dir_keyframes)
    sdot = nt.nodes.new("ShaderNodeVectorMath")
    sdot.operation = 'DOT_PRODUCT'
    nt.links.new(gn.outputs["Normal"], sdot.inputs[0])
    nt.links.new(sun_vec.outputs["Vector"], sdot.inputs[1])

    # Strictly 0.000 on night side (dot <= 0.03)
    sday = nt.nodes.new("ShaderNodeMapRange")
    sday.interpolation_type = 'SMOOTHSTEP'
    sday.inputs["From Min"].default_value = 0.03
    sday.inputs["From Max"].default_value = 0.46
    nt.links.new(sdot.outputs["Value"], sday.inputs["Value"])

    sfront = nt.nodes.new("ShaderNodeMath")
    sfront.operation = 'SUBTRACT'
    sfront.inputs[0].default_value = 1.0
    nt.links.new(gn.outputs["Backfacing"], sfront.inputs[1])

    sfac0 = nt.nodes.new("ShaderNodeMath")
    sfac0.operation = 'MULTIPLY'
    nt.links.new(senv.outputs["Value"], sfac0.inputs[0])
    nt.links.new(sday.outputs["Result"], sfac0.inputs[1])

    sfac = nt.nodes.new("ShaderNodeMath")
    sfac.operation = 'MULTIPLY'
    nt.links.new(sfac0.outputs["Value"], sfac.inputs[0])
    nt.links.new(sfront.outputs["Value"], sfac.inputs[1])

    sstr = nt.nodes.new("ShaderNodeMath")
    sstr.operation = 'MULTIPLY'
    sstr.inputs[1].default_value = strength
    nt.links.new(sfac.outputs["Value"], sstr.inputs[0])
    nt.links.new(sstr.outputs["Value"], em.inputs["Strength"])

    add_sh = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(trans.outputs["BSDF"], add_sh.inputs[0])
    nt.links.new(em.outputs["Emission"], add_sh.inputs[1])
    nt.links.new(add_sh.outputs["Shader"], out.inputs["Surface"])
    sh.data.materials.append(ms)
    return sh


def build_europa_mat(name):
    # Fixed Europa material: crisp icy alabaster-white/pale-cyan with rust lineae (zero yellow-olive cast)
    me = bpy.data.materials.new(name)
    me.use_nodes = True
    nt = me.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Specular IOR Level"].default_value = 0.36
    bs.inputs["Subsurface Weight"].default_value = 0.05
    bs.inputs["Subsurface Scale"].default_value = 0.02

    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg")

    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Hue"].default_value = 0.525
    hs.inputs["Saturation"].default_value = 0.62
    hs.inputs["Value"].default_value = 1.05

    bc = nt.nodes.new("ShaderNodeBrightContrast")
    bc.inputs["Contrast"].default_value = 0.24

    nt.links.new(ti.outputs["Color"], hs.inputs["Color"])
    nt.links.new(hs.outputs["Color"], bc.inputs["Color"])
    nt.links.new(bc.outputs["Color"], bs.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["From Min"].default_value = 0.25
    rm.inputs["From Max"].default_value = 0.85
    rm.inputs["To Min"].default_value = 0.56
    rm.inputs["To Max"].default_value = 0.22
    nt.links.new(ti.outputs["Color"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bs.inputs["Roughness"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.20
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(ti.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return me


def build_europa_backlit_transit_mat(name):
    # Dark backlit foreground moon transiting across Jupiter's bright GRS with subtle warm Jupiter-shine rim
    me = bpy.data.materials.new(name)
    me.use_nodes = True
    nt = me.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.72
    bs.inputs["Specular IOR Level"].default_value = 0.04

    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg")
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Hue"].default_value = 0.525
    hs.inputs["Saturation"].default_value = 0.58
    hs.inputs["Value"].default_value = 0.88
    nt.links.new(ti.outputs["Color"], hs.inputs["Color"])
    nt.links.new(hs.outputs["Color"], bs.inputs["Base Color"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.16
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(ti.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # Warm terracotta/amber Jupiter-shine grazing rim
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.28
    rim_r = nt.nodes.new("ShaderNodeMapRange")
    rim_r.interpolation_type = 'SMOOTHSTEP'
    rim_r.inputs["From Min"].default_value = 0.68
    rim_r.inputs["From Max"].default_value = 0.98
    nt.links.new(lw.outputs["Facing"], rim_r.inputs["Value"])

    rim_pow = nt.nodes.new("ShaderNodeMath")
    rim_pow.operation = 'POWER'
    rim_pow.inputs[1].default_value = 2.6
    nt.links.new(rim_r.outputs["Result"], rim_pow.inputs[0])

    rim_str = nt.nodes.new("ShaderNodeMath")
    rim_str.operation = 'MULTIPLY'
    rim_str.inputs[1].default_value = 0.14
    nt.links.new(rim_pow.outputs["Value"], rim_str.inputs[0])

    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.96, 0.64, 0.38, 1.0)
    nt.links.new(rim_str.outputs["Value"], em.inputs["Strength"])

    add_sh = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(bs.outputs["BSDF"], add_sh.inputs[0])
    nt.links.new(em.outputs["Emission"], add_sh.inputs[1])
    nt.links.new(add_sh.outputs["Shader"], out.inputs["Surface"])
    return me


def render_output(scene, slug, hero_frame, f_start, f_end, mode):
    scene.frame_start = f_start
    scene.frame_end = f_end
    if mode != "videos":
        scene.frame_set(hero_frame)
        scene.render.image_settings.file_format = 'PNG'
        scene.render.filepath = f"{OUT_STILLS}/{slug}_1080p.png"
        bpy.ops.render.render(write_still=True)
        print(f">>> SAVED STILL: {scene.render.filepath}", flush=True)
    else:
        scene.render.image_settings.file_format = 'FFMPEG'
        scene.render.ffmpeg.format = 'MPEG4'
        scene.render.ffmpeg.codec = 'H264'
        scene.render.ffmpeg.constant_rate_factor = 'HIGH'
        scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
        scene.render.filepath = f"{OUT_VIDEOS}/{slug}_1080p24.mp4"
        bpy.ops.render.render(animation=True)
        print(f">>> SAVED VIDEO: {scene.render.filepath}", flush=True)


# ==============================================================================
# SHOT 1: Jup_01_EclipseReveal (216f = 9.00s)
# Camera pulled back (dist 34 -> 29, lens 40mm), 88%-96% pure RGB(0,0,0) black,
# animated grazing 0.53-deg sun revealing a dramatic razor cobalt-teal & rust crescent.
# ==============================================================================
def build_shot1_jup_eclipse(mode):
    scene = setup_cycles_gpu(
        samples=112 if mode != "videos" else 32,
        glare_thresh=1.06,
        glare_mix=-0.70,
        exposure=0.52,
    )
    add_starfield_world(scene, strength=0.28)

    # Animated 0.53-deg sun starting with visible crisp crescent at f=1 (136 deg -> 82 deg across 292f)
    sun_kfs = []
    for k in range(13):
        f = 1 + int(round(k * (291 / 12.0)))
        az = math.radians(136.0 - (k / 12.0) * 54.0)
        el = math.radians(10.0 + (k / 12.0) * 5.0)
        sx = math.sin(az) * math.cos(el)
        sy = -math.cos(az) * math.cos(el)
        sz = math.sin(el)
        sun_kfs.append((f, (sx, sy, sz)))

    bpy.ops.mesh.primitive_uv_sphere_add(segments=240, ring_count=160, radius=7.8, location=(0.0, 0.0, 0.0))
    jup = bpy.context.active_object
    jup.name = "Jupiter_Eclipse"
    bpy.ops.object.shade_smooth()
    fix_terminator(jup, 0.12)
    jup.data.materials.append(build_cinema_jupiter_mat("M_Jup_Eclipse", sun_kfs))
    add_cinema_rayleigh_shell(scene, jup, 7.8, sun_kfs, strength=0.72)

    sun = aim_sun(scene, "Sun_Eclipse", sun_kfs[0][1], energy=6.4, color=(1.0, 0.97, 0.92), angle_deg=0.53)
    for f, d in sun_kfs:
        sun.rotation_euler = (-Vector(d).normalized()).to_track_quat('-Z', 'Y').to_euler()
        sun.keyframe_insert("rotation_euler", frame=f)
    set_bezier(sun)

    jup.rotation_euler = (math.radians(-8), math.radians(5), math.radians(-30))
    jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (math.radians(-8), math.radians(5), math.radians(-10))
    jup.keyframe_insert("rotation_euler", frame=292)
    set_bezier(jup)

    # Centered compact full sphere (~56% frame height, both poles visible, 360px legible from f=1)
    cam, tgt = make_cam(scene, "Cam_Jup01", (-1.5, -39.5, -0.4), (-0.2, 0.0, 0.0), lens=45.0)
    cam.location = (-1.5, -39.5, -0.4)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.4, -37.2, -0.1)
    cam.keyframe_insert("location", frame=146)
    cam.location = (0.5, -35.0, 0.2)
    cam.keyframe_insert("location", frame=292)
    set_bezier(cam)

    tgt.location = (-0.2, 0.0, 0.0)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (0.0, 0.0, 0.0)
    tgt.keyframe_insert("location", frame=292)
    set_bezier(tgt)

    render_output(scene, "Jup_01_EclipseReveal", hero_frame=146, f_start=1, f_end=292, mode=mode)


# ==============================================================================
# SHOT 2: Jup_02_TerminatorDrift (216f = 9.00s)
# Centered left-lit compact sphere matching Jup_01 end radius so 1.1s dissolve has zero double-crescent ghost.
# ==============================================================================
def build_shot2_jup_terminator(mode):
    scene = setup_cycles_gpu(
        samples=112 if mode != "videos" else 32,
        glare_thresh=1.08,
        glare_mix=-0.72,
        exposure=0.52,
    )
    add_starfield_world(scene, strength=0.35)

    # Left-lit raking sun angle matching @TheSpaceRaceYT 0:12-0:19 centered half-sphere
    sun_dir = Vector((-15.0, -6.5, 3.4)).normalized()
    sun_kfs = [(1, tuple(sun_dir)), (216, tuple(sun_dir))]

    bpy.ops.mesh.primitive_uv_sphere_add(segments=240, ring_count=160, radius=7.8, location=(0.0, 0.0, 0.0))
    jup = bpy.context.active_object
    jup.name = "Jupiter_Terminator"
    bpy.ops.object.shade_smooth()
    fix_terminator(jup, 0.12)
    jup.data.materials.append(build_cinema_jupiter_mat("M_Jup_Term", sun_kfs))
    add_cinema_rayleigh_shell(scene, jup, 7.8, sun_kfs, strength=0.72)

    aim_sun(scene, "Sun_Term", sun_dir, energy=6.4, color=(1.0, 0.97, 0.92), angle_deg=0.53)

    jup.rotation_euler = (math.radians(-9), math.radians(-4), math.radians(-34))
    jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (math.radians(-9), math.radians(-4), math.radians(-18))
    jup.keyframe_insert("rotation_euler", frame=216)
    set_bezier(jup)

    # Centered matching radius at f=1 -> slow push-in (zero sideways shift across dissolve)
    cam, tgt = make_cam(scene, "Cam_Jup02", (-1.2, -34.2, -0.3), (0.0, 0.0, 0.0), lens=45.0)
    cam.location = (-1.2, -34.2, -0.3)
    cam.keyframe_insert("location", frame=1)
    cam.location = (1.0, -30.5, 0.3)
    cam.keyframe_insert("location", frame=216)
    set_bezier(cam)

    tgt.location = (0.0, 0.0, 0.0)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (0.0, 0.0, 0.0)
    tgt.keyframe_insert("location", frame=216)
    set_bezier(tgt)

    render_output(scene, "Jup_02_TerminatorDrift", hero_frame=108, f_start=1, f_end=216, mode=mode)


# ==============================================================================
# SHOT 3: Jup_03_GRS_MoonTransit (192f = 8.00s)
# Cinema push-in showing Jupiter's curved sunlit bottom-right limb against starry space,
# swirling terracotta Great Red Spot, and foreground Galileo Europa transit.
# ==============================================================================
def build_shot3_jup_grs_transit(mode):
    scene = setup_cycles_gpu(
        samples=112 if mode != "videos" else 32,
        glare_thresh=1.08,
        glare_mix=-0.72,
        exposure=0.46,
    )
    add_starfield_world(scene, strength=0.38)

    sun_dir = Vector((14.0, -10.5, 3.6)).normalized()
    sun_kfs = [(1, tuple(sun_dir)), (192, tuple(sun_dir))]

    bpy.ops.mesh.primitive_uv_sphere_add(segments=240, ring_count=160, radius=7.8, location=(0.0, 0.0, 0.0))
    jup = bpy.context.active_object
    jup.name = "Jupiter_GRS"
    bpy.ops.object.shade_smooth()
    fix_terminator(jup, 0.12)
    jup.data.materials.append(build_cinema_jupiter_mat("M_Jup_GRS", sun_kfs))
    add_cinema_rayleigh_shell(scene, jup, 7.8, sun_kfs, strength=0.72)

    # Foreground Europa (r=0.29, y=-13.5) sunlit right crescent + warm Jupiter-shine fill and ZERO shadow cast
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=100, radius=0.29, location=(0.1, -13.5, -1.05))
    eur = bpy.context.active_object
    eur.name = "Europa_BacklitTransit"
    bpy.ops.object.shade_smooth()
    eur.visible_shadow = False
    fix_terminator(eur, 0.10)
    eur.data.materials.append(build_europa_backlit_transit_mat("M_Europa_BacklitTransit"))

    eur.location = (1.7, -13.5, -0.85)
    eur.keyframe_insert("location", frame=1)
    eur.location = (-1.5, -13.5, -1.25)
    eur.keyframe_insert("location", frame=192)
    set_bezier(eur)

    # Soft warm Jupiter-shine area fill illuminating Europa's left shadow hemisphere
    js_d = bpy.data.lights.new("JupiterShine_Fill", type='AREA')
    js_d.energy = 28.0
    js_d.size = 2.8
    js_d.color = (0.96, 0.76, 0.56)
    js_o = bpy.data.objects.new("JupiterShine_Fill", js_d)
    scene.collection.objects.link(js_o)
    js_o.location = (0.4, -11.2, -0.8)
    js_tr = js_o.constraints.new('TRACK_TO')
    js_tr.target = eur
    js_tr.track_axis = 'TRACK_NEGATIVE_Z'
    js_tr.up_axis = 'UP_Y'

    aim_sun(scene, "Sun_GRS", sun_dir, energy=6.2, color=(1.0, 0.97, 0.92), angle_deg=0.53)

    jup.rotation_euler = (math.radians(-11), 0.0, math.radians(-26))
    jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (math.radians(-11), 0.0, math.radians(-15))
    jup.keyframe_insert("rotation_euler", frame=192)
    set_bezier(jup)

    # Pulled slightly back so curved sunlit bottom-right limb + cyan Rayleigh horizon show against starry space
    cam, tgt = make_cam(scene, "Cam_Jup03", (-2.6, -24.6, -1.5), (1.3, 0.0, 0.85), lens=48.0)
    cam.location = (-2.6, -24.6, -1.5)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-1.2, -23.4, -1.15)
    cam.keyframe_insert("location", frame=96)
    cam.location = (0.2, -22.2, -0.8)
    cam.keyframe_insert("location", frame=192)
    set_bezier(cam)

    tgt.location = (1.3, 0.0, 0.85)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (1.6, 0.0, 0.95)
    tgt.keyframe_insert("location", frame=192)
    set_bezier(tgt)

    render_output(scene, "Jup_03_GRS_MoonTransit", hero_frame=96, f_start=1, f_end=192, mode=mode)


# ==============================================================================
# SHOT 4: Jup_04_BacklitRingDust (156f = 6.50s)
# Physically shadowed continuous gossamer annular ring sheet + 3,200 non-emissive
# fine dust motes (ZERO Emission so Jupiter's night shadow naturally darkens the night side).
# ==============================================================================
def build_shot4_jup_ring_dust(mode):
    scene = setup_cycles_gpu(
        samples=112 if mode != "videos" else 32,
        glare_thresh=1.04,
        glare_mix=-0.70,
        exposure=0.46,
    )
    add_starfield_world(scene, strength=0.35)

    sun_dir = Vector((13.5, -9.5, 2.4)).normalized()
    sun_kfs = [(1, tuple(sun_dir)), (156, tuple(sun_dir))]

    bpy.ops.mesh.primitive_uv_sphere_add(segments=240, ring_count=160, radius=7.8, location=(0.0, 0.0, 0.0))
    jup = bpy.context.active_object
    jup.name = "Jupiter_RingSweep"
    bpy.ops.object.shade_smooth()
    fix_terminator(jup, 0.12)
    jup.visible_shadow = True
    jup.data.materials.append(build_cinema_jupiter_mat("M_Jup_RingSweep", sun_kfs))
    add_cinema_rayleigh_shell(scene, jup, 7.8, sun_kfs, strength=0.70)

    # 1. Continuous gossamer annular ring sheet (256x24 quad ring, receives Jupiter shadow, ZERO Emission)
    sheet_mesh = bpy.data.meshes.new("Jupiter_GossamerRingSheet")
    sheet_obj = bpy.data.objects.new("Jupiter_GossamerRingSheet", sheet_mesh)
    scene.collection.objects.link(sheet_obj)
    sbm = bmesh.new()
    n_seg, n_rad = 256, 24
    r_in, r_out = 8.3, 17.5
    ring_verts = []
    for ir in range(n_rad + 1):
        rr = r_in + (r_out - r_in) * (ir / float(n_rad))
        row = []
        for iseg in range(n_seg):
            ang = (2.0 * math.pi * iseg) / float(n_seg)
            row.append(sbm.verts.new((rr * math.cos(ang), rr * math.sin(ang), 0.0)))
        ring_verts.append(row)
    for ir in range(n_rad):
        for iseg in range(n_seg):
            jn = (iseg + 1) % n_seg
            sbm.faces.new((ring_verts[ir][iseg], ring_verts[ir + 1][iseg], ring_verts[ir + 1][jn], ring_verts[ir][jn]))
    sbm.to_mesh(sheet_mesh)
    sbm.free()
    if len(sheet_mesh.polygons) > 0:
        sheet_mesh.polygons.foreach_set("use_smooth", [True] * len(sheet_mesh.polygons))
    sheet_obj.visible_shadow = False

    m_sheet = bpy.data.materials.new("M_GossamerRingSheet")
    m_sheet.use_nodes = True
    snt = m_sheet.node_tree
    snt.nodes.clear()
    sout = snt.nodes.new("ShaderNodeOutputMaterial")
    str_bsdf = snt.nodes.new("ShaderNodeBsdfTransparent")
    sp_bsdf = snt.nodes.new("ShaderNodeBsdfPrincipled")
    sp_bsdf.inputs["Base Color"].default_value = (0.88, 0.80, 0.71, 1.0)
    sp_bsdf.inputs["Roughness"].default_value = 0.58
    sp_bsdf.inputs["Specular IOR Level"].default_value = 0.35
    stl_bsdf = snt.nodes.new("ShaderNodeBsdfTranslucent")
    stl_bsdf.inputs["Color"].default_value = (0.92, 0.83, 0.73, 1.0)
    s_lit = snt.nodes.new("ShaderNodeMixShader")
    s_lit.inputs["Fac"].default_value = 0.45
    snt.links.new(sp_bsdf.outputs["BSDF"], s_lit.inputs[1])
    snt.links.new(stl_bsdf.outputs["BSDF"], s_lit.inputs[2])

    stc = snt.nodes.new("ShaderNodeTexCoord")
    srad = snt.nodes.new("ShaderNodeVectorMath")
    srad.operation = 'LENGTH'
    snt.links.new(stc.outputs["Object"], srad.inputs[0])

    s_in = snt.nodes.new("ShaderNodeMapRange")
    s_in.interpolation_type = 'SMOOTHSTEP'
    s_in.inputs["From Min"].default_value = 8.5
    s_in.inputs["From Max"].default_value = 10.2
    snt.links.new(srad.outputs["Value"], s_in.inputs["Value"])

    s_out = snt.nodes.new("ShaderNodeMapRange")
    s_out.interpolation_type = 'SMOOTHSTEP'
    s_out.inputs["From Min"].default_value = 15.8
    s_out.inputs["From Max"].default_value = 11.4
    snt.links.new(srad.outputs["Value"], s_out.inputs["Value"])

    s_band = snt.nodes.new("ShaderNodeMath")
    s_band.operation = 'MULTIPLY'
    snt.links.new(s_in.outputs["Result"], s_band.inputs[0])
    snt.links.new(s_out.outputs["Result"], s_band.inputs[1])

    s_freq = snt.nodes.new("ShaderNodeMath")
    s_freq.operation = 'MULTIPLY'
    s_freq.inputs[1].default_value = 5.5
    snt.links.new(srad.outputs["Value"], s_freq.inputs[0])
    s_sin = snt.nodes.new("ShaderNodeMath")
    s_sin.operation = 'SINE'
    snt.links.new(s_freq.outputs["Value"], s_sin.inputs[0])
    s_ringlet = snt.nodes.new("ShaderNodeMath")
    s_ringlet.operation = 'MULTIPLY_ADD'
    s_ringlet.inputs[1].default_value = 0.28
    s_ringlet.inputs[2].default_value = 0.72
    snt.links.new(s_sin.outputs["Value"], s_ringlet.inputs[0])

    s_ns = snt.nodes.new("ShaderNodeTexNoise")
    s_ns.inputs["Scale"].default_value = 185.0
    s_ns.inputs["Detail"].default_value = 12.0
    snt.links.new(stc.outputs["Object"], s_ns.inputs["Vector"])
    s_grain = snt.nodes.new("ShaderNodeMath")
    s_grain.operation = 'MULTIPLY_ADD'
    s_grain.inputs[1].default_value = 0.45
    s_grain.inputs[2].default_value = 0.55
    snt.links.new(s_ns.outputs["Fac"], s_grain.inputs[0])

    s_m1 = snt.nodes.new("ShaderNodeMath")
    s_m1.operation = 'MULTIPLY'
    snt.links.new(s_band.outputs["Value"], s_m1.inputs[0])
    snt.links.new(s_ringlet.outputs["Value"], s_m1.inputs[1])

    s_m2 = snt.nodes.new("ShaderNodeMath")
    s_m2.operation = 'MULTIPLY'
    snt.links.new(s_m1.outputs["Value"], s_m2.inputs[0])
    snt.links.new(s_grain.outputs["Value"], s_m2.inputs[1])

    s_op = snt.nodes.new("ShaderNodeMath")
    s_op.operation = 'MULTIPLY'
    s_op.inputs[1].default_value = 0.42
    snt.links.new(s_m2.outputs["Value"], s_op.inputs[0])

    s_mix = snt.nodes.new("ShaderNodeMixShader")
    snt.links.new(s_op.outputs["Value"], s_mix.inputs["Fac"])
    snt.links.new(str_bsdf.outputs["BSDF"], s_mix.inputs[1])
    snt.links.new(s_lit.outputs["Shader"], s_mix.inputs[2])
    snt.links.new(s_mix.outputs["Shader"], sout.inputs["Surface"])
    sheet_obj.data.materials.append(m_sheet)

    # 2. 3,200 fine non-emissive ring dust micro-grains (ZERO Emission -> fall dark in Jupiter's night shadow!)
    rng = np.random.default_rng(2026)
    ring_mesh = bpy.data.meshes.new("Jupiter_RingDustParticles")
    ring_obj = bpy.data.objects.new("Jupiter_RingDustParticles", ring_mesh)
    scene.collection.objects.link(ring_obj)
    bm = bmesh.new()

    cam_p0 = Vector((-4.4, -19.0, 0.24))
    cam_p1 = Vector((-2.0, -17.6, 0.08))
    cam_seg = cam_p1 - cam_p0
    cam_seg_len2 = max(cam_seg.length_squared, 1e-6)

    n_particles = 3200
    created = 0
    attempts = 0
    while created < n_particles and attempts < n_particles * 3:
        attempts += 1
        if created < int(n_particles * 0.78):
            ang = rng.uniform(-math.radians(140.0), -math.radians(30.0))
            rad = rng.uniform(9.0, 15.6)
            z_off = rng.normal(0.0, 0.07)
        else:
            ang = rng.uniform(0.0, 2.0 * math.pi)
            rad = rng.uniform(8.8, 16.2)
            z_off = rng.normal(0.0, 0.09)
        px = rad * math.cos(ang)
        py = rad * math.sin(ang)
        pz = z_off
        p_vec = Vector((px, py, pz))
        t_proj = max(0.0, min(1.0, (p_vec - cam_p0).dot(cam_seg) / cam_seg_len2))
        closest_cam = cam_p0 + cam_seg * t_proj
        if (p_vec - closest_cam).length < 4.2:
            continue
        g_rad = float(rng.uniform(0.0018, 0.0046) * (1.2 if rng.random() < 0.10 else 1.0))
        rot_m = Euler((rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)), 'XYZ').to_matrix().to_4x4()
        scl_m = Matrix.Diagonal((
            g_rad * rng.uniform(0.8, 1.3),
            g_rad * rng.uniform(0.8, 1.3),
            g_rad * rng.uniform(0.6, 1.1),
            1.0,
        ))
        mat_xform = Matrix.Translation((px, py, pz)) @ rot_m @ scl_m
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mat_xform)
        created += 1

    bm.to_mesh(ring_mesh)
    bm.free()
    if len(ring_mesh.polygons) > 0:
        ring_mesh.polygons.foreach_set("use_smooth", [True] * len(ring_mesh.polygons))
    ring_obj.visible_shadow = False

    # Pure physically lit non-emissive dust grain shader (zero self-glow over Jupiter's night side)
    m_dust = bpy.data.materials.new("M_BacklitRingDust")
    m_dust.use_nodes = True
    dnt = m_dust.node_tree
    dnt.nodes.clear()
    dout = dnt.nodes.new("ShaderNodeOutputMaterial")
    dbs = dnt.nodes.new("ShaderNodeBsdfPrincipled")
    dbs.inputs["Base Color"].default_value = (0.90, 0.82, 0.73, 1.0)
    dbs.inputs["Roughness"].default_value = 0.52
    dbs.inputs["Specular IOR Level"].default_value = 0.35
    dtl = dnt.nodes.new("ShaderNodeBsdfTranslucent")
    dtl.inputs["Color"].default_value = (0.94, 0.86, 0.76, 1.0)
    dmix = dnt.nodes.new("ShaderNodeMixShader")
    dmix.inputs["Fac"].default_value = 0.45
    dnt.links.new(dbs.outputs["BSDF"], dmix.inputs[1])
    dnt.links.new(dtl.outputs["BSDF"], dmix.inputs[2])
    dnt.links.new(dmix.outputs["Shader"], dout.inputs["Surface"])
    ring_obj.data.materials.append(m_dust)

    aim_sun(scene, "Sun_Ring", sun_dir, energy=6.8, color=(1.0, 0.97, 0.92), angle_deg=0.53)

    jup.rotation_euler = (math.radians(-6), math.radians(7), math.radians(-18))
    jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (math.radians(-6), math.radians(7), math.radians(-8))
    jup.keyframe_insert("rotation_euler", frame=156)
    set_bezier(jup)

    # Slow orbital drift of continuous gossamer sheet + micro-grains
    for robj in (sheet_obj, ring_obj):
        robj.rotation_euler = (math.radians(1.8), math.radians(-2.2), math.radians(0.0))
        robj.keyframe_insert("rotation_euler", frame=1)
        robj.rotation_euler = (math.radians(1.8), math.radians(-2.2), math.radians(4.8))
        robj.keyframe_insert("rotation_euler", frame=156)
        set_bezier(robj)

    # Equatorial sweep matching @TheSpaceRaceYT 0:28-0:30 shadowed ring veil
    cam, tgt = make_cam(
        scene,
        "Cam_Jup04",
        (-4.4, -19.0, 0.24),
        (0.9, 0.0, 0.0),
        lens=48.0,
        dof_fstop=3.6,
        dof_dist=13.5,
    )
    cam.location = (-4.4, -19.0, 0.24)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-2.0, -17.6, 0.08)
    cam.keyframe_insert("location", frame=156)
    set_bezier(cam)

    tgt.location = (0.9, 0.0, 0.0)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (1.2, 0.0, 0.04)
    tgt.keyframe_insert("location", frame=156)
    set_bezier(tgt)

    render_output(scene, "Jup_04_BacklitRingDust", hero_frame=78, f_start=1, f_end=156, mode=mode)


# ==============================================================================
# SHOT 5: Eur_05_AlabasterIceFlyby (168f = 7.00s)
# Reusable vault shot with fixed build_europa_mat (Hue=0.525, Sat=0.62, Val=1.05,
# Contrast=0.24) for crisp icy alabaster-white/pale-cyan crust with rust lineae.
# ==============================================================================
def build_shot5_europa_flyby(mode):
    scene = setup_cycles_gpu(
        samples=112 if mode != "videos" else 32,
        glare_thresh=1.08,
        glare_mix=-0.72,
        exposure=0.26,
    )
    add_starfield_world(scene, strength=0.45)

    sun_dir = Vector((18.0, 5.5, 7.0)).normalized()
    sun_kfs = [(1, tuple(sun_dir)), (168, tuple(sun_dir))]

    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=150, radius=4.2, location=(0.0, 0.0, -3.4))
    eur = bpy.context.active_object
    eur.name = "Europa_AlabasterFlyby"
    bpy.ops.object.shade_smooth()
    fix_terminator(eur, 0.12)
    eur.data.materials.append(build_europa_mat("M_Europa_Alabaster"))

    eur.rotation_euler = (math.radians(82), math.radians(-8), math.radians(-18))
    eur.keyframe_insert("rotation_euler", frame=1)
    eur.rotation_euler = (math.radians(82), math.radians(-8), math.radians(-4))
    eur.keyframe_insert("rotation_euler", frame=168)
    set_bezier(eur)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=140, radius=14.0, location=(-13.5, 29.0, 9.5))
    jup = bpy.context.active_object
    jup.name = "Jupiter_Horizon"
    bpy.ops.object.shade_smooth()
    fix_terminator(jup, 0.12)
    jup.data.materials.append(build_cinema_jupiter_mat("M_Jup_Horizon", sun_kfs))
    add_cinema_rayleigh_shell(scene, jup, 14.0, sun_kfs, strength=0.68)

    aim_sun(scene, "Sun_Europa", sun_dir, energy=6.0, color=(1.0, 0.97, 0.93), angle_deg=0.53)

    cam, tgt = make_cam(scene, "Cam_Eur05", (4.6, -6.4, 2.25), (-1.2, 2.0, 0.55), lens=42.0)
    cam.location = (4.6, -6.4, 2.25)
    cam.keyframe_insert("location", frame=1)
    cam.location = (1.4, -5.2, 1.95)
    cam.keyframe_insert("location", frame=168)
    set_bezier(cam)

    tgt.location = (-1.2, 2.0, 0.55)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (-2.6, 4.0, 1.35)
    tgt.keyframe_insert("location", frame=168)
    set_bezier(tgt)

    render_output(scene, "Eur_05_AlabasterIceFlyby", hero_frame=84, f_start=1, f_end=168, mode=mode)


# ==============================================================================
# SHARED LUNAR ENVIRONMENT & OFFICIAL NASA APOLLO LUNAR MODULE .GLB RIG + QA
# ==============================================================================
def build_kapton_mli_material(name="M_NASA_GoldKapton_MLI"):
    # Quilted gold Kapton MLI with tape seam quilting + multi-scale crinkles
    m_kapton = bpy.data.materials.new(name)
    m_kapton.use_nodes = True
    kt = m_kapton.node_tree
    kb = kt.nodes.get("Principled BSDF")
    kb.inputs["Metallic"].default_value = 0.95
    kb.inputs["Roughness"].default_value = 0.21

    kg = kt.nodes.new("ShaderNodeNewGeometry")
    kv1 = kt.nodes.new("ShaderNodeTexVoronoi")
    kv1.feature = 'DISTANCE_TO_EDGE'
    kv1.inputs["Scale"].default_value = 72.0
    kv2 = kt.nodes.new("ShaderNodeTexVoronoi")
    kv2.inputs["Scale"].default_value = 175.0
    kn = kt.nodes.new("ShaderNodeTexNoise")
    kn.inputs["Scale"].default_value = 95.0
    kn.inputs["Detail"].default_value = 12.0
    kn.inputs["Roughness"].default_value = 0.74

    kseam = kt.nodes.new("ShaderNodeTexBrick")
    kseam.offset = 0.0
    kseam.inputs["Color1"].default_value = (0.86, 0.58, 0.10, 1.0)
    kseam.inputs["Color2"].default_value = (0.80, 0.52, 0.09, 1.0)
    kseam.inputs["Mortar"].default_value = (0.48, 0.30, 0.05, 1.0)
    kseam.inputs["Scale"].default_value = 4.5
    kseam.inputs["Mortar Size"].default_value = 0.022
    kseam.inputs["Brick Width"].default_value = 0.65
    kseam.inputs["Row Height"].default_value = 0.65

    for nd in (kv1, kv2, kn, kseam):
        kt.links.new(kg.outputs["Position"], nd.inputs["Vector"])
    kt.links.new(kseam.outputs["Color"], kb.inputs["Base Color"])

    km1 = kt.nodes.new("ShaderNodeMath")
    km1.operation = 'MULTIPLY_ADD'
    km1.inputs[1].default_value = 0.42
    kt.links.new(kv1.outputs["Distance"], km1.inputs[0])
    kt.links.new(kv2.outputs["Distance"], km1.inputs[2])

    km2 = kt.nodes.new("ShaderNodeMath")
    km2.operation = 'MULTIPLY_ADD'
    km2.inputs[1].default_value = 0.35
    kt.links.new(kn.outputs["Fac"], km2.inputs[0])
    kt.links.new(km1.outputs["Value"], km2.inputs[2])

    km3 = kt.nodes.new("ShaderNodeMath")
    km3.operation = 'MULTIPLY_ADD'
    km3.inputs[1].default_value = 0.55
    kt.links.new(kseam.outputs["Fac"], km3.inputs[0])
    kt.links.new(km2.outputs["Value"], km3.inputs[2])

    kbp = kt.nodes.new("ShaderNodeBump")
    kbp.inputs["Strength"].default_value = 0.36
    kbp.inputs["Distance"].default_value = 0.008
    kt.links.new(km3.outputs["Value"], kbp.inputs["Height"])
    kt.links.new(kbp.outputs["Normal"], kb.inputs["Normal"])
    return m_kapton


def build_brushed_titanium_material(name="M_NASA_BrushedTitanium"):
    m_ti = bpy.data.materials.new(name)
    m_ti.use_nodes = True
    nt = m_ti.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.58, 0.60, 0.64, 1.0)
    bs.inputs["Metallic"].default_value = 0.88
    bs.inputs["Roughness"].default_value = 0.30

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.0, 42.0, 6.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 16.0
    ns.inputs["Detail"].default_value = 10.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m_ti


def upgrade_lander_materials(mesh_objs, m_kapton, m_titanium):
    # Upgrade gold Kapton MLI bump & brushed titanium PBR while preserving image decals and filling empty slots
    for obj in mesh_objs:
        if len(obj.data.materials) == 0:
            obj.data.materials.append(m_titanium)
            continue
        for idx, mat in enumerate(obj.data.materials):
            if mat is None:
                obj.data.materials[idx] = m_titanium
                continue
            mname = mat.name.lower()
            has_img = False
            is_warm_gold = False
            if mat.use_nodes and mat.node_tree:
                for nd in mat.node_tree.nodes:
                    if nd.type == 'TEX_IMAGE' and nd.image is not None:
                        has_img = True
                bs = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if bs is not None:
                    c = bs.inputs["Base Color"].default_value
                    if c[0] > 0.42 and c[1] > 0.24 and c[0] > c[2] * 1.45:
                        is_warm_gold = True

            if any(k in mname for k in ("gold", "foil", "kapton", "mli", "amber", "yellow", "thermal")) or (
                is_warm_gold and not has_img
            ):
                if not has_img:
                    obj.data.materials[idx] = m_kapton
                elif mat.use_nodes and mat.node_tree:
                    # Inject Kapton crinkle bump onto textured gold foil material
                    kt = mat.node_tree
                    bs = next((n for n in kt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                    if bs is not None and not bs.inputs["Normal"].is_linked:
                        bs.inputs["Metallic"].default_value = 0.92
                        bs.inputs["Roughness"].default_value = 0.23
                        kg = kt.nodes.new("ShaderNodeNewGeometry")
                        kv = kt.nodes.new("ShaderNodeTexVoronoi")
                        kv.feature = 'DISTANCE_TO_EDGE'
                        kv.inputs["Scale"].default_value = 72.0
                        kt.links.new(kg.outputs["Position"], kv.inputs["Vector"])
                        kbp = kt.nodes.new("ShaderNodeBump")
                        kbp.inputs["Strength"].default_value = 0.34
                        kbp.inputs["Distance"].default_value = 0.008
                        kt.links.new(kv.outputs["Distance"], kbp.inputs["Height"])
                        kt.links.new(kbp.outputs["Normal"], bs.inputs["Normal"])
            elif any(k in mname for k in ("metal", "alum", "titan", "silver", "strut", "leg", "dish", "antenna")) and not has_img:
                obj.data.materials[idx] = m_titanium
            elif not has_img and mat.use_nodes and mat.node_tree:
                # Upgrade remaining plain grey/white ascent cabin meshes to riveted brushed aerospace aluminum
                at = mat.node_tree
                bs = next((n for n in at.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if bs is not None and not bs.inputs["Normal"].is_linked:
                    bs.inputs["Metallic"].default_value = 0.46
                    bs.inputs["Roughness"].default_value = 0.34
                    ag = at.nodes.new("ShaderNodeNewGeometry")
                    av = at.nodes.new("ShaderNodeTexVoronoi")
                    av.feature = 'DISTANCE_TO_EDGE'
                    av.inputs["Scale"].default_value = 28.0
                    at.links.new(ag.outputs["Position"], av.inputs["Vector"])
                    an = at.nodes.new("ShaderNodeTexNoise")
                    an.inputs["Scale"].default_value = 180.0
                    an.inputs["Detail"].default_value = 8.0
                    at.links.new(ag.outputs["Position"], an.inputs["Vector"])
                    am = at.nodes.new("ShaderNodeMath")
                    am.operation = 'MULTIPLY_ADD'
                    am.inputs[1].default_value = 0.35
                    at.links.new(an.outputs["Fac"], am.inputs[0])
                    at.links.new(av.outputs["Distance"], am.inputs[2])
                    abp = at.nodes.new("ShaderNodeBump")
                    abp.inputs["Strength"].default_value = 0.14
                    abp.inputs["Distance"].default_value = 0.005
                    at.links.new(am.outputs["Value"], abp.inputs["Height"])
                    at.links.new(abp.outputs["Normal"], bs.inputs["Normal"])


def import_and_qa_nasa_lander(scene, write_qa_report=True):
    before_objs = set(bpy.data.objects)
    glb_path = f"{ASSETS}/Apollo_Lunar_Module.glb"
    bpy.ops.import_scene.gltf(filepath=glb_path)
    bpy.context.view_layer.update()

    new_objs = [o for o in bpy.data.objects if o not in before_objs]
    mesh_objs = [o for o in new_objs if o.type == 'MESH']
    if not mesh_objs:
        raise RuntimeError(f"Failed to import any mesh objects from {glb_path}")

    # Ensure zero negative scales on imported objects before bounding box normalization
    for o in new_objs:
        if any(s < 0.0 for s in o.scale):
            o.scale = (abs(o.scale.x), abs(o.scale.y), abs(o.scale.z))
    bpy.context.view_layer.update()

    # Compute world-space bounding box of all imported meshes
    min_v = Vector((1e9, 1e9, 1e9))
    max_v = Vector((-1e9, -1e9, -1e9))
    for obj in mesh_objs:
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            min_v.x = min(min_v.x, wc.x)
            min_v.y = min(min_v.y, wc.y)
            min_v.z = min(min_v.z, wc.z)
            max_v.x = max(max_v.x, wc.x)
            max_v.y = max(max_v.y, wc.y)
            max_v.z = max(max_v.z, wc.z)

    raw_height = max(max_v.z - min_v.z, 1e-4)
    target_height = 4.2
    norm_scale = target_height / raw_height
    cx = 0.5 * (min_v.x + max_v.x)
    cy = 0.5 * (min_v.y + max_v.y)

    # Create LunarModuleRig (footpads at local Z=0.0, centered on XY)
    rig = bpy.data.objects.new("LunarModuleRig", None)
    scene.collection.objects.link(rig)

    norm_empty = bpy.data.objects.new("LunarModuleNorm", None)
    scene.collection.objects.link(norm_empty)
    norm_empty.parent = rig
    norm_empty.scale = (norm_scale, norm_scale, norm_scale)
    norm_empty.location = (-cx * norm_scale, -cy * norm_scale, -min_v.z * norm_scale)

    # Parent top-level imported objects cleanly to LunarModuleNorm
    new_set = set(new_objs)
    for o in new_objs:
        if o.parent is None or o.parent not in new_set:
            o.parent = norm_empty

    bpy.context.view_layer.update()

    # Upgrade gold Kapton MLI and brushed titanium PBR materials
    m_kapton = build_kapton_mli_material()
    m_titanium = build_brushed_titanium_material()
    upgrade_lander_materials(mesh_objs, m_kapton, m_titanium)

    # Embedded Blender Asset QA check
    total_tris = 0
    missing_mat_slots = 0
    negative_scales = 0
    inverted_normals = 0

    for obj in mesh_objs:
        total_tris += sum(max(0, len(p.vertices) - 2) for p in obj.data.polygons)
        if len(obj.material_slots) == 0:
            missing_mat_slots += 1
        else:
            missing_mat_slots += sum(1 for s in obj.material_slots if s.material is None)

        wscale = obj.matrix_world.to_scale()
        if any(v < 0.0 for v in wscale):
            negative_scales += 1

        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bad_edges = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
        if bad_edges > 0:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(obj.data)
            obj.data.update()
            bad_edges = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
        inverted_normals += bad_edges
        bm.free()

    # Verify final normalized height
    bpy.context.view_layer.update()
    fmin_z, fmax_z = 1e9, -1e9
    for obj in mesh_objs:
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            fmin_z = min(fmin_z, wc.z)
            fmax_z = max(fmax_z, wc.z)
    final_height = round(float(fmax_z - fmin_z), 4)

    qa_report = {
        "asset": "Apollo_Lunar_Module.glb",
        "mesh_count": len(mesh_objs),
        "total_triangles": int(total_tris),
        "normalized_height": final_height,
        "missing_material_slots": int(missing_mat_slots),
        "inverted_normals": int(inverted_normals),
        "negative_scales": int(negative_scales),
        "passed": bool(
            total_tris > 5000
            and missing_mat_slots == 0
            and inverted_normals == 0
            and negative_scales == 0
        ),
    }

    if write_qa_report:
        qa_path = f"{OUT_STILLS}/qa_lander_report.json"
        with open(qa_path, "w", encoding="utf-8") as qf:
            json.dump(qa_report, qf, indent=2)
        print(f">>> LANDER ASSET QA REPORT SAVED: {qa_path} -> {qa_report}", flush=True)

    if total_tris <= 5000 or missing_mat_slots != 0 or negative_scales != 0:
        raise RuntimeError(f"NASA Lander QA failed: {qa_report}")

    # Preserve crisp angular ascent-stage cabin seams while keeping curved dishes/nozzles smooth
    for obj in mesh_objs:
        es = obj.modifiers.new(name="EdgeSplit_35deg", type='EDGE_SPLIT')
        es.use_edge_angle = True
        es.split_angle = math.radians(35.0)
        es.use_edge_sharp = True

    return rig


def add_three_layer_thruster_plume(scene, rig):
    # Crisp 3-layer vacuum Mach thruster plume fading cleanly well above the regolith
    specs = [
        ("Plume_InnerCore", 0.30, 0.14, 1.05, (1.0, 0.62, 0.26, 1.0), 4.8, 0.22, -0.22),
        ("Plume_MidSheath", 0.50, 0.20, 1.45, (1.0, 0.80, 0.55, 1.0), 2.4, 0.12, -0.36),
        ("Plume_OuterVeil", 0.74, 0.26, 1.75, (0.55, 0.76, 1.0, 1.0), 1.5, 0.06, -0.48),
    ]
    plume_objs = []
    for pname, r_bot, r_top, depth, col, em_str, max_alpha, z_pos in specs:
        bpy.ops.mesh.primitive_cone_add(
            vertices=48,
            radius1=r_bot,
            radius2=r_top,
            depth=depth,
            end_fill_type='NOTHING',
            location=(0.0, 0.0, z_pos),
        )
        pobj = bpy.context.active_object
        pobj.name = pname
        bpy.ops.object.shade_smooth()
        pobj.visible_shadow = False
        pobj.parent = rig

        mp = bpy.data.materials.new("M_" + pname)
        mp.use_nodes = True
        nt = mp.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = col
        em.inputs["Strength"].default_value = em_str

        # Soft Fresnel center-weighted falloff * vertical nozzle-to-tip fade
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.42
        inv_f = nt.nodes.new("ShaderNodeMath")
        inv_f.operation = 'SUBTRACT'
        inv_f.inputs[0].default_value = 1.0
        nt.links.new(lw.outputs["Facing"], inv_f.inputs[1])
        fpow = nt.nodes.new("ShaderNodeMath")
        fpow.operation = 'POWER'
        fpow.inputs[1].default_value = 2.0
        nt.links.new(inv_f.outputs["Value"], fpow.inputs[0])

        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        zfade = nt.nodes.new("ShaderNodeMapRange")
        zfade.interpolation_type = 'SMOOTHSTEP'
        zfade.inputs["From Min"].default_value = 0.14
        zfade.inputs["From Max"].default_value = 0.90
        nt.links.new(sep.outputs["Z"], zfade.inputs["Value"])

        m1 = nt.nodes.new("ShaderNodeMath")
        m1.operation = 'MULTIPLY'
        nt.links.new(fpow.outputs["Value"], m1.inputs[0])
        nt.links.new(zfade.outputs["Result"], m1.inputs[1])

        m_alpha = nt.nodes.new("ShaderNodeMath")
        m_alpha.operation = 'MULTIPLY'
        m_alpha.inputs[1].default_value = max_alpha
        nt.links.new(m1.outputs["Value"], m_alpha.inputs[0])

        mix_s = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(m_alpha.outputs["Value"], mix_s.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mix_s.inputs[1])
        nt.links.new(em.outputs["Emission"], mix_s.inputs[2])
        nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
        pobj.data.materials.append(mp)
        plume_objs.append(pobj)

    # Tightly localized neutral-warm plume wash directly beneath nozzle (zero muddy brown shadow spill)
    pl_data = bpy.data.lights.new("PlumeBounce", type='SPOT')
    pl_data.energy = 150.0
    pl_data.color = (1.0, 0.94, 0.85)
    pl_data.shadow_soft_size = 0.40
    pl_data.spot_size = math.radians(64.0)
    pl_data.spot_blend = 0.78
    if hasattr(pl_data, "use_custom_distance"):
        pl_data.use_custom_distance = True
        pl_data.cutoff_distance = 4.2
    pl_obj = bpy.data.objects.new("PlumeBounce", pl_data)
    scene.collection.objects.link(pl_obj)
    pl_obj.location = (0.0, 0.0, -0.35)
    pl_obj.rotation_euler = (0.0, 0.0, 0.0)
    pl_obj.parent = rig
    return plume_objs


def add_radial_ground_dust_sheet(scene, center_z, altitude_keyframes):
    # Subtle radial ground dust sheet fading in below altitude 2.5u
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=6.4, fill_type='TRIFAN', location=(0.0, 0.0, center_z + 0.06))
    dust = bpy.context.active_object
    dust.name = "LunarGroundDustSheet"
    dust.visible_shadow = False

    md = bpy.data.materials.new("M_RadialGroundDust")
    md.use_nodes = True
    nt = md.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.64, 0.62, 0.59, 1.0)
    bs.inputs["Roughness"].default_value = 0.95
    bs.inputs["Specular IOR Level"].default_value = 0.02

    tc = nt.nodes.new("ShaderNodeTexCoord")
    rad_len = nt.nodes.new("ShaderNodeVectorMath")
    rad_len.operation = 'LENGTH'
    nt.links.new(tc.outputs["Object"], rad_len.inputs[0])

    # Donut radial profile: clear directly beneath engine, peak at r=1.8..3.8, smooth fade to 6.2
    in_r = nt.nodes.new("ShaderNodeMapRange")
    in_r.interpolation_type = 'SMOOTHSTEP'
    in_r.inputs["From Min"].default_value = 0.55
    in_r.inputs["From Max"].default_value = 2.1
    nt.links.new(rad_len.outputs["Value"], in_r.inputs["Value"])

    out_r = nt.nodes.new("ShaderNodeMapRange")
    out_r.interpolation_type = 'SMOOTHSTEP'
    out_r.inputs["From Min"].default_value = 6.2
    out_r.inputs["From Max"].default_value = 2.4
    nt.links.new(rad_len.outputs["Value"], out_r.inputs["Value"])

    ring_m = nt.nodes.new("ShaderNodeMath")
    ring_m.operation = 'MULTIPLY'
    nt.links.new(in_r.outputs["Result"], ring_m.inputs[0])
    nt.links.new(out_r.outputs["Result"], ring_m.inputs[1])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.8
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Distortion"].default_value = 0.9
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    n_m = nt.nodes.new("ShaderNodeMath")
    n_m.operation = 'MULTIPLY'
    nt.links.new(ring_m.outputs["Value"], n_m.inputs[0])
    nt.links.new(ns.outputs["Fac"], n_m.inputs[1])

    # Keyframed altitude fade factor (0.0 above 2.5u, fading up to 0.28 near touchdown)
    alt_val = nt.nodes.new("ShaderNodeValue")
    for f, alt in altitude_keyframes:
        fac = max(0.0, min(1.0, (2.5 - alt) / 2.5)) * 0.28
        alt_val.outputs[0].default_value = fac
        alt_val.outputs[0].keyframe_insert("default_value", frame=f)

    final_fac = nt.nodes.new("ShaderNodeMath")
    final_fac.operation = 'MULTIPLY'
    nt.links.new(n_m.outputs["Value"], final_fac.inputs[0])
    nt.links.new(alt_val.outputs[0], final_fac.inputs[1])

    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(final_fac.outputs["Value"], mix_s.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix_s.inputs[1])
    nt.links.new(bs.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    dust.data.materials.append(md)
    return dust


def _gaussian_blur_2d(arr, sigma=4.5):
    radius = int(math.ceil(3.0 * sigma))
    x = np.arange(-radius, radius + 1, dtype=np.float32)
    k = np.exp(-0.5 * (x / sigma) ** 2)
    k /= k.sum()
    pad_x = np.pad(arr, ((0, 0), (radius, radius)), mode='edge')
    tmp = np.apply_along_axis(lambda m: np.convolve(m, k, mode='valid'), axis=1, arr=pad_x)
    pad_y = np.pad(tmp, ((radius, radius), (0, 0)), mode='edge')
    out = np.apply_along_axis(lambda m: np.convolve(m, k, mode='valid'), axis=0, arr=pad_y)
    return out.astype(np.float32)


def build_shackleton_terrain_520(scene):
    # 520x520 mesh combining Gaussian-smoothed real NASA LOLA DEM outer walls + continuous multi-scale procedural craters
    dem = np.load(f"{ASSETS}/shackleton_real_dem_520.npy").astype(np.float32)
    # Multi-pixel Gaussian smoothing (sigma=4.5) removes all quantized DEM stair-stepping and diagonal grid steps
    dem = _gaussian_blur_2d(dem, sigma=4.5)
    ny, nx = dem.shape
    size = 58.0
    h_scale = 5.6

    xs = np.linspace(-0.5 * size, 0.5 * size, nx, dtype=np.float32)
    ys = np.linspace(-0.5 * size, 0.5 * size, ny, dtype=np.float32)
    XX, YY = np.meshgrid(xs, ys)
    RR = np.hypot(XX, YY)
    rim_blend = np.clip((RR - 3.2) / 8.5, 0.0, 1.0)
    ZZ = dem * h_scale * (0.22 + 0.78 * rim_blend)

    # Smooth C2 multi-scale procedural crater bowls with raised ejecta rims (zero piecewise edge kinks)
    rng = np.random.default_rng(77)
    craters = []
    for idx in range(64):
        ang = rng.uniform(0.0, 2.0 * math.pi)
        if idx < 36:
            dist = rng.uniform(3.4, 24.0)
            cr = float(rng.uniform(0.65, 3.8))
        else:
            dist = rng.uniform(2.6, 16.0)
            cr = float(rng.uniform(0.32, 0.95))
        if dist - cr < 2.2:
            dist = 2.2 + cr + 0.35
        cx = dist * math.cos(ang)
        cy = dist * math.sin(ang)
        depth = cr * float(rng.uniform(0.16, 0.26))
        craters.append((cx, cy, cr, depth))

    for cx, cy, cr, depth in craters:
        d = np.hypot(XX - cx, YY - cy) / cr
        bowl = -depth * np.exp(-2.25 * (d ** 2))
        rim = depth * 0.24 * np.exp(-((d - 1.08) / 0.25) ** 2)
        ZZ = ZZ + bowl + rim

    # Continuous multi-octave terrain micro-undulation for natural lunar slopes
    ZZ = ZZ + (
        0.040 * np.sin(XX * 0.85 + 0.4) * np.cos(YY * 0.78 - 0.3)
        + 0.022 * np.sin(XX * 1.9 - YY * 1.4)
    ) * np.clip(RR / 3.0, 0.2, 1.0)

    mesh = bpy.data.meshes.new("Shackleton_DEM_520")
    obj = bpy.data.objects.new("Shackleton_DEM_520", mesh)
    scene.collection.objects.link(obj)

    verts = np.column_stack((XX.ravel(), YY.ravel(), ZZ.ravel())).tolist()
    idx_grid = np.arange(ny * nx, dtype=np.int32).reshape(ny, nx)
    a = idx_grid[:-1, :-1].ravel()
    b = idx_grid[:-1, 1:].ravel()
    c = idx_grid[1:, 1:].ravel()
    d = idx_grid[1:, :-1].ravel()
    faces = np.column_stack((a, b, c, d)).tolist()

    mesh.from_pydata(verts, [], faces)
    mesh.update()
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()
    fix_terminator(obj, 0.22)
    center_z = float(ZZ[ny // 2, nx // 2])

    # Crisp lunar regolith shader with sharp micro-crater bump
    m_reg = bpy.data.materials.new("M_LunarRegolith_520")
    m_reg.use_nodes = True
    nt = m_reg.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.94
    bs.inputs["Specular IOR Level"].default_value = 0.035

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 24.0
    n1.inputs["Detail"].default_value = 14.0
    n1.inputs["Roughness"].default_value = 0.68
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 110.0
    n2.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 14.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    pit = nt.nodes.new("ShaderNodeMapRange")
    pit.interpolation_type = 'SMOOTHSTEP'
    pit.inputs["From Min"].default_value = 0.0
    pit.inputs["From Max"].default_value = 0.28
    pit.inputs["To Min"].default_value = 0.0
    pit.inputs["To Max"].default_value = 1.0
    nt.links.new(vor.outputs["Distance"], pit.inputs["Value"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.20
    cr.color_ramp.elements[0].color = (0.08, 0.085, 0.092, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (0.62, 0.63, 0.64, 1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"])

    lroc_path = f"{ASSETS}/lroc_color_8k.tif"
    if os.path.exists(lroc_path):
        lroc_map = nt.nodes.new("ShaderNodeMapping")
        lroc_map.inputs["Scale"].default_value = (0.022, 0.022, 0.022)
        nt.links.new(tc.outputs["Object"], lroc_map.inputs["Vector"])
        lroc_tex = nt.nodes.new("ShaderNodeTexImage")
        lroc_tex.image = bpy.data.images.load(lroc_path, check_existing=True)
        lroc_tex.extension = 'REPEAT'
        nt.links.new(lroc_map.outputs["Vector"], lroc_tex.inputs["Vector"])
        lroc_mix = nt.nodes.new("ShaderNodeMix")
        lroc_mix.data_type = 'RGBA'
        lroc_mix.blend_type = 'MULTIPLY'
        lroc_mix.inputs["Factor"].default_value = 0.72
        nt.links.new(cr.outputs["Color"], lroc_mix.inputs[6])
        nt.links.new(lroc_tex.outputs["Color"], lroc_mix.inputs[7])
        nt.links.new(lroc_mix.outputs[2], bs.inputs["Base Color"])
    else:
        nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])

    vor2 = nt.nodes.new("ShaderNodeTexVoronoi")
    vor2.inputs["Scale"].default_value = 46.0
    nt.links.new(tc.outputs["Object"], vor2.inputs["Vector"])
    pit2 = nt.nodes.new("ShaderNodeMapRange")
    pit2.interpolation_type = 'SMOOTHSTEP'
    pit2.inputs["From Min"].default_value = 0.0
    pit2.inputs["From Max"].default_value = 0.24
    pit2.inputs["To Min"].default_value = 0.0
    pit2.inputs["To Max"].default_value = 1.0
    nt.links.new(vor2.outputs["Distance"], pit2.inputs["Value"])

    h1 = nt.nodes.new("ShaderNodeMath")
    h1.operation = 'MULTIPLY_ADD'
    h1.inputs[1].default_value = 0.45
    nt.links.new(n2.outputs["Fac"], h1.inputs[0])
    nt.links.new(n1.outputs["Fac"], h1.inputs[2])

    h2 = nt.nodes.new("ShaderNodeMath")
    h2.operation = 'MULTIPLY_ADD'
    h2.inputs[1].default_value = 0.58
    nt.links.new(pit.outputs["Result"], h2.inputs[0])
    nt.links.new(h1.outputs["Value"], h2.inputs[2])

    h3 = nt.nodes.new("ShaderNodeMath")
    h3.operation = 'MULTIPLY_ADD'
    h3.inputs[1].default_value = 0.35
    nt.links.new(pit2.outputs["Result"], h3.inputs[0])
    nt.links.new(h2.outputs["Value"], h3.inputs[2])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.80
    bp.inputs["Distance"].default_value = 0.07
    nt.links.new(h3.outputs["Value"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    obj.data.materials.append(m_reg)

    # 45 high-detail displaced angular boulders in one fast merged mesh
    b_mesh = bpy.data.meshes.new("LunarAngularBoulders_45")
    b_obj = bpy.data.objects.new("LunarAngularBoulders_45", b_mesh)
    scene.collection.objects.link(b_obj)
    bbm = bmesh.new()

    brng = np.random.default_rng(109)
    for b_idx in range(45):
        ang = brng.uniform(0.0, 2.0 * math.pi)
        # Keep 12 hero angular boulders in 2.6..6.5u range for crisp close-up silhouettes
        rad = brng.uniform(2.6, 6.5) if b_idx < 12 else brng.uniform(6.5, 19.5)
        rx = rad * math.cos(ang)
        ry = rad * math.sin(ang)
        gi = min(nx - 1, max(0, int((rx / size + 0.5) * (nx - 1))))
        gj = min(ny - 1, max(0, int((ry / size + 0.5) * (ny - 1))))
        rz = float(ZZ[gj, gi])
        brad = float(brng.uniform(0.14, 0.38) if b_idx < 12 else brng.uniform(0.24, 0.82))

        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=3, radius=brad)
        # Displace vertices into sharp faceted angular lunar rocks
        p1 = brng.uniform(0, 6.28, 3)
        p2 = brng.uniform(0, 6.28, 3)
        sx, sy, sz = brng.uniform(0.75, 1.45), brng.uniform(0.70, 1.35), brng.uniform(0.45, 0.90)
        rot_m = Euler((brng.uniform(0, 6.28), brng.uniform(0, 6.28), brng.uniform(0, 6.28)), 'XYZ').to_matrix()
        for v in tmp.verts:
            d_n = v.co.normalized()
            disp = (
                1.0
                + 0.24 * math.sin(d_n.x * 3.1 + p1[0]) * math.cos(d_n.y * 2.9 + p1[1])
                + 0.14 * math.cos(d_n.z * 5.2 + p2[2]) * math.sin((d_n.x + d_n.y) * 4.3 + p2[0])
            )
            v.co = Vector((v.co.x * sx * disp, v.co.y * sy * disp, v.co.z * sz * disp))
            v.co = rot_m @ v.co + Vector((rx, ry, rz + brad * 0.26))
        v_map = {}
        for v in tmp.verts:
            v_map[v.index] = bbm.verts.new(v.co)
        for f in tmp.faces:
            try:
                bbm.faces.new([v_map[v.index] for v in f.verts])
            except ValueError:
                pass
        tmp.free()

    bbm.to_mesh(b_mesh)
    bbm.free()
    b_obj.data.materials.append(m_reg)
    return obj, center_z


# ==============================================================================
# SHOT 6: Lun_04A_DescentWide (120f = 5.00s)
# Banked (17 deg -> 3 deg) powered descent across crisp 520x520 Shackleton regolith
# under harsh 7.5-deg grazing sunlight (long crisp black shadows).
# ==============================================================================
def build_shot6_lunar_descent_wide(mode):
    scene = setup_cycles_gpu(
        samples=112 if mode != "videos" else 32,
        glare_thresh=0.98,
        glare_mix=-0.66,
        exposure=0.10,
    )
    add_starfield_world(scene, strength=0.38)

    _, center_z = build_shackleton_terrain_520(scene)
    rig = import_and_qa_nasa_lander(scene, write_qa_report=True)
    add_three_layer_thruster_plume(scene, rig)

    # Banked (17 deg -> 3 deg) powered descent
    z_start = center_z + 5.6
    z_mid = center_z + 2.4
    z_end = center_z + 0.65

    rig.location = (-3.4, 1.6, z_start)
    rig.rotation_euler = (math.radians(8.0), math.radians(15.0), math.radians(-18.0))
    rig.keyframe_insert("location", frame=1)
    rig.keyframe_insert("rotation_euler", frame=1)

    rig.location = (-1.4, 0.7, z_mid)
    rig.rotation_euler = (math.radians(4.5), math.radians(8.5), math.radians(-14.0))
    rig.keyframe_insert("location", frame=64)
    rig.keyframe_insert("rotation_euler", frame=64)

    rig.location = (0.0, 0.0, z_end)
    rig.rotation_euler = (math.radians(1.5), math.radians(2.6), math.radians(-10.0))
    rig.keyframe_insert("location", frame=120)
    rig.keyframe_insert("rotation_euler", frame=120)
    set_bezier(rig)

    add_radial_ground_dust_sheet(
        scene,
        center_z,
        [(1, 5.6), (54, 2.7), (64, 2.4), (92, 1.3), (120, 0.65)],
    )

    # Grazing 14.5-deg lunar sunlight clearing crater rim for sunlit floor & crisp long shadows
    el_rad = math.radians(14.5)
    az_rad = math.radians(-35.0)
    sun_dir = Vector((math.cos(el_rad) * math.cos(az_rad), math.cos(el_rad) * math.sin(az_rad), math.sin(el_rad))).normalized()
    aim_sun(scene, "Sun_LunarWide", sun_dir, energy=7.2, color=(1.0, 0.98, 0.95), angle_deg=0.53)

    cam, tgt = make_cam(scene, "Cam_Lun04A", (-12.4, -15.2, center_z + 5.4), (-1.4, 0.6, z_start + 1.6), lens=36.0)
    cam.location = (-12.4, -15.2, center_z + 5.4)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-6.8, -13.6, center_z + 3.4)
    cam.keyframe_insert("location", frame=120)
    set_bezier(cam)

    tgt.location = (-2.8, 1.2, z_start + 1.5)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (-1.2, 0.5, z_mid + 1.6)
    tgt.keyframe_insert("location", frame=64)
    tgt.location = (0.0, 0.0, z_end + 1.7)
    tgt.keyframe_insert("location", frame=120)
    set_bezier(tgt)

    render_output(scene, "Lun_04A_DescentWide", hero_frame=68, f_start=1, f_end=120, mode=mode)


# ==============================================================================
# SHOT 7: Lun_04B_FootpadMacro (96f = 4.00s)
# Low-angle close-up camera right beside the crinkled gold Kapton descent stage
# and landing footpad settling onto sunlit crater dust.
# ==============================================================================
def build_shot7_lunar_footpad_macro(mode):
    scene = setup_cycles_gpu(
        samples=112 if mode != "videos" else 32,
        glare_thresh=0.98,
        glare_mix=-0.66,
        exposure=0.10,
    )
    add_starfield_world(scene, strength=0.35)

    _, center_z = build_shackleton_terrain_520(scene)
    qa_missing = not os.path.exists(os.path.join(OUT_STILLS, "qa_lander_report.json"))
    rig = import_and_qa_nasa_lander(scene, write_qa_report=qa_missing)
    add_three_layer_thruster_plume(scene, rig)

    # Final touchdown settling onto sunlit crater dust
    rig.location = (0.0, 0.0, center_z + 1.30)
    rig.rotation_euler = (math.radians(1.5), math.radians(2.6), math.radians(-10.0))
    rig.keyframe_insert("location", frame=1)
    rig.keyframe_insert("rotation_euler", frame=1)

    rig.location = (0.0, 0.0, center_z + 0.03)
    rig.rotation_euler = (0.0, 0.0, math.radians(-8.0))
    rig.keyframe_insert("location", frame=96)
    rig.keyframe_insert("rotation_euler", frame=96)
    set_bezier(rig)

    add_radial_ground_dust_sheet(
        scene,
        center_z,
        [(1, 1.30), (48, 0.55), (72, 0.15), (96, 0.03)],
    )

    # Sunlit 19.5-deg lunar raking light clearing crater rim across gold Kapton, footpad & dust
    el_rad = math.radians(19.5)
    az_rad = math.radians(-42.0)
    sun_dir = Vector((math.cos(el_rad) * math.cos(az_rad), math.cos(el_rad) * math.sin(az_rad), math.sin(el_rad))).normalized()
    aim_sun(scene, "Sun_LunarMacro", sun_dir, energy=7.5, color=(1.0, 0.98, 0.95), angle_deg=0.53)

    # Subtle neutral lunar regolith bounce fill so underside of gold Kapton & footpad reads cleanly
    b_data = bpy.data.lights.new("LunarRegolithBounce", type='AREA')
    b_data.energy = 38.0
    b_data.size = 10.0
    b_data.color = (0.95, 0.96, 0.98)
    b_obj = bpy.data.objects.new("LunarRegolithBounce", b_data)
    scene.collection.objects.link(b_obj)
    b_loc = Vector((-1.0, -3.2, center_z + 0.08))
    b_obj.location = b_loc
    b_dir = (Vector((0.0, 0.0, center_z + 1.4)) - b_loc).normalized()
    b_obj.rotation_euler = b_dir.to_track_quat('-Z', 'Y').to_euler()

    # Low-angle macro close-up framing sunlit crinkled gold Kapton descent stage, leg & footpad touchdown
    cam, tgt = make_cam(
        scene,
        "Cam_Lun04B",
        (-2.6, -5.8, center_z + 1.45),
        (0.45, -0.55, center_z + 1.15),
        lens=44.0,
        dof_fstop=4.0,
        dof_dist=5.4,
    )
    cam.location = (-2.6, -5.8, center_z + 1.45)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-2.1, -5.1, center_z + 1.05)
    cam.keyframe_insert("location", frame=96)
    set_bezier(cam)

    tgt.location = (0.45, -0.55, center_z + 1.15)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (0.45, -0.55, center_z + 0.65)
    tgt.keyframe_insert("location", frame=96)
    set_bezier(tgt)

    render_output(scene, "Lun_04B_FootpadMacro", hero_frame=68, f_start=1, f_end=96, mode=mode)


print(f"=== DIZZY COSMOS CINEMA PLANET & LANDER MASTER RIG v3 (MODE={MODE}, ONLY={ONLY_RAW or 'ALL'}) ===", flush=True)
SHOT_BUILDERS = [
    ("Jup_01_EclipseReveal", build_shot1_jup_eclipse),
    ("Jup_02_TerminatorDrift", build_shot2_jup_terminator),
    ("Jup_03_GRS_MoonTransit", build_shot3_jup_grs_transit),
    ("Jup_04_BacklitRingDust", build_shot4_jup_ring_dust),
    ("Eur_05_AlabasterIceFlyby", build_shot5_europa_flyby),
    ("Lun_04A_DescentWide", build_shot6_lunar_descent_wide),
    ("Lun_04B_FootpadMacro", build_shot7_lunar_footpad_macro),
]
ran_count = 0
for shot_slug, shot_fn in SHOT_BUILDERS:
    if should_run_shot(shot_slug):
        shot_fn(MODE)
        ran_count += 1
print(f"=== COMPLETE ({ran_count}/{len(SHOT_BUILDERS)} SHOTS RENDERED) ===", flush=True)
'''

with open(bpy_path, "w", encoding="utf-8") as f:
    f.write(bpy_src)

sub_env = os.environ.copy()
sub_env["DC_ASSETS_DIR"] = ASSETS
sub_env["DC_CINEMA_OUT"] = OUT_ROOT

cmd = [BLENDER_BIN, "-b", "-P", bpy_path, "--", MODE]
print(">>> Launching Blender Cycles:", " ".join(cmd), flush=True)
subprocess.run(cmd, check=True, env=sub_env)

# 5. Zip outputs for download
if MODE != "videos":
    with zipfile.ZipFile(ZIP_STILLS, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fn in sorted(os.listdir(OUT_STILLS)):
            full = os.path.join(OUT_STILLS, fn)
            if os.path.isfile(full):
                zf.write(full, arcname=fn)
    print(f">>> ZIPPED STILLS: {ZIP_STILLS} ({os.path.getsize(ZIP_STILLS):,} bytes)", flush=True)
else:
    with zipfile.ZipFile(ZIP_VIDEOS, "w", compression=zipfile.ZIP_STORED) as zf:
        for fn in sorted(os.listdir(OUT_VIDEOS)):
            full = os.path.join(OUT_VIDEOS, fn)
            if os.path.isfile(full):
                zf.write(full, arcname=fn)
    print(f">>> ZIPPED VIDEOS: {ZIP_VIDEOS} ({os.path.getsize(ZIP_VIDEOS):,} bytes)", flush=True)
