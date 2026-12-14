"""
Dizzy Cosmos Master Blender 4.3.2 Cycles Cinema Planet & Lander Rig (Colab Pro+ L4 OPTIX).
Usage:
  python3 cinema_planet_master_rig.py stills   # Picture-First 1080p still gate (4 hero stills, ~45s on L4)
  python3 cinema_planet_master_rig.py videos   # Full 4-shot 1080p24 cinema clips (~3-5 min on L4)

4 Hero Cinema Shots:
  1. Jup_01_EclipseReveal             (216f = 9.00s @ 24fps): Vivid 14K Juno Jupiter emerging from pure black via animated 0.53-deg eclipse sun + sunlit Rayleigh limb + sweeping orbital arc
  2. Jup_02_GRS_MoonTransit           (216f = 9.00s @ 24fps): 3/4 orbital sweep over Great Red Spot + Europa casting a real raytraced eclipse shadow across Jupiter's cloud tops + gossamer ring dust
  3. Eur_03_FracturedIceFlyby         (216f = 9.00s @ 24fps): Low-altitude flyby over glistening 4K Galileo Europa ice crust with giant sunlit Jupiter crescent looming on horizon
  4. Lun_04_TallLanderCraterTouchdown (168f = 7.00s @ 24fps): Real 20m/px NASA LOLA Shackleton crater rim + tall gold-Kapton 3D lunar lander descending with blue-violet methalox thruster plume
"""
import os
import re
import shutil
import subprocess
import sys
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
MODE = sys.argv[1] if len(sys.argv) > 1 else "stills"
WORK = "/content/blender_work"
ASSETS = f"{WORK}/assets"
BLENDER_BIN = "/content/blender-4.3.2-linux-x64/blender"
OUT_ROOT = os.environ.get("DC_CINEMA_OUT", "/content/cinema_v2_out")
OUT_STILLS = f"{OUT_ROOT}/stills"
OUT_VIDEOS = f"{OUT_ROOT}/videos"
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(OUT_STILLS, exist_ok=True)
os.makedirs(OUT_VIDEOS, exist_ok=True)

# 1. Ensure Blender 4.3.2 is installed on Colab VM
if not os.path.exists(BLENDER_BIN):
    print(">>> Installing Blender 4.3.2 Linux x64 ...")
    tb = "/content/blender-4.3.2-linux-x64.tar.xz"
    subprocess.run(
        ["curl", "-s", "-L", "-o", tb, "https://download.blender.org/release/Blender4.3/blender-4.3.2-linux-x64.tar.xz"],
        check=True,
    )
    subprocess.run(["tar", "-xf", tb, "-C", "/content"], check=True)
    os.remove(tb)

# 2. Pull verified NASA / 14K Juno / 4K Europa / 20m LOLA DEM assets if missing
DOWNLOADS = [
    ("jupiter_14k_cassini_juno.jpg", "https://upload.wikimedia.org/wikipedia/commons/6/6b/Jupiter_map_by_Askaniy.jpg"),
    ("europa_color_4k.jpg", "https://raw.githubusercontent.com/goldisgold1/yt-animation-factory/niche/dizzy-cosmos/studio/public/spacerace_assets/textures/europa_color_4k.jpg"),
    ("lroc_color_8k.tif", "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_8k.tif"),
    ("ldem_85s_20m.jp2", "https://pds-geosciences.wustl.edu/lro/lro-l-lola-3-rdr-v1/lrolol_1xxx/data/lola_gdr/polar/jp2/ldem_85s_20m.jp2"),
]
for fn, url in DOWNLOADS:
    dst = f"{ASSETS}/{fn}"
    if not os.path.exists(dst) or os.path.getsize(dst) < 80000:
        print(f">>> Downloading {fn} ...")
        subprocess.run(["curl", "-s", "-L", "-A", "DizzyCosmosResearch/1.0", "-o", dst, url], check=True)
        print(f"    Saved {fn}: {os.path.getsize(dst):,} bytes")

# 3. Ensure 400x400 Float32 Shackleton Crater real 20m/px DEM exists
dem_npy = f"{ASSETS}/shackleton_real_dem_400.npy"
if not os.path.exists(dem_npy):
    if not shutil.which("gdalinfo"):
        subprocess.run(["apt-get", "-qq", "update"], check=True)
        subprocess.run(["apt-get", "-qq", "install", "-y", "gdal-bin"], check=True)
    jp2_path = f"{ASSETS}/ldem_85s_20m.jp2"
    info = subprocess.check_output(["gdalinfo", jp2_path], text=True)
    m = re.search(r"Size is (\d+),\s*(\d+)", info)
    W, H = int(m.group(1)), int(m.group(2))
    crop = 2600
    xoff = max(0, W // 2 - crop // 2 + 80)
    yoff = max(0, H // 2 - crop // 2 - 80)
    tif_f32 = f"{ASSETS}/shackleton_crop_f32.tif"
    subprocess.run(
        [
            "gdal_translate", "-q", "-of", "GTiff", "-ot", "Float32",
            "-srcwin", str(xoff), str(yoff), str(crop), str(crop),
            "-outsize", "400", "400",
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
bpy_path = f"{WORK}/cinema_planet_master_bpy.py"
bpy_src = r'''
import bpy
import bmesh
import math
import os
import sys
import numpy as np
from mathutils import Vector

ASSETS = "/content/blender_work/assets"
OUT_ROOT = os.environ.get("DC_CINEMA_OUT", "/content/cinema_v2_out")
OUT_STILLS = f"{OUT_ROOT}/stills"
OUT_VIDEOS = f"{OUT_ROOT}/videos"
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "stills"

os.makedirs(OUT_STILLS, exist_ok=True)
os.makedirs(OUT_VIDEOS, exist_ok=True)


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


def add_cinema_compositor(scene, glare_thresh=1.05, glare_mix=-0.68, glare_size=7, fast_video=False):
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
    cb = ct.nodes.new("CompositorNodeColorBalance")
    cb.correction_method = 'OFFSET_POWER_SLOPE'
    cb.offset = (0.0, 0.0, 0.0)
    cb.power = (1.02, 1.01, 1.00)
    cb.slope = (1.04, 1.02, 1.00)
    comp = ct.nodes.new("CompositorNodeComposite")
    ct.links.new(rl.outputs["Image"], gl.inputs["Image"])
    ct.links.new(gl.outputs["Image"], cb.inputs["Image"])
    ct.links.new(cb.outputs["Image"], comp.inputs["Image"])


def setup_cycles_gpu(samples=112, res_x=1920, res_y=1080, motion_blur=True, glare_thresh=1.05, glare_mix=-0.68):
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
    scene.cycles.transparent_max_bounces = 12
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
    scene.view_settings.exposure = 0.0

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


def add_starfield_world(scene, strength=0.75):
    wn = scene.world.node_tree
    bg = wn.nodes.get("Background")
    tc = wn.nodes.new("ShaderNodeTexCoord")

    v1 = wn.nodes.new("ShaderNodeTexVoronoi")
    v1.inputs["Scale"].default_value = 78.0
    wn.links.new(tc.outputs["Generated"], v1.inputs["Vector"])
    r1 = wn.nodes.new("ShaderNodeMapRange")
    r1.interpolation_type = 'SMOOTHSTEP'
    r1.inputs["From Min"].default_value = 0.022
    r1.inputs["From Max"].default_value = 0.0
    wn.links.new(v1.outputs["Distance"], r1.inputs["Value"])
    sep1 = wn.nodes.new("ShaderNodeSeparateColor")
    wn.links.new(v1.outputs["Color"], sep1.inputs["Color"])
    sp1 = wn.nodes.new("ShaderNodeMapRange")
    sp1.interpolation_type = 'SMOOTHSTEP'
    sp1.inputs["From Min"].default_value = 0.74
    sp1.inputs["From Max"].default_value = 0.98
    wn.links.new(sep1.outputs["Red"], sp1.inputs["Value"])
    m1 = wn.nodes.new("ShaderNodeMath")
    m1.operation = 'MULTIPLY'
    wn.links.new(r1.outputs["Result"], m1.inputs[0])
    wn.links.new(sp1.outputs["Result"], m1.inputs[1])

    v2 = wn.nodes.new("ShaderNodeTexVoronoi")
    v2.inputs["Scale"].default_value = 185.0
    wn.links.new(tc.outputs["Generated"], v2.inputs["Vector"])
    r2 = wn.nodes.new("ShaderNodeMapRange")
    r2.interpolation_type = 'SMOOTHSTEP'
    r2.inputs["From Min"].default_value = 0.026
    r2.inputs["From Max"].default_value = 0.0
    wn.links.new(v2.outputs["Distance"], r2.inputs["Value"])
    sep2 = wn.nodes.new("ShaderNodeSeparateColor")
    wn.links.new(v2.outputs["Color"], sep2.inputs["Color"])
    sp2 = wn.nodes.new("ShaderNodeMapRange")
    sp2.interpolation_type = 'SMOOTHSTEP'
    sp2.inputs["From Min"].default_value = 0.55
    sp2.inputs["From Max"].default_value = 0.96
    wn.links.new(sep2.outputs["Blue"], sp2.inputs["Value"])
    m2 = wn.nodes.new("ShaderNodeMath")
    m2.operation = 'MULTIPLY'
    wn.links.new(r2.outputs["Result"], m2.inputs[0])
    wn.links.new(sp2.outputs["Result"], m2.inputs[1])
    m2d = wn.nodes.new("ShaderNodeMath")
    m2d.operation = 'MULTIPLY'
    m2d.inputs[1].default_value = 0.35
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


def make_cam(scene, name, loc, target_loc, lens=50.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 1500.0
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
    # Sun lamp shines along its local -Z; direction_vec points FROM planet TO sun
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


def build_cinema_jupiter_mat(name, sun_dir_keyframes):
    mj = bpy.data.materials.new(name)
    mj.use_nodes = True
    nt = mj.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.86
    bs.inputs["Specular IOR Level"].default_value = 0.025
    bs.inputs["Subsurface Weight"].default_value = 0.0

    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(f"{ASSETS}/jupiter_14k_cassini_juno.jpg")

    # Vivid enhanced-color JunoCam grade: bright ivory zones, deep cobalt-slate belts, fiery terracotta GRS
    gm = nt.nodes.new("ShaderNodeGamma")
    gm.inputs["Gamma"].default_value = 1.18
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Hue"].default_value = 0.50
    hs.inputs["Saturation"].default_value = 1.24
    hs.inputs["Value"].default_value = 0.96
    bc = nt.nodes.new("ShaderNodeBrightContrast")
    bc.inputs["Bright"].default_value = 0.0
    bc.inputs["Contrast"].default_value = 0.20

    nt.links.new(ti.outputs["Color"], gm.inputs["Color"])
    nt.links.new(gm.outputs["Color"], hs.inputs["Color"])
    nt.links.new(hs.outputs["Color"], bc.inputs["Color"])

    # 2-octave zonal turbulence cloud-deck relief catching grazing sunlight
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (24.0, 80.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nturb = nt.nodes.new("ShaderNodeTexNoise")
    nturb.inputs["Scale"].default_value = 5.4
    nturb.inputs["Detail"].default_value = 12.0
    nturb.inputs["Distortion"].default_value = 2.4
    nt.links.new(mp.outputs["Vector"], nturb.inputs["Vector"])

    ov = nt.nodes.new("ShaderNodeMix")
    ov.data_type = 'RGBA'
    ov.blend_type = 'OVERLAY'
    ov.inputs["Factor"].default_value = 0.12
    nt.links.new(bc.outputs["Color"], ov.inputs[6])
    nt.links.new(nturb.outputs["Color"], ov.inputs[7])

    # Minnaert gas-giant limb darkening
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42
    ld_cr = nt.nodes.new("ShaderNodeValToRGB")
    ld_cr.color_ramp.elements[0].position = 0.0
    ld_cr.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    ld_cr.color_ramp.elements[1].position = 0.995
    ld_cr.color_ramp.elements[1].color = (0.04, 0.06, 0.11, 1.0)
    m1 = ld_cr.color_ramp.elements.new(0.58)
    m1.color = (0.94, 0.94, 0.96, 1.0)
    m2 = ld_cr.color_ramp.elements.new(0.84)
    m2.color = (0.48, 0.52, 0.62, 1.0)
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
    tm_r.inputs["From Min"].default_value = -0.06
    tm_r.inputs["From Max"].default_value = 0.08
    nt.links.new(dt.outputs["Value"], tm_r.inputs["Value"])

    day_col = nt.nodes.new("ShaderNodeMix")
    day_col.data_type = 'RGBA'
    day_col.inputs[6].default_value = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(tm_r.outputs["Result"], day_col.inputs["Factor"])
    nt.links.new(ld_mix.outputs[2], day_col.inputs[7])
    nt.links.new(day_col.outputs[2], bs.inputs["Base Color"])

    mh = nt.nodes.new("ShaderNodeMath")
    mh.operation = 'MULTIPLY_ADD'
    mh.inputs[1].default_value = 0.25
    nt.links.new(nturb.outputs["Fac"], mh.inputs[0])
    nt.links.new(ti.outputs["Color"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.18
    bp.inputs["Distance"].default_value = 0.014
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return mj


def add_cinema_rayleigh_shell(scene, jup_obj, radius, sun_dir_keyframes, strength=0.72):
    # Whisper-soft physical atmospheric limb scatter hugging the cloud tops (ZERO detached blue ring!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=radius * 1.006, location=jup_obj.location)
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
    em.inputs["Color"].default_value = (0.44, 0.76, 1.0, 1.0)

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

    sday = nt.nodes.new("ShaderNodeMapRange")
    sday.interpolation_type = 'SMOOTHSTEP'
    sday.inputs["From Min"].default_value = 0.02
    sday.inputs["From Max"].default_value = 0.48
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
    me = bpy.data.materials.new(name)
    me.use_nodes = True
    nt = me.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Specular IOR Level"].default_value = 0.34
    bs.inputs["Subsurface Weight"].default_value = 0.05
    bs.inputs["Subsurface Scale"].default_value = 0.02

    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg")
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = 1.12
    hs.inputs["Value"].default_value = 0.94
    bc = nt.nodes.new("ShaderNodeBrightContrast")
    bc.inputs["Contrast"].default_value = 0.22
    nt.links.new(ti.outputs["Color"], hs.inputs["Color"])
    nt.links.new(hs.outputs["Color"], bc.inputs["Color"])
    nt.links.new(bc.outputs["Color"], bs.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["From Min"].default_value = 0.25
    rm.inputs["From Max"].default_value = 0.85
    rm.inputs["To Min"].default_value = 0.58
    rm.inputs["To Max"].default_value = 0.24
    nt.links.new(ti.outputs["Color"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bs.inputs["Roughness"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.18
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(ti.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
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
# Animated 0.53-deg eclipse sun sweeping 158 deg -> 78 deg + bold curved orbital sweep!
# ==============================================================================
def build_shot1_jup_eclipse(mode):
    scene = setup_cycles_gpu(samples=112 if mode != "videos" else 32, glare_thresh=1.02, glare_mix=-0.66)
    add_starfield_world(scene, strength=0.72)

    # Precompute 13 sun direction keyframes sweeping from behind-right eclipse (154 deg) to sunlit 3/4 (74 deg)
    sun_kfs = []
    for k in range(13):
        f = 1 + int(round(k * (215 / 12.0)))
        az = math.radians(154.0 - (k / 12.0) * 80.0)
        el = math.radians(10.0 + (k / 12.0) * 8.0)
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
    add_cinema_rayleigh_shell(scene, jup, 7.8, sun_kfs, strength=0.78)

    sun = aim_sun(scene, "Sun_Eclipse", sun_kfs[0][1], energy=6.2, color=(1.0, 0.97, 0.92), angle_deg=0.53)
    for f, d in sun_kfs:
        sun.rotation_euler = (-Vector(d).normalized()).to_track_quat('-Z', 'Y').to_euler()
        sun.keyframe_insert("rotation_euler", frame=f)
    set_bezier(sun)

    jup.rotation_euler = (math.radians(-8), math.radians(4), math.radians(-26))
    jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (math.radians(-8), math.radians(4), math.radians(-8))
    jup.keyframe_insert("rotation_euler", frame=216)
    set_bezier(jup)

    # Majestic medium-wide sweeping orbital arc framing Jupiter with generous dark cosmic negative space
    cam, tgt = make_cam(scene, "Cam_Jup01", (-11.0, -27.5, -1.8), (1.0, 0.0, 0.2), lens=38.0)
    cam.location = (-11.0, -27.5, -1.8)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-2.2, -24.5, 0.0)
    cam.keyframe_insert("location", frame=108)
    cam.location = (6.2, -21.2, 1.4)
    cam.keyframe_insert("location", frame=216)
    set_bezier(cam)

    tgt.location = (1.2, 0.0, 0.2)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (0.0, 0.0, -0.2)
    tgt.keyframe_insert("location", frame=216)
    set_bezier(tgt)

    render_output(scene, "Jup_01_EclipseReveal", hero_frame=116, f_start=1, f_end=216, mode=mode)


# ==============================================================================
# SHOT 2: Jup_02_GRS_MoonTransit (216f = 9.00s)
# Medium-wide 3/4 orbital sweep showing Jupiter's curved sunlit globe + GRS + Europa + real raytraced eclipse shadow!
# ==============================================================================
def build_shot2_jup_grs_transit(mode):
    scene = setup_cycles_gpu(samples=112 if mode != "videos" else 32, glare_thresh=1.05, glare_mix=-0.68)
    add_starfield_world(scene, strength=0.72)

    sun_dir = Vector((16.0, -11.0, 5.5)).normalized()
    sun_kfs = [(1, tuple(sun_dir)), (216, tuple(sun_dir))]

    bpy.ops.mesh.primitive_uv_sphere_add(segments=240, ring_count=160, radius=7.8, location=(0.0, 0.0, 0.0))
    jup = bpy.context.active_object
    jup.name = "Jupiter_GRS"
    bpy.ops.object.shade_smooth()
    fix_terminator(jup, 0.12)
    jup.data.materials.append(build_cinema_jupiter_mat("M_Jup_GRS", sun_kfs))
    add_cinema_rayleigh_shell(scene, jup, 7.8, sun_kfs, strength=0.72)

    # Gossamer sunlit Jovian dust ring plane
    bpy.ops.mesh.primitive_circle_add(vertices=180, radius=13.5, fill_type='NOTHING', location=(0.0, 0.0, 0.0))
    ring_obj = bpy.context.active_object
    ring_obj.name = "Jupiter_GossamerRing"
    bm = bmesh.new()
    bm.from_mesh(ring_obj.data)
    bmesh.ops.extrude_edge_only(bm, edges=bm.edges[:])
    new_verts = [v for v in bm.verts if v.co.length > 0.1][180:]
    for v in new_verts:
        v.co *= 0.76
    bm.to_mesh(ring_obj.data)
    bm.free()
    ring_obj.rotation_euler = (math.radians(8.0), math.radians(-5.0), 0.0)
    ring_obj.visible_shadow = False
    mr = bpy.data.materials.new("M_GossamerRing")
    mr.use_nodes = True
    rnt = mr.node_tree
    rnt.nodes.clear()
    rout = rnt.nodes.new("ShaderNodeOutputMaterial")
    rtr = rnt.nodes.new("ShaderNodeBsdfTransparent")
    rem = rnt.nodes.new("ShaderNodeEmission")
    rem.inputs["Color"].default_value = (0.78, 0.86, 0.98, 1.0)
    rem.inputs["Strength"].default_value = 0.045
    radd = rnt.nodes.new("ShaderNodeAddShader")
    rnt.links.new(rtr.outputs["BSDF"], radd.inputs[0])
    rnt.links.new(rem.outputs["Emission"], radd.inputs[1])
    rnt.links.new(radd.outputs["Shader"], rout.inputs["Surface"])
    ring_obj.data.materials.append(mr)

    # Europa orbiting visibly in foreground AND casting a crisp raytraced solar eclipse shadow onto Jupiter's cloud bands!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=100, radius=0.62, location=(4.2, -9.8, 1.35))
    eur = bpy.context.active_object
    eur.name = "Europa_Transit"
    bpy.ops.object.shade_smooth()
    eur.visible_shadow = True
    fix_terminator(eur, 0.10)
    eur.data.materials.append(build_europa_mat("M_Europa_Transit"))

    eur.location = (6.2, -9.2, 1.85)
    eur.keyframe_insert("location", frame=1)
    eur.location = (2.2, -10.4, 0.75)
    eur.keyframe_insert("location", frame=216)
    set_bezier(eur)

    aim_sun(scene, "Sun_GRS", sun_dir, energy=6.0, color=(1.0, 0.97, 0.92), angle_deg=0.53)

    jup.rotation_euler = (math.radians(-10), 0, math.radians(-28))
    jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (math.radians(-10), 0, math.radians(-14))
    jup.keyframe_insert("rotation_euler", frame=216)
    set_bezier(jup)

    # Medium-wide cinema planetary shot (lens 42mm, y=-24.5..-21.5) framing full curved Jupiter + GRS + Europa + shadow!
    cam, tgt = make_cam(scene, "Cam_Jup02", (-9.2, -24.8, -2.4), (0.6, 0.0, -0.2), lens=42.0)
    cam.location = (-9.2, -24.8, -2.4)
    cam.keyframe_insert("location", frame=1)
    cam.location = (3.8, -21.8, -0.4)
    cam.keyframe_insert("location", frame=216)
    set_bezier(cam)

    tgt.location = (0.4, 0.0, -0.4)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (1.0, 0.0, 0.2)
    tgt.keyframe_insert("location", frame=216)
    set_bezier(tgt)

    render_output(scene, "Jup_02_GRS_MoonTransit", hero_frame=108, f_start=1, f_end=216, mode=mode)


# ==============================================================================
# SHOT 3: Eur_03_FracturedIceFlyby (216f = 9.00s)
# Sweeping low-orbit flyby over glistening Europa equatorial lineae (zero pole UV pinch!) with giant Jupiter looming!
# ==============================================================================
def build_shot3_europa_flyby(mode):
    scene = setup_cycles_gpu(samples=112 if mode != "videos" else 32, glare_thresh=1.05, glare_mix=-0.68)
    add_starfield_world(scene, strength=0.75)

    sun_dir = Vector((18.0, 6.0, 7.0)).normalized()
    sun_kfs = [(1, tuple(sun_dir)), (216, tuple(sun_dir))]

    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=150, radius=4.2, location=(0.0, 0.0, -3.4))
    eur = bpy.context.active_object
    eur.name = "Europa_CloseFlyby"
    bpy.ops.object.shade_smooth()
    fix_terminator(eur, 0.12)
    eur.data.materials.append(build_europa_mat("M_Europa_Close"))

    # Tilt Europa 82 deg so camera flies over crisp equatorial fractured ice bands (eliminating north-pole UV stretch!)
    eur.rotation_euler = (math.radians(82), math.radians(-8), math.radians(-18))
    eur.keyframe_insert("rotation_euler", frame=1)
    eur.rotation_euler = (math.radians(82), math.radians(-8), math.radians(-2))
    eur.keyframe_insert("rotation_euler", frame=216)
    set_bezier(eur)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=140, radius=14.0, location=(-13.5, 29.0, 9.5))
    jup = bpy.context.active_object
    jup.name = "Jupiter_Horizon"
    bpy.ops.object.shade_smooth()
    fix_terminator(jup, 0.12)
    jup.data.materials.append(build_cinema_jupiter_mat("M_Jup_Horizon", sun_kfs))
    add_cinema_rayleigh_shell(scene, jup, 14.0, sun_kfs, strength=0.72)

    aim_sun(scene, "Sun_Europa", sun_dir, energy=5.8, color=(1.0, 0.97, 0.93), angle_deg=0.53)

    cam, tgt = make_cam(scene, "Cam_Eur03", (4.6, -6.4, 2.25), (-1.2, 2.0, 0.55), lens=42.0)
    cam.location = (4.6, -6.4, 2.25)
    cam.keyframe_insert("location", frame=1)
    cam.location = (1.2, -5.2, 1.95)
    cam.keyframe_insert("location", frame=216)
    set_bezier(cam)

    tgt.location = (-1.2, 2.0, 0.55)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (-2.6, 4.0, 1.35)
    tgt.keyframe_insert("location", frame=216)
    set_bezier(tgt)

    render_output(scene, "Eur_03_FracturedIceFlyby", hero_frame=108, f_start=1, f_end=216, mode=mode)


# ==============================================================================
# SHOT 4: Lun_04_TallLanderCraterTouchdown (168f = 7.00s)
# Real 20m/px NASA LOLA Shackleton Crater terrain + properly jointed 3D Tall Gold-Kapton Lander descending with methalox plume!
# ==============================================================================
def build_shot4_lunar_lander(mode):
    scene = setup_cycles_gpu(samples=112 if mode != "videos" else 32, glare_thresh=0.95, glare_mix=-0.62)
    add_starfield_world(scene, strength=0.45)

    # 1. Real 20m/px Shackleton DEM Terrain Mesh (mild Gaussian smoothing to eliminate DEM scanline banding)
    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy")
    dem = 0.5 * dem + 0.125 * (np.roll(dem, 1, 0) + np.roll(dem, -1, 0) + np.roll(dem, 1, 1) + np.roll(dem, -1, 1))
    ny, nx = dem.shape
    size = 56.0
    h_scale = 5.4
    mesh = bpy.data.meshes.new("Shackleton_DEM")
    obj = bpy.data.objects.new("Shackleton_DEM", mesh)
    scene.collection.objects.link(obj)
    verts = []
    faces = []
    for j in range(ny):
        y = (j / (ny - 1) - 0.5) * size
        for i in range(nx):
            x = (i / (nx - 1) - 0.5) * size
            # Flatten a small landing bowl near (0,0) while preserving dramatic outer crater rim walls
            r_center = math.hypot(x, y)
            rim_blend = min(1.0, max(0.0, (r_center - 3.0) / 8.0))
            z = float(dem[j, i]) * h_scale * (0.25 + 0.75 * rim_blend)
            verts.append((x, y, z))
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            faces.append((a, a + 1, a + nx + 1, a + nx))
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()
    center_z = float(dem[ny // 2, nx // 2]) * h_scale * 0.25

    # Regolith material with harsh micro-grit bump
    m_reg = bpy.data.materials.new("M_LunarRegolith")
    m_reg.use_nodes = True
    nt = m_reg.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.94
    bs.inputs["Specular IOR Level"].default_value = 0.04
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 28.0
    n1.inputs["Detail"].default_value = 14.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (0.14, 0.145, 0.155, 1.0)
    cr.color_ramp.elements[1].position = 0.80
    cr.color_ramp.elements[1].color = (0.42, 0.43, 0.44, 1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.45
    bp.inputs["Distance"].default_value = 0.08
    nt.links.new(n1.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    obj.data.materials.append(m_reg)

    # Scatter 14 angular lunar rocks around the landing zone
    rng = np.random.default_rng(42)
    for idx in range(14):
        ang = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(2.6, 11.0)
        rx, ry = rad * math.cos(ang), rad * math.sin(ang)
        gi = min(nx - 1, max(0, int((rx / size + 0.5) * (nx - 1))))
        gj = min(ny - 1, max(0, int((ry / size + 0.5) * (ny - 1))))
        rz = float(dem[gj, gi]) * h_scale * (0.25 + 0.75 * min(1.0, max(0.0, (rad - 3.0) / 8.0)))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(0.22, 0.68), location=(rx, ry, rz + 0.12))
        rk = bpy.context.active_object
        rk.scale = (rng.uniform(0.8, 1.4), rng.uniform(0.7, 1.3), rng.uniform(0.45, 0.85))
        rk.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
        rk.data.materials.append(m_reg)

    # 2. Bespoke Multi-Part 3D Tall Cylindrical Lunar Lander Parent
    lander = bpy.data.objects.new("TallLunarLander", None)
    scene.collection.objects.link(lander)

    # Materials: White Thermal Hull, Crinkled Gold Kapton Foil, Dark Titanium, Glowing Blue-Violet Methalox Plume
    m_white = bpy.data.materials.new("M_LanderWhite")
    m_white.use_nodes = True
    wbs = m_white.node_tree.nodes.get("Principled BSDF")
    wbs.inputs["Base Color"].default_value = (0.86, 0.88, 0.91, 1.0)
    wbs.inputs["Metallic"].default_value = 0.25
    wbs.inputs["Roughness"].default_value = 0.34

    m_gold = bpy.data.materials.new("M_KaptonGold")
    m_gold.use_nodes = True
    gnt = m_gold.node_tree
    gbs = gnt.nodes.get("Principled BSDF")
    gbs.inputs["Base Color"].default_value = (0.94, 0.66, 0.14, 1.0)
    gbs.inputs["Metallic"].default_value = 0.95
    gbs.inputs["Roughness"].default_value = 0.22
    gtc = gnt.nodes.new("ShaderNodeTexCoord")
    gn1 = gnt.nodes.new("ShaderNodeTexNoise")
    gn1.inputs["Scale"].default_value = 18.0
    gn1.inputs["Detail"].default_value = 10.0
    gn1.inputs["Roughness"].default_value = 0.65
    gnt.links.new(gtc.outputs["Object"], gn1.inputs["Vector"])
    gbp = gnt.nodes.new("ShaderNodeBump")
    gbp.inputs["Strength"].default_value = 0.55
    gbp.inputs["Distance"].default_value = 0.04
    gnt.links.new(gn1.outputs["Fac"], gbp.inputs["Height"])
    gnt.links.new(gbp.outputs["Normal"], gbs.inputs["Normal"])

    m_dark = bpy.data.materials.new("M_TitaniumDark")
    m_dark.use_nodes = True
    dbs = m_dark.node_tree.nodes.get("Principled BSDF")
    dbs.inputs["Base Color"].default_value = (0.10, 0.12, 0.16, 1.0)
    dbs.inputs["Metallic"].default_value = 0.82
    dbs.inputs["Roughness"].default_value = 0.38

    m_plume = bpy.data.materials.new("M_MethaloxPlume")
    m_plume.use_nodes = True
    pnt = m_plume.node_tree
    pnt.nodes.clear()
    pout = pnt.nodes.new("ShaderNodeOutputMaterial")
    ptr = pnt.nodes.new("ShaderNodeBsdfTransparent")
    pem = pnt.nodes.new("ShaderNodeEmission")
    pem.inputs["Color"].default_value = (0.48, 0.68, 1.0, 1.0)
    pem.inputs["Strength"].default_value = 14.0
    plw = pnt.nodes.new("ShaderNodeLayerWeight")
    plw.inputs["Blend"].default_value = 0.45
    pinv = pnt.nodes.new("ShaderNodeMath")
    pinv.operation = 'SUBTRACT'
    pinv.inputs[0].default_value = 1.0
    pnt.links.new(plw.outputs["Facing"], pinv.inputs[1])
    pmix = pnt.nodes.new("ShaderNodeMixShader")
    pnt.links.new(pinv.outputs["Value"], pmix.inputs["Fac"])
    pnt.links.new(ptr.outputs["BSDF"], pmix.inputs[1])
    pnt.links.new(pem.outputs["Emission"], pmix.inputs[2])
    pnt.links.new(pmix.outputs["Shader"], pout.inputs["Surface"])

    # Upper Tall White Cylinder Habitat + Nose Dome
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.92, depth=3.4, location=(0, 0, 3.25))
    hull = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    hull.data.materials.append(m_white)
    hull.parent = lander

    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=0.92, location=(0, 0, 4.95))
    nose = bpy.context.active_object
    nose.scale = (1.0, 1.0, 0.65)
    bpy.ops.object.shade_smooth()
    nose.data.materials.append(m_white)
    nose.parent = lander

    # Dark Crew Windows Band Near Top
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.935, depth=0.36, location=(0, 0, 4.25))
    win = bpy.context.active_object
    win.data.materials.append(m_dark)
    win.parent = lander

    # Lower Crinkled Gold Kapton Descent Stage
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1.12, depth=1.55, location=(0, 0, 1.10))
    gold_stage = bpy.context.active_object
    gold_stage.data.materials.append(m_gold)
    gold_stage.parent = lander

    # Descent Engine Bell Nozzle
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.46, radius2=0.22, depth=0.68, location=(0, 0, 0.08))
    nozzle = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    nozzle.data.materials.append(m_dark)
    nozzle.parent = lander

    # Glowing Blue-Violet Methalox Thruster Plume Cone
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.95, radius2=0.34, depth=2.6, location=(0, 0, -1.45))
    plume = bpy.context.active_object
    plume.visible_shadow = False
    bpy.ops.object.shade_smooth()
    plume.data.materials.append(m_plume)
    plume.parent = lander

    # 4 Properly Jointed Splayed Tubular Landing Struts + Diagonal Braces + Circular Footpads
    for leg_i in range(4):
        ang = math.radians(45 + leg_i * 90)
        cx, cy = math.cos(ang), math.sin(ang)
        p_top = Vector((cx * 1.02, cy * 1.02, 1.25))
        p_bot = Vector((cx * 1.96, cy * 1.96, -0.52))
        diff = p_bot - p_top
        mid = (p_top + p_bot) * 0.5
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.055, depth=diff.length, location=tuple(mid))
        strut = bpy.context.active_object
        strut.rotation_euler = diff.normalized().to_track_quat('Z', 'Y').to_euler()
        strut.data.materials.append(m_dark)
        strut.parent = lander

        # Lower cross-brace from base of gold stage to mid-leg
        p_br = Vector((cx * 1.02, cy * 1.02, 0.36))
        p_bm = p_top.lerp(p_bot, 0.65)
        bdiff = p_bm - p_br
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.035, depth=bdiff.length, location=tuple((p_br + p_bm) * 0.5))
        brace = bpy.context.active_object
        brace.rotation_euler = bdiff.normalized().to_track_quat('Z', 'Y').to_euler()
        brace.data.materials.append(m_dark)
        brace.parent = lander

        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.30, depth=0.08, location=tuple(p_bot))
        pad = bpy.context.active_object
        pad.data.materials.append(m_gold)
        pad.parent = lander

    # Thruster Plume Bounce Light Illuminating Crater Regolith Below Lander
    pl_data = bpy.data.lights.new("PlumeBounce", type='POINT')
    pl_data.energy = 1200.0
    pl_data.color = (0.58, 0.78, 1.0)
    pl_data.shadow_soft_size = 0.65
    pl_obj = bpy.data.objects.new("PlumeBounce", pl_data)
    scene.collection.objects.link(pl_obj)
    pl_obj.location = (0, 0, -1.2)
    pl_obj.parent = lander

    # Animate Smooth Powered Descent Into Shackleton Crater
    z_start = center_z + 6.4
    z_end = center_z + 0.95
    lander.location = (0.0, 0.0, z_start)
    lander.keyframe_insert("location", frame=1)
    lander.location = (0.0, 0.0, z_end)
    lander.keyframe_insert("location", frame=168)
    set_bezier(lander)

    # Harsh 11-deg grazing lunar sunlight (long black crater shadows!)
    sun_dir = Vector((28.0, -8.0, 5.6)).normalized()
    aim_sun(scene, "Sun_Lunar", sun_dir, energy=6.8, color=(1.0, 0.98, 0.95), angle_deg=0.53)

    # Sweeping wide cinema tracking camera framing full tall lander + plume + shadowed crater terrain
    cam, tgt = make_cam(scene, "Cam_Lun04", (-13.2, -17.5, center_z + 6.4), (0.0, 0.0, z_start + 1.8), lens=36.0)
    cam.location = (-13.2, -17.5, center_z + 6.4)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-6.2, -15.2, center_z + 4.0)
    cam.keyframe_insert("location", frame=168)
    set_bezier(cam)

    tgt.location = (0.0, 0.0, z_start + 1.8)
    tgt.keyframe_insert("location", frame=1)
    tgt.location = (0.0, 0.0, z_end + 2.2)
    tgt.keyframe_insert("location", frame=168)
    set_bezier(tgt)

    render_output(scene, "Lun_04_TallLanderCraterTouchdown", hero_frame=112, f_start=1, f_end=168, mode=mode)


print(f"=== DIZZY COSMOS CINEMA PLANET & LANDER MASTER RIG (MODE={MODE}) ===", flush=True)
build_shot1_jup_eclipse(MODE)
build_shot2_jup_grs_transit(MODE)
build_shot3_europa_flyby(MODE)
build_shot4_lunar_lander(MODE)
print("=== ALL 4 CINEMA SHOTS COMPLETE ===", flush=True)
'''

with open(bpy_path, "w", encoding="utf-8") as f:
    f.write(bpy_src)

cmd = [BLENDER_BIN, "-b", "-P", bpy_path, "--", MODE]
print(">>> Launching Blender Cycles GPU:", " ".join(cmd), flush=True)
subprocess.run(cmd, check=True)
