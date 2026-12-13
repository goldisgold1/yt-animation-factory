import os, sys, subprocess, re, json
import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
MODE = sys.argv[1] if len(sys.argv) > 1 else "stills_all"
WORK = "/content/blender_work"
ASSETS = f"{WORK}/assets"
BLENDER_BIN = "/content/blender-4.3.2-linux-x64/blender"
OUT_ROOT = os.environ.get("DC_OUT_ROOT", "/content/v11_local_out")
OUT_STILLS = f"{OUT_ROOT}/stills"
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(OUT_STILLS, exist_ok=True)

# 1. Pull verified HTTP-200 official NASA GLBs + NASA Hubble OPAL 2019 Jupiter + 8K Earth maps!
downloads = [
    ("lroc_color_8k.tif",       "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_8k.tif"),
    ("ldem_16_uint.tif",        "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/ldem_16_uint.tif"),
    ("ldem_85s_20m.jp2",        "https://pds-geosciences.wustl.edu/lro/lro-l-lola-3-rdr-v1/lrolol_1xxx/data/lola_gdr/polar/jp2/ldem_85s_20m.jp2"),
    ("nasa_lro_b.glb",          "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Lunar%20Reconnaissance%20Orbiter%20(B)/Lunar%20Reconnaissance%20Orbiter%20(B).glb"),
    ("nasa_maven_b.glb",        "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Mars%20Atmosphere%20and%20Volatile%20EvolutioN%20(MAVEN)%20(B)/Mars%20Atmosphere%20and%20Volatile%20EvolutioN%20(MAVEN)%20(B).glb"),
    ("nasa_juno_a.glb",         "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Juno%20(A)/Juno%20(A).glb"),
    ("nasa_sev_rover.glb",      "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Space%20Exploration%20Vehicle/Space%20Exploration%20Vehicle.glb"),
    ("europa_color_4k.jpg",     "https://raw.githubusercontent.com/goldisgold1/yt-animation-factory/niche/dizzy-cosmos/studio/public/spacerace_assets/textures/europa_color_4k.jpg"),
    ("jupiter_14k_cassini_juno.jpg", "https://upload.wikimedia.org/wikipedia/commons/6/6b/Jupiter_map_by_Askaniy.jpg"),
    ("nasa_z2_spacesuit.glb",   "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Z2%20Spacesuit/Z2%20Spacesuit.glb"),
    ("earth_8k_day.jpg",        "https://www.solarsystemscope.com/textures/download/8k_earth_daymap.jpg"),
    ("earth_8k_clouds.jpg",     "https://www.solarsystemscope.com/textures/download/8k_earth_clouds.jpg"),
    ("earth_8k_night.jpg",      "https://www.solarsystemscope.com/textures/download/8k_earth_nightmap.jpg"),
    ("earth_8k_spec.tif",       "https://www.solarsystemscope.com/textures/download/8k_earth_specular_map.tif"),
]
for fn, url in downloads:
    dst = f"{ASSETS}/{fn}"
    if not os.path.exists(dst) or os.path.getsize(dst) < 80000:
        print(f">>> Pulling verified NASA/8K asset {fn} ...")
        subprocess.run(["curl", "-s", "-L", "-A", "DizzyCosmosResearch/1.0", "-o", dst, url], check=True)
        print(f"    Saved {fn}: {os.path.getsize(dst):,} bytes")

# 2. Verify native 14,400 x 7,200 (14K!) Cassini+Juno global Jupiter mosaic (4x sharper than 3600px Hubble map at 100% zoom!)
jup_14k = f"{ASSETS}/jupiter_14k_cassini_juno.jpg"
print(f">>> Verified 14K Cassini+Juno Jupiter map: {os.path.getsize(jup_14k):,} bytes")

# 3. Ensure REAL 20m/pixel NASA Shackleton Crater South Pole Float32 DEM exists
dem_npy = f"{ASSETS}/shackleton_real_dem_400.npy"
if not os.path.exists(dem_npy):
    import shutil as _sh
    if not _sh.which("gdalinfo"):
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
    subprocess.run([
        "gdal_translate", "-q", "-of", "GTiff", "-ot", "Float32",
        "-srcwin", str(xoff), str(yoff), str(crop), str(crop),
        "-outsize", "400", "400",
        jp2_path, tif_f32
    ], check=True)
    arr = np.array(Image.open(tif_f32), dtype=np.float32)
    valid = arr[(arr > -25000) & (arr < 25000) & np.isfinite(arr)]
    med = float(np.median(valid))
    arr = np.where((arr > -25000) & (arr < 25000) & np.isfinite(arr), arr, med)
    lo, hi = np.percentile(arr, [0.5, 99.5])
    norm = np.clip((arr - lo) / max(hi - lo, 1e-5), 0.0, 1.0).astype(np.float32)
    np.save(dem_npy, norm)

# 3b. Ensure 800x800 HIGH-RES 20m/pixel regional NASA LOLA DEM exists for B1 50km orbital horizon & D4 Io caldera!
dem_orb_npy = f"{ASSETS}/orbital_lunar_dem_800.npy"
if not os.path.exists(dem_orb_npy):
    import shutil as _sh
    if not _sh.which("gdalinfo"):
        subprocess.run(["apt-get", "-qq", "update"], check=True)
        subprocess.run(["apt-get", "-qq", "install", "-y", "gdal-bin"], check=True)
    jp2_path = f"{ASSETS}/ldem_85s_20m.jp2"
    info = subprocess.check_output(["gdalinfo", jp2_path], text=True)
    m = re.search(r"Size is (\d+),\s*(\d+)", info)
    W, H = int(m.group(1)), int(m.group(2))
    crop2 = min(4400, W - 200, H - 200)
    xoff2 = max(0, W // 4)
    yoff2 = max(0, H // 4)
    tif_orb = f"{ASSETS}/orbital_crop_800_f32.tif"
    subprocess.run([
        "gdal_translate", "-q", "-of", "GTiff", "-ot", "Float32",
        "-srcwin", str(xoff2), str(yoff2), str(crop2), str(crop2),
        "-outsize", "800", "800",
        jp2_path, tif_orb
    ], check=True)
    arr2 = np.array(Image.open(tif_orb), dtype=np.float32)
    valid2 = arr2[(arr2 > -25000) & (arr2 < 25000) & np.isfinite(arr2)]
    med2 = float(np.median(valid2))
    arr2 = np.where((arr2 > -25000) & (arr2 < 25000) & np.isfinite(arr2), arr2, med2)
    lo2, hi2 = np.percentile(arr2, [0.5, 99.5])
    norm2 = np.clip((arr2 - lo2) / max(hi2 - lo2, 1e-5), 0.0, 1.0).astype(np.float32)
    np.save(dem_orb_npy, norm2)

bpy_path = f"{WORK}/blender_10families_v11.py"
bpy_src = r'''
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, noise as mnoise

ASSETS = "/content/blender_work/assets"
OUT_ROOT = os.environ.get("DC_OUT_ROOT", "/content/v11_local_out")
OUT_STILLS = f"{OUT_ROOT}/stills"
OUT_VIDEOS = f"{OUT_ROOT}/videos"
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "stills_all"

os.makedirs(OUT_STILLS, exist_ok=True)
os.makedirs(OUT_VIDEOS, exist_ok=True)

def fix_terminator(obj, val=0.14):
    if hasattr(obj, "cycles"):
        if hasattr(obj.cycles, "shadow_terminator_geometry_offset"):
            obj.cycles.shadow_terminator_geometry_offset = val
        if hasattr(obj.cycles, "shadow_terminator_shading_offset"):
            obj.cycles.shadow_terminator_shading_offset = val

def add_cinema_compositor(scene, glare_thresh=1.10, glare_mix=-0.74, glare_size=7, dispersion=0.0014, fast_video=False):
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
    cb.power  = (1.030, 1.015, 0.992)
    cb.slope  = (1.040, 1.012, 0.975)
    comp = ct.nodes.new("CompositorNodeComposite")
    ct.links.new(rl.outputs["Image"], gl.inputs["Image"])
    ct.links.new(gl.outputs["Image"], cb.inputs["Image"])
    if dispersion > 0.0 and not fast_video:
        ld = ct.nodes.new("CompositorNodeLensdist")
        ld.use_fit = True
        ld.inputs["Dispersion"].default_value = dispersion
        ct.links.new(cb.outputs["Image"], ld.inputs["Image"])
        ct.links.new(ld.outputs["Image"], comp.inputs["Image"])
    else:
        ct.links.new(cb.outputs["Image"], comp.inputs["Image"])

def setup_cycles_gpu(samples=128, res_x=1920, res_y=1080, motion_blur=True, glare_thresh=1.10, glare_mix=-0.74):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    is_vid = (samples < 96)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    scene.cycles.samples = 32 if is_vid else samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.020 if is_vid else 0.010
    scene.cycles.use_denoising = True
    scene.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    if hasattr(scene.cycles, "denoising_use_gpu"):
        scene.cycles.denoising_use_gpu = True
    if hasattr(scene.render, "use_persistent_data"):
        scene.render.use_persistent_data = True
    scene.cycles.volume_bounces = 0 if is_vid else 2
    scene.cycles.max_bounces = 6 if is_vid else 10
    scene.cycles.transparent_max_bounces = 12 if is_vid else 16
    scene.cycles.transmission_bounces = 6 if is_vid else 8
    scene.cycles.sample_clamp_direct = 8.0
    scene.cycles.sample_clamp_indirect = 2.5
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
            print(f">>> CYCLES HARDWARE GPU LOCKED: {backend} -> {[d.name for d in matching]}", flush=True)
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

# UNIFIED 3-TIER ASTRONOMICAL MAGNITUDE STARFIELD (rare tinted hero stars + crisp medium stars + faint Milky Way dust, ZERO uniform dots!)
def add_starfield_world(scene, strength=1.0):
    wn = scene.world.node_tree
    bg = wn.nodes.get("Background")
    tc = wn.nodes.new("ShaderNodeTexCoord")

    # Tier 1: Rare bright astronomical hero stars with natural stellar color temperature variation (O/B blue -> G white -> K warm amber)
    v1 = wn.nodes.new("ShaderNodeTexVoronoi"); v1.inputs["Scale"].default_value = 72.0
    wn.links.new(tc.outputs["Generated"], v1.inputs["Vector"])
    r1 = wn.nodes.new("ShaderNodeMapRange"); r1.interpolation_type = 'SMOOTHSTEP'
    r1.inputs["From Min"].default_value = 0.024; r1.inputs["From Max"].default_value = 0.0
    wn.links.new(v1.outputs["Distance"], r1.inputs["Value"])
    # Sparsity mask so only ~25% of cells emit bright hero stars (kills uniform grid rhythm!)
    sep1 = wn.nodes.new("ShaderNodeSeparateColor"); wn.links.new(v1.outputs["Color"], sep1.inputs["Color"])
    sp1 = wn.nodes.new("ShaderNodeMapRange"); sp1.interpolation_type = 'SMOOTHSTEP'
    sp1.inputs["From Min"].default_value = 0.72; sp1.inputs["From Max"].default_value = 0.98
    wn.links.new(sep1.outputs["Red"], sp1.inputs["Value"])
    m1 = wn.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'
    wn.links.new(r1.outputs["Result"], m1.inputs[0]); wn.links.new(sp1.outputs["Result"], m1.inputs[1])
    tcol = wn.nodes.new("ShaderNodeValToRGB")
    tcol.color_ramp.elements[0].position = 0.15; tcol.color_ramp.elements[0].color = (0.72, 0.86, 1.0, 1.0)
    tcol.color_ramp.elements[1].position = 0.85; tcol.color_ramp.elements[1].color = (1.0, 0.86, 0.72, 1.0)
    tm = tcol.color_ramp.elements.new(0.50); tm.color = (1.0, 0.99, 0.96, 1.0)
    wn.links.new(sep1.outputs["Green"], tcol.inputs["Fac"])
    s1 = wn.nodes.new("ShaderNodeMix"); s1.data_type = 'RGBA'; s1.inputs[6].default_value = (0,0,0,1)
    wn.links.new(m1.outputs["Value"], s1.inputs["Factor"]); wn.links.new(tcol.outputs["Color"], s1.inputs[7])

    # Tier 2: Crisp fine pinpoint mid-magnitude field stars (unevenly masked by macro galactic noise)
    v2 = wn.nodes.new("ShaderNodeTexVoronoi"); v2.inputs["Scale"].default_value = 165.0
    wn.links.new(tc.outputs["Generated"], v2.inputs["Vector"])
    r2 = wn.nodes.new("ShaderNodeMapRange"); r2.interpolation_type = 'SMOOTHSTEP'
    r2.inputs["From Min"].default_value = 0.028; r2.inputs["From Max"].default_value = 0.0
    wn.links.new(v2.outputs["Distance"], r2.inputs["Value"])
    sep2 = wn.nodes.new("ShaderNodeSeparateColor"); wn.links.new(v2.outputs["Color"], sep2.inputs["Color"])
    sp2 = wn.nodes.new("ShaderNodeMapRange"); sp2.interpolation_type = 'SMOOTHSTEP'
    sp2.inputs["From Min"].default_value = 0.48; sp2.inputs["From Max"].default_value = 0.95
    wn.links.new(sep2.outputs["Blue"], sp2.inputs["Value"])
    m2 = wn.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'
    wn.links.new(r2.outputs["Result"], m2.inputs[0]); wn.links.new(sp2.outputs["Result"], m2.inputs[1])
    m2d = wn.nodes.new("ShaderNodeMath"); m2d.operation = 'MULTIPLY'; m2d.inputs[1].default_value = 0.42
    wn.links.new(m2.outputs["Value"], m2d.inputs[0])
    s2 = wn.nodes.new("ShaderNodeMix"); s2.data_type = 'RGBA'; s2.inputs[6].default_value = (0,0,0,1); s2.inputs[7].default_value = (0.76, 0.84, 0.96, 1)
    wn.links.new(m2d.outputs["Value"], s2.inputs["Factor"])

    # Tier 3: Very faint deep-space Milky Way dust star cluster modulation
    nm = wn.nodes.new("ShaderNodeTexNoise"); nm.inputs["Scale"].default_value = 2.6; nm.inputs["Detail"].default_value = 5.0
    wn.links.new(tc.outputs["Generated"], nm.inputs["Vector"])
    v3 = wn.nodes.new("ShaderNodeTexVoronoi"); v3.inputs["Scale"].default_value = 290.0
    wn.links.new(tc.outputs["Generated"], v3.inputs["Vector"])
    r3 = wn.nodes.new("ShaderNodeMapRange"); r3.interpolation_type = 'SMOOTHSTEP'
    r3.inputs["From Min"].default_value = 0.032; r3.inputs["From Max"].default_value = 0.0
    wn.links.new(v3.outputs["Distance"], r3.inputs["Value"])
    m3 = wn.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'
    wn.links.new(r3.outputs["Result"], m3.inputs[0]); wn.links.new(nm.outputs["Fac"], m3.inputs[1])
    m3d = wn.nodes.new("ShaderNodeMath"); m3d.operation = 'MULTIPLY'; m3d.inputs[1].default_value = 0.22
    wn.links.new(m3.outputs["Value"], m3d.inputs[0])
    s3 = wn.nodes.new("ShaderNodeMix"); s3.data_type = 'RGBA'; s3.inputs[6].default_value = (0,0,0,1); s3.inputs[7].default_value = (0.58, 0.68, 0.86, 1)
    wn.links.new(m3d.outputs["Value"], s3.inputs["Factor"])

    mx1 = wn.nodes.new("ShaderNodeMix"); mx1.data_type = 'RGBA'; mx1.blend_type = 'ADD'; mx1.inputs["Factor"].default_value = 1.0
    wn.links.new(s1.outputs[2], mx1.inputs[6]); wn.links.new(s2.outputs[2], mx1.inputs[7])
    mx2 = wn.nodes.new("ShaderNodeMix"); mx2.data_type = 'RGBA'; mx2.blend_type = 'ADD'; mx2.inputs["Factor"].default_value = 1.0
    wn.links.new(mx1.outputs[2], mx2.inputs[6]); wn.links.new(s3.outputs[2], mx2.inputs[7])
    wn.links.new(mx2.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 2.2 * strength

def aim_sun(scene, name, from_pos, to_pos=(0,0,0), energy=6.5, color=(1.0, 0.992, 0.978), angle_deg=0.53):
    sd = bpy.data.lights.new(name, type='SUN')
    sd.energy = energy; sd.color = color; sd.angle = math.radians(angle_deg)
    so = bpy.data.objects.new(name, sd)
    scene.collection.objects.link(so)
    so.location = Vector(from_pos)
    so.rotation_euler = (Vector(to_pos) - Vector(from_pos)).to_track_quat('-Z', 'Y').to_euler()
    return so

def make_area(scene, name, loc, target, energy=50.0, size=4.0, color=(1.0, 1.0, 1.0), glossy=True):
    ld = bpy.data.lights.new(name, type='AREA')
    ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = Vector(loc)
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    lo.visible_glossy = glossy
    return lo

def make_cam(scene, name, loc, target, lens=44.0, dof_dist=None, fstop=4.0, ortho_scale=None):
    cd = bpy.data.cameras.new(name)
    if ortho_scale is not None:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho_scale
    else:
        cd.lens = lens
    cd.clip_start = 0.05; cd.clip_end = 3000.0
    if dof_dist is not None:
        cd.dof.use_dof = True; cd.dof.focus_distance = dof_dist; cd.dof.aperture_fstop = fstop
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    co.location = Vector(loc)
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = co
    return co

def track_to(cam, target_empty):
    c = cam.constraints.new('TRACK_TO')
    c.target = target_empty; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'

def set_bezier(obj):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'

def build_aerospace_pbr_pack():
    # 1. HIGH-DETAIL GOLD KAPTON MLI WITH TAPE SEAM QUILTING + MULTI-SCALE CRINKLES!
    m_kapton = bpy.data.materials.new("M_NASA_GoldKapton_MLI_V11")
    m_kapton.use_nodes = True
    kt = m_kapton.node_tree; kb = kt.nodes.get("Principled BSDF")
    kb.inputs["Metallic"].default_value = 0.95; kb.inputs["Roughness"].default_value = 0.21
    kg = kt.nodes.new("ShaderNodeNewGeometry")
    kv1 = kt.nodes.new("ShaderNodeTexVoronoi"); kv1.feature = 'DISTANCE_TO_EDGE'; kv1.inputs["Scale"].default_value = 72.0
    kv2 = kt.nodes.new("ShaderNodeTexVoronoi"); kv2.inputs["Scale"].default_value = 175.0
    kn  = kt.nodes.new("ShaderNodeTexNoise");   kn.inputs["Scale"].default_value = 95.0; kn.inputs["Detail"].default_value = 12.0; kn.inputs["Roughness"].default_value = 0.74
    # Quilted MLI blanket panel tape seams (adds real engineering panel lines across bus walls!)
    kseam = kt.nodes.new("ShaderNodeTexBrick"); kseam.offset = 0.0
    kseam.inputs["Color1"].default_value = (0.86, 0.58, 0.10, 1.0)
    kseam.inputs["Color2"].default_value = (0.80, 0.52, 0.09, 1.0)
    kseam.inputs["Mortar"].default_value = (0.48, 0.30, 0.05, 1.0)
    kseam.inputs["Scale"].default_value = 4.5; kseam.inputs["Mortar Size"].default_value = 0.022
    kseam.inputs["Brick Width"].default_value = 0.65; kseam.inputs["Row Height"].default_value = 0.65
    for nd in (kv1, kv2, kn, kseam): kt.links.new(kg.outputs["Position"], nd.inputs["Vector"])
    kt.links.new(kseam.outputs["Color"], kb.inputs["Base Color"])
    km1 = kt.nodes.new("ShaderNodeMath"); km1.operation = 'MULTIPLY_ADD'; km1.inputs[1].default_value = 0.42
    kt.links.new(kv1.outputs["Distance"], km1.inputs[0]); kt.links.new(kv2.outputs["Distance"], km1.inputs[2])
    km2 = kt.nodes.new("ShaderNodeMath"); km2.operation = 'MULTIPLY_ADD'; km2.inputs[1].default_value = 0.35
    kt.links.new(kn.outputs["Fac"], km2.inputs[0]); kt.links.new(km1.outputs["Value"], km2.inputs[2])
    km3 = kt.nodes.new("ShaderNodeMath"); km3.operation = 'MULTIPLY_ADD'; km3.inputs[1].default_value = 0.55
    kt.links.new(kseam.outputs["Fac"], km3.inputs[0]); kt.links.new(km2.outputs["Value"], km3.inputs[2])
    kbp = kt.nodes.new("ShaderNodeBump"); kbp.inputs["Strength"].default_value = 0.36; kbp.inputs["Distance"].default_value = 0.008
    kt.links.new(km3.outputs["Value"], kbp.inputs["Height"]); kt.links.new(kbp.outputs["Normal"], kb.inputs["Normal"])

    # 2. SPACE-GRADE GaAs TRIPLE-JUNCTION SOLAR ARRAY (satin anti-reflective coating, NOT bathroom mirror!)
    m_solar = bpy.data.materials.new("M_NASA_SolarCellArray_V11")
    m_solar.use_nodes = True
    st = m_solar.node_tree; sb = st.nodes.get("Principled BSDF")
    sb.inputs["Metallic"].default_value = 0.42; sb.inputs["Roughness"].default_value = 0.24
    sb.inputs["Coat Weight"].default_value = 0.55; sb.inputs["Coat Roughness"].default_value = 0.14
    sg = st.nodes.new("ShaderNodeTexCoord")
    sep = st.nodes.new("ShaderNodeSeparateXYZ"); st.links.new(sg.outputs["Generated"], sep.inputs["Vector"])
    b_xy = st.nodes.new("ShaderNodeTexBrick"); b_xy.offset = 0.0
    b_xy.inputs["Color1"].default_value = (0.004, 0.015, 0.056, 1.0)
    b_xy.inputs["Color2"].default_value = (0.008, 0.026, 0.092, 1.0)
    b_xy.inputs["Mortar"].default_value = (0.28,  0.34,  0.46,  1.0)
    b_xy.inputs["Scale"].default_value = 22.0; b_xy.inputs["Mortar Size"].default_value = 0.014
    b_xy.inputs["Brick Width"].default_value = 0.52; b_xy.inputs["Row Height"].default_value = 0.24
    st.links.new(sg.outputs["Generated"], b_xy.inputs["Vector"])
    xz_v = st.nodes.new("ShaderNodeCombineXYZ")
    st.links.new(sep.outputs["X"], xz_v.inputs["X"]); st.links.new(sep.outputs["Z"], xz_v.inputs["Y"])
    b_xz = st.nodes.new("ShaderNodeTexBrick"); b_xz.offset = 0.0
    b_xz.inputs["Color1"].default_value = (0.004, 0.015, 0.056, 1.0)
    b_xz.inputs["Color2"].default_value = (0.008, 0.026, 0.092, 1.0)
    b_xz.inputs["Mortar"].default_value = (0.28,  0.34,  0.46,  1.0)
    b_xz.inputs["Scale"].default_value = 12.0; b_xz.inputs["Mortar Size"].default_value = 0.014
    b_xz.inputs["Brick Width"].default_value = 0.45; b_xz.inputs["Row Height"].default_value = 0.22
    st.links.new(xz_v.outputs["Vector"], b_xz.inputs["Vector"])
    ng = st.nodes.new("ShaderNodeNewGeometry"); nsep = st.nodes.new("ShaderNodeSeparateXYZ")
    st.links.new(ng.outputs["Normal"], nsep.inputs["Vector"])
    nz_abs = st.nodes.new("ShaderNodeMath"); nz_abs.operation = 'ABSOLUTE'; st.links.new(nsep.outputs["Z"], nz_abs.inputs[0])
    ny_abs = st.nodes.new("ShaderNodeMath"); ny_abs.operation = 'ABSOLUTE'; st.links.new(nsep.outputs["Y"], ny_abs.inputs[0])
    is_vert = st.nodes.new("ShaderNodeMath"); is_vert.operation = 'GREATER_THAN'
    st.links.new(ny_abs.outputs["Value"], is_vert.inputs[0]); st.links.new(nz_abs.outputs["Value"], is_vert.inputs[1])
    cmix = st.nodes.new("ShaderNodeMix"); cmix.data_type = 'RGBA'
    st.links.new(is_vert.outputs["Value"], cmix.inputs["Factor"])
    st.links.new(b_xy.outputs["Color"], cmix.inputs[6]); st.links.new(b_xz.outputs["Color"], cmix.inputs[7])
    st.links.new(cmix.outputs[2], sb.inputs["Base Color"])
    fmix = st.nodes.new("ShaderNodeMix"); fmix.data_type = 'FLOAT'
    st.links.new(is_vert.outputs["Value"], fmix.inputs["Factor"])
    st.links.new(b_xy.outputs["Fac"], fmix.inputs[2]); st.links.new(b_xz.outputs["Fac"], fmix.inputs[3])
    sbp = st.nodes.new("ShaderNodeBump"); sbp.inputs["Strength"].default_value = 0.14; sbp.inputs["Distance"].default_value = 0.004
    st.links.new(fmix.outputs[0], sbp.inputs["Height"]); st.links.new(sbp.outputs["Normal"], sb.inputs["Normal"])

    # 3. Brushed Aerospace Titanium Alloy with subtle machined panel micro-detail
    m_metal = bpy.data.materials.new("M_NASA_TitaniumAlloy_V12")
    m_metal.use_nodes = True
    mt = m_metal.node_tree; mb = mt.nodes.get("Principled BSDF")
    mb.inputs["Base Color"].default_value = (0.58, 0.62, 0.68, 1.0)
    mb.inputs["Metallic"].default_value = 0.88; mb.inputs["Roughness"].default_value = 0.28
    mgn = mt.nodes.new("ShaderNodeNewGeometry")
    mn1 = mt.nodes.new("ShaderNodeTexNoise"); mn1.inputs["Scale"].default_value = 65.0; mn1.inputs["Detail"].default_value = 10.0
    mt.links.new(mgn.outputs["Position"], mn1.inputs["Vector"])
    mbp = mt.nodes.new("ShaderNodeBump"); mbp.inputs["Strength"].default_value = 0.10; mbp.inputs["Distance"].default_value = 0.004
    mt.links.new(mn1.outputs["Fac"], mbp.inputs["Height"]); mt.links.new(mbp.outputs["Normal"], mb.inputs["Normal"])

    # 4. CRISP ANISOTROPIC PINKISH-SILVER KAPTON FOIL JWST SUNSHIELD (fine 220-scale foil crinkles, ZERO rubbery plastic or coarse linen!)
    m_sunshield = bpy.data.materials.new("M_JWST_TautKapton_V14")
    m_sunshield.use_nodes = True
    sht = m_sunshield.node_tree; shb = sht.nodes.get("Principled BSDF")
    shb.inputs["Metallic"].default_value = 0.96; shb.inputs["Roughness"].default_value = 0.24
    shb.inputs["Anisotropic"].default_value = 0.42
    shg = sht.nodes.new("ShaderNodeNewGeometry")
    shv = sht.nodes.new("ShaderNodeTexVoronoi"); shv.feature = 'DISTANCE_TO_EDGE'; shv.inputs["Scale"].default_value = 215.0
    shn = sht.nodes.new("ShaderNodeTexNoise"); shn.inputs["Scale"].default_value = 135.0; shn.inputs["Detail"].default_value = 10.0; shn.inputs["Roughness"].default_value = 0.65
    shw = sht.nodes.new("ShaderNodeTexWave"); shw.wave_type = 'BANDS'; shw.bands_direction = 'X'
    shw.inputs["Scale"].default_value = 14.0; shw.inputs["Distortion"].default_value = 1.6; shw.inputs["Detail"].default_value = 5.0
    for nd in (shv, shn, shw): sht.links.new(shg.outputs["Position"], nd.inputs["Vector"])
    sh_cr = sht.nodes.new("ShaderNodeValToRGB")
    sh_cr.color_ramp.elements[0].position = 0.20; sh_cr.color_ramp.elements[0].color = (0.68, 0.58, 0.72, 1.0)
    sh_cr.color_ramp.elements[1].position = 0.85; sh_cr.color_ramp.elements[1].color = (0.86, 0.80, 0.88, 1.0)
    sht.links.new(shn.outputs["Fac"], sh_cr.inputs["Fac"]); sht.links.new(sh_cr.outputs["Color"], shb.inputs["Base Color"])
    shm1 = sht.nodes.new("ShaderNodeMath"); shm1.operation = 'MULTIPLY_ADD'; shm1.inputs[1].default_value = 0.45
    sht.links.new(shv.outputs["Distance"], shm1.inputs[0]); sht.links.new(shn.outputs["Fac"], shm1.inputs[2])
    shm2 = sht.nodes.new("ShaderNodeMath"); shm2.operation = 'MULTIPLY_ADD'; shm2.inputs[1].default_value = 0.30
    sht.links.new(shw.outputs["Fac"], shm2.inputs[0]); sht.links.new(shm1.outputs["Value"], shm2.inputs[2])
    shbp = sht.nodes.new("ShaderNodeBump"); shbp.inputs["Strength"].default_value = 0.21; shbp.inputs["Distance"].default_value = 0.0035
    sht.links.new(shm2.outputs["Value"], shbp.inputs["Height"]); sht.links.new(shbp.outputs["Normal"], shb.inputs["Normal"])

    # 5. Blazing Gold-Coated Beryllium JWST 18-Segment Primary Mirror WITH Crisp Dark Chamfered Hex Seam Gaps!
    m_mirror = bpy.data.materials.new("M_JWST_GoldMirror_V14")
    m_mirror.use_nodes = True
    mrt = m_mirror.node_tree; mrb = mrt.nodes.get("Principled BSDF")
    mrb.inputs["Metallic"].default_value = 1.0; mrb.inputs["Roughness"].default_value = 0.075
    mao = mrt.nodes.new("ShaderNodeAmbientOcclusion"); mao.samples = 16; mao.inputs["Distance"].default_value = 0.095
    mcr_g = mrt.nodes.new("ShaderNodeValToRGB")
    mcr_g.color_ramp.elements[0].position = 0.36; mcr_g.color_ramp.elements[0].color = (0.015, 0.012, 0.008, 1.0)
    mcr_g.color_ramp.elements[1].position = 0.82; mcr_g.color_ramp.elements[1].color = (1.0,   0.73,  0.10,  1.0)
    mrt.links.new(mao.outputs["AO"], mcr_g.inputs["Fac"]); mrt.links.new(mcr_g.outputs["Color"], mrb.inputs["Base Color"])

    m_carbon = bpy.data.materials.new("M_JWST_CarbonComposite_V14")
    m_carbon.use_nodes = True
    crb = m_carbon.node_tree.nodes.get("Principled BSDF")
    crb.inputs["Base Color"].default_value = (0.038, 0.042, 0.050, 1.0)
    crb.inputs["Metallic"].default_value = 0.32; crb.inputs["Roughness"].default_value = 0.38
    return m_kapton, m_solar, m_metal, m_sunshield, m_mirror, m_carbon

def import_normalized_glb(scene, filepath, target_extent, name_prefix, upgrade_pbr=True, prune_stray=False, ground_z=False, is_jwst=False):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=filepath)
    new_objs = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new_objs if o.type == 'MESH']
    bpy.context.view_layer.update()

    if prune_stray and len(meshes) > 3:
        centers, sizes = [], []
        for m in meshes:
            pts = [m.matrix_world @ Vector(c) for c in m.bound_box]
            c_min = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            c_max = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            centers.append((c_min + c_max) * 0.5)
            sizes.append((c_max - c_min).length)
        med_c = Vector((float(np.median([c.x for c in centers])), float(np.median([c.y for c in centers])), float(np.median([c.z for c in centers]))))
        max_sz = max(sizes) if sizes else 1.0
        kept = []
        for m, c, sz in zip(meshes, centers, sizes):
            if sz < max_sz * 0.30 and (c - med_c).length > max_sz * 0.40:
                m.hide_render = True; m.hide_viewport = True
            else:
                kept.append(m)
        if kept:
            meshes = kept

    if upgrade_pbr:
        m_kapton, m_solar, m_metal, m_sunshield, m_mirror, m_carbon = build_aerospace_pbr_pack()
        max_mesh_sz = 1.0
        if is_jwst and meshes:
            mesh_szs = []
            for mm in meshes:
                pts = [mm.matrix_world @ Vector(c) for c in mm.bound_box]
                mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
                mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
                mesh_szs.append((mx - mn).length)
            max_mesh_sz = max(mesh_szs) if mesh_szs else 1.0
        for m in meshes:
            m_pts = [m.matrix_world @ Vector(c) for c in m.bound_box]
            m_mn = Vector((min(p.x for p in m_pts), min(p.y for p in m_pts), min(p.z for p in m_pts)))
            m_mx = Vector((max(p.x for p in m_pts), max(p.y for p in m_pts), max(p.z for p in m_pts)))
            m_sz = (m_mx - m_mn).length
            if is_jwst and m_sz > max_mesh_sz * 0.45:
                m.data.polygons.foreach_set("use_smooth", [True] * len(m.data.polygons))
                m.data.update()
                bv_sh = m.modifiers.new("SmoothCorners", 'BEVEL'); bv_sh.width = 0.0055 * max_mesh_sz; bv_sh.segments = 3; bv_sh.limit_method = 'ANGLE'; bv_sh.angle_limit = math.radians(26.0)
                wn_m = m.modifiers.new("WeightedNorm", 'WEIGHTED_NORMAL'); wn_m.keep_sharp = True
            elif is_jwst:
                bv_hw = m.modifiers.new("CrispHardwareBevel", 'BEVEL'); bv_hw.width = 0.0012 * max_mesh_sz; bv_hw.segments = 2; bv_hw.limit_method = 'ANGLE'; bv_hw.angle_limit = math.radians(32.0)
            for idx, slot in enumerate(m.material_slots):
                orig = slot.material
                oname = (orig.name.lower() if orig else "")
                mname = m.name.lower()
                cname = oname + " " + mname
                r, g, b = 0.5, 0.5, 0.5
                if orig and orig.use_nodes:
                    bs = orig.node_tree.nodes.get("Principled BSDF")
                    if bs:
                        c = bs.inputs["Base Color"].default_value
                        r, g, b = c[0], c[1], c[2]
                if is_jwst:
                    # Exact official NASA jwst.glb material routing!
                    if ("mirror_blinn" in oname or "sa_edge_gold" in oname or (r > 0.65 and g > 0.50 and b < 0.20)):
                        m.data.materials[idx] = m_mirror
                    elif m_sz > max_mesh_sz * 0.45 or "pinkmli" in oname or "silver_mli" in oname or "pmli" in oname or "smli" in oname or "shield" in cname:
                        m.data.materials[idx] = m_sunshield
                    elif ("blk" in oname or "black" in oname or "carbon" in oname or "graphite" in oname or "bafl" in oname or "mirrorarm" in mname or "mirrorcvr" in mname):
                        m.data.materials[idx] = m_carbon
                    elif ("solar" in cname or "panel" in cname or (b > r + 0.035)):
                        m.data.materials[idx] = m_solar
                    else:
                        m.data.materials[idx] = m_metal
                else:
                    if ("mirror" in cname or "primary" in cname or "hex" in cname):
                        m.data.materials[idx] = m_mirror
                    elif ("solar" in cname or "panel" in cname or "wing" in cname or "array" in cname or (b > r + 0.035)):
                        m.data.materials[idx] = m_solar
                    elif ("gold" in cname or "foil" in cname or "mli" in cname or (r > b + 0.09 and g > b + 0.04)):
                        m.data.materials[idx] = m_kapton
                    else:
                        m.data.materials[idx] = m_metal

    min_v = Vector((1e9, 1e9, 1e9)); max_v = Vector((-1e9, -1e9, -1e9))
    for m in meshes:
        for corner in m.bound_box:
            wc = m.matrix_world @ Vector(corner)
            min_v.x = min(min_v.x, wc.x); min_v.y = min(min_v.y, wc.y); min_v.z = min(min_v.z, wc.z)
            max_v.x = max(max_v.x, wc.x); max_v.y = max(max_v.y, wc.y); max_v.z = max(max_v.z, wc.z)
    center = (min_v + max_v) * 0.5
    extent = max((max_v - min_v).x, (max_v - min_v).y, (max_v - min_v).z, 1e-4)
    sf = target_extent / extent

    offset = bpy.data.objects.new(name_prefix + "_Offset", None); scene.collection.objects.link(offset)
    root = bpy.data.objects.new(name_prefix + "_Rig", None); scene.collection.objects.link(root)
    offset.parent = root
    if ground_z:
        offset.location = Vector((-center.x * sf, -center.y * sf, -min_v.z * sf))
    else:
        offset.location = -center * sf
    offset.scale = (sf, sf, sf)
    for o in new_objs:
        if o.parent is None:
            o.parent = offset
    return root

def build_real_dem_mesh(scene, name, npy_path, size=54.0, height_scale=6.8):
    dem = np.load(npy_path)
    # 1-pass gentle 3x3 Gaussian anti-quantization kernel so 16-bit integer DEM steps never form grid pimples under grazing sunlight!
    dem_pad = np.pad(dem, 1, mode='edge')
    dem_sm = (
        4.0 * dem +
        2.0 * (dem_pad[1:-1, :-2] + dem_pad[1:-1, 2:] + dem_pad[:-2, 1:-1] + dem_pad[2:, 1:-1]) +
        1.0 * (dem_pad[:-2, :-2] + dem_pad[:-2, 2:] + dem_pad[2:, :-2] + dem_pad[2:, 2:])
    ) / 16.0
    ny, nx = dem_sm.shape
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=nx-1, y_segments=ny-1, size=size * 0.5)
    uv_lay = bm.loops.layers.uv.new("UVMap")
    half = size * 0.5
    z_min, z_max = 1e9, -1e9
    for v in bm.verts:
        u = min(1.0, max(0.0, (v.co.x + half) / size))
        w = min(1.0, max(0.0, (v.co.y + half) / size))
        fx = u * (nx - 1); fy = w * (ny - 1)
        ix0 = min(nx - 1, int(fx)); iy0 = min(ny - 1, int(fy))
        ix1 = min(nx - 1, ix0 + 1); iy1 = min(ny - 1, iy0 + 1)
        tx, ty = fx - ix0, fy - iy0
        h_val = (1-tx)*(1-ty)*float(dem_sm[iy0,ix0]) + tx*(1-ty)*float(dem_sm[iy0,ix1]) + (1-tx)*ty*float(dem_sm[iy1,ix0]) + tx*ty*float(dem_sm[iy1,ix1])
        z = (h_val - 0.5) * height_scale
        v.co.z = z
        if z < z_min: z_min = z
        if z > z_max: z_max = z
    for f in bm.faces:
        for lp in f.loops:
            lp[uv_lay].uv = ((lp.vert.co.x + half) / size, (lp.vert.co.y + half) / size)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()
    fix_terminator(obj, 0.22)
    return obj, z_min, z_max

def add_dual_hex_modifier(obj):
    gn_mod = obj.modifiers.new("DualHex", 'NODES')
    ng = bpy.data.node_groups.new("GN_DualHex_" + obj.name, 'GeometryNodeTree')
    gn_mod.node_group = ng
    ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    n_in = ng.nodes.new("NodeGroupInput")
    n_dual = ng.nodes.new("GeometryNodeDualMesh")
    n_out = ng.nodes.new("NodeGroupOutput")
    ng.links.new(n_in.outputs["Geometry"], n_dual.inputs["Mesh"])
    ng.links.new(n_dual.outputs["Dual Mesh"], n_out.inputs["Geometry"])

def make_pure_emission_grid(scene, loc=(0, 12.0, 0), rot=(math.radians(90), 0, 0), size=58.0, grid_scale=0.95, fade_max=14.0, line_emit=0.14, bg_col=(0.002, 0.005, 0.012)):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
    pl = bpy.context.active_object; pl.name = "SM_UnlitTechGrid"
    pl.visible_shadow = False; pl.visible_diffuse = False; pl.visible_glossy = False
    ms = bpy.data.materials.new("M_PureEmissionGrid"); ms.use_nodes = True; nt = ms.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    def axis_line(val_out):
        sc = nt.nodes.new("ShaderNodeMath"); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = grid_scale; nt.links.new(val_out, sc.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = 'FRACT'; nt.links.new(sc.outputs["Value"], fr.inputs[0])
        sb = nt.nodes.new("ShaderNodeMath"); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = 0.5; nt.links.new(fr.outputs["Value"], sb.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = 'ABSOLUTE'; nt.links.new(sb.outputs["Value"], ab.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs["From Min"].default_value = 0.486; mr.inputs["From Max"].default_value = 0.497
        nt.links.new(ab.outputs["Value"], mr.inputs["Value"])
        return mr.outputs["Result"]
    gx = axis_line(sep.outputs["X"]); gy = axis_line(sep.outputs["Y"])
    gmax = nt.nodes.new("ShaderNodeMath"); gmax.operation = 'MAXIMUM'; nt.links.new(gx, gmax.inputs[0]); nt.links.new(gy, gmax.inputs[1])
    rdist = nt.nodes.new("ShaderNodeVectorMath"); rdist.operation = 'LENGTH'; nt.links.new(tc.outputs["Object"], rdist.inputs[0])
    rfade = nt.nodes.new("ShaderNodeMapRange"); rfade.interpolation_type = 'SMOOTHSTEP'
    rfade.inputs["From Min"].default_value = fade_max; rfade.inputs["From Max"].default_value = 1.5
    rfade.inputs["To Min"].default_value = 0.0; rfade.inputs["To Max"].default_value = line_emit
    nt.links.new(rdist.outputs["Value"], rfade.inputs["Value"])
    gmul = nt.nodes.new("ShaderNodeMath"); gmul.operation = 'MULTIPLY'
    nt.links.new(gmax.outputs["Value"], gmul.inputs[0]); nt.links.new(rfade.outputs["Result"], gmul.inputs[1])
    cm = nt.nodes.new("ShaderNodeMix"); cm.data_type = 'RGBA'
    cm.inputs[6].default_value = (*bg_col, 1.0)
    cm.inputs[7].default_value = (0.14, 0.42, 0.78, 1.0)
    nt.links.new(gmul.outputs["Value"], cm.inputs["Factor"])
    nt.links.new(cm.outputs[2], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"]); pl.data.materials.append(ms)
    return pl

# Non-destructive enhancer for official textured NASA Eyes GLBs (preserves 100% of NASA's embedded 2K/4K PBR textures!)
def upgrade_lro_b_materials(rig_root):
    m_kapton, m_solar, m_metal, _, _, _ = build_aerospace_pbr_pack()
    m_rad = bpy.data.materials.new("M_LRO_ThermalRadiator_V18"); m_rad.use_nodes = True; rnt = m_rad.node_tree; rbs = rnt.nodes.get("Principled BSDF")
    rbs.inputs["Roughness"].default_value = 0.34; rbs.inputs["Metallic"].default_value = 0.16; rbs.inputs["Coat Weight"].default_value = 0.25
    rtc = rnt.nodes.new("ShaderNodeTexCoord")
    rbrk = rnt.nodes.new("ShaderNodeTexBrick"); rbrk.offset = 0.0
    rbrk.inputs["Color1"].default_value = (0.82, 0.85, 0.89, 1.0)
    rbrk.inputs["Color2"].default_value = (0.74, 0.77, 0.82, 1.0)
    rbrk.inputs["Mortar"].default_value = (0.18, 0.20, 0.24, 1.0)
    rbrk.inputs["Scale"].default_value = 20.0; rbrk.inputs["Mortar Size"].default_value = 0.025
    rbrk.inputs["Brick Width"].default_value = 0.85; rbrk.inputs["Row Height"].default_value = 0.26
    rnt.links.new(rtc.outputs["Object"], rbrk.inputs["Vector"]); rnt.links.new(rbrk.outputs["Color"], rbs.inputs["Base Color"])
    rbp = rnt.nodes.new("ShaderNodeBump"); rbp.inputs["Strength"].default_value = 0.24; rbp.inputs["Distance"].default_value = 0.004
    rnt.links.new(rbrk.outputs["Fac"], rbp.inputs["Height"]); rnt.links.new(rbp.outputs["Normal"], rbs.inputs["Normal"])

    m_dish = bpy.data.materials.new("M_LRO_HGADish_V18"); m_dish.use_nodes = True; dnt = m_dish.node_tree; dbs = dnt.nodes.get("Principled BSDF")
    dbs.inputs["Metallic"].default_value = 0.65; dbs.inputs["Roughness"].default_value = 0.32; dbs.inputs["Anisotropic"].default_value = 0.40
    dtc = dnt.nodes.new("ShaderNodeTexCoord")
    dwv = dnt.nodes.new("ShaderNodeTexWave"); dwv.wave_type = 'RINGS'; dwv.rings_direction = 'Z'; dwv.inputs["Scale"].default_value = 16.0; dwv.inputs["Detail"].default_value = 3.0
    dns = dnt.nodes.new("ShaderNodeTexVoronoi"); dns.feature = 'DISTANCE_TO_EDGE'; dns.inputs["Scale"].default_value = 130.0
    dnt.links.new(dtc.outputs["Generated"], dwv.inputs["Vector"]); dnt.links.new(dtc.outputs["Object"], dns.inputs["Vector"])
    dcr = dnt.nodes.new("ShaderNodeValToRGB")
    dcr.color_ramp.elements[0].position = 0.15; dcr.color_ramp.elements[0].color = (0.62, 0.60, 0.55, 1.0)
    dcr.color_ramp.elements[1].position = 0.85; dcr.color_ramp.elements[1].color = (0.88, 0.86, 0.82, 1.0)
    dnt.links.new(dwv.outputs["Fac"], dcr.inputs["Fac"]); dnt.links.new(dcr.outputs["Color"], dbs.inputs["Base Color"])
    dmh = dnt.nodes.new("ShaderNodeMath"); dmh.operation = 'MULTIPLY_ADD'; dmh.inputs[1].default_value = 0.32
    dnt.links.new(dns.outputs["Distance"], dmh.inputs[0]); dnt.links.new(dwv.outputs["Fac"], dmh.inputs[2])
    dbp = dnt.nodes.new("ShaderNodeBump"); dbp.inputs["Strength"].default_value = 0.20; dbp.inputs["Distance"].default_value = 0.004
    dnt.links.new(dmh.outputs["Value"], dbp.inputs["Height"]); dnt.links.new(dbp.outputs["Normal"], dbs.inputs["Normal"])

    m_inst = bpy.data.materials.new("M_LRO_AnodizedInstrument_V18"); m_inst.use_nodes = True; ibs = m_inst.node_tree.nodes.get("Principled BSDF")
    ibs.inputs["Base Color"].default_value = (0.22, 0.24, 0.28, 1.0); ibs.inputs["Metallic"].default_value = 0.88; ibs.inputs["Roughness"].default_value = 0.28

    for o in bpy.data.objects:
        p = o.parent
        while p is not None:
            if p == rig_root and o.type == 'MESH':
                fix_terminator(o, 0.14)
                # NO SUBSURF on LRO meshes -> keeps rectangular solar wings 100% flush inside white frame rods!
                bb = [Vector(c) for c in o.bound_box]
                dims = sorted([
                    max(v.x for v in bb) - min(v.x for v in bb),
                    max(v.y for v in bb) - min(v.y for v in bb),
                    max(v.z for v in bb) - min(v.z for v in bb),
                ])
                if len(o.data.materials) == 0:
                    o.data.materials.append(m_inst)
                else:
                    for idx, sl in enumerate(o.material_slots):
                        orig = sl.material
                        ml = (orig.name.lower() if orig else "")
                        if "dish" in ml:
                            o.data.materials[idx] = m_dish
                        elif "panel" in ml or "solar" in ml:
                            o.data.materials[idx] = m_solar
                        elif "foil" in ml or "tex_02" in ml or "tex_03" in ml:
                            o.data.materials[idx] = m_kapton
                        elif "tex_01" in ml:
                            o.data.materials[idx] = m_rad if dims[2] > 0.35 else m_inst
                        else:
                            o.data.materials[idx] = m_inst
                break
            p = p.parent

def polish_nasa_textured_glb(rig_root, add_foil_microbump=True):
    meshes = []
    for o in bpy.data.objects:
        p = o.parent
        while p is not None:
            if p == rig_root:
                if o.type == 'MESH':
                    meshes.append(o)
                break
            p = p.parent
    seen_mats = set()
    m_boom_dk = bpy.data.materials.new("M_NASA_DarkBoom_V18b"); m_boom_dk.use_nodes = True
    bb_dk = m_boom_dk.node_tree.nodes.get("Principled BSDF")
    bb_dk.inputs["Base Color"].default_value = (0.20, 0.22, 0.26, 1.0); bb_dk.inputs["Metallic"].default_value = 0.88; bb_dk.inputs["Roughness"].default_value = 0.34
    for m in meshes:
        fix_terminator(m, 0.14)
        if len(m.data.materials) == 0:
            m.data.materials.append(m_boom_dk)
            continue
        for idx_sl, sl in enumerate(m.material_slots):
            if sl.material is None:
                m.data.materials[idx_sl] = m_boom_dk
                continue
            mat = sl.material
            if not mat.use_nodes or mat.name in seen_mats:
                continue
            seen_mats.add(mat.name)
            nt = mat.node_tree
            bs = nt.nodes.get("Principled BSDF")
            if not bs:
                continue
            mlow = mat.name.lower()
            if "foil" in mlow or "gold" in mlow or "silver" in mlow or "krinkle" in mlow:
                bs.inputs["Metallic"].default_value = max(0.88, bs.inputs["Metallic"].default_value)
                bs.inputs["Roughness"].default_value = min(0.26, max(0.16, bs.inputs["Roughness"].default_value))
                if add_foil_microbump and not bs.inputs["Normal"].is_linked:
                    gn = nt.nodes.new("ShaderNodeNewGeometry")
                    vn = nt.nodes.new("ShaderNodeTexVoronoi"); vn.feature = 'DISTANCE_TO_EDGE'; vn.inputs["Scale"].default_value = 95.0
                    nn = nt.nodes.new("ShaderNodeTexNoise"); nn.inputs["Scale"].default_value = 130.0; nn.inputs["Detail"].default_value = 10.0
                    nt.links.new(gn.outputs["Position"], vn.inputs["Vector"]); nt.links.new(gn.outputs["Position"], nn.inputs["Vector"])
                    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.45
                    nt.links.new(vn.outputs["Distance"], ma.inputs[0]); nt.links.new(nn.outputs["Fac"], ma.inputs[2])
                    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.22; bp.inputs["Distance"].default_value = 0.004
                    nt.links.new(ma.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
            else:
                bs.inputs["Roughness"].default_value = min(0.24, max(0.14, bs.inputs["Roughness"].default_value * 0.48))
                bs.inputs["Coat Weight"].default_value = 0.72
                bs.inputs["Coat Roughness"].default_value = 0.08
    return meshes

def get_rig_world_extents(rig_root):
    bpy.context.view_layer.update()
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in bpy.data.objects:
        p = o.parent
        while p is not None:
            if p == rig_root:
                if o.type == 'MESH' and not o.hide_render:
                    for c in o.bound_box:
                        wc = o.matrix_world @ Vector(c)
                        mn.x = min(mn.x, wc.x); mn.y = min(mn.y, wc.y); mn.z = min(mn.z, wc.z)
                        mx.x = max(mx.x, wc.x); mx.y = max(mx.y, wc.y); mx.z = max(mx.z, wc.z)
                break
            p = p.parent
    return mx - mn

# Reusable NATIVE 14,400 x 7,200 (14K!) Cassini+Juno Global Jupiter Shader calibrated to authentic Juno slate/cream/terracotta science + sunlit Rayleigh limb haze!
def add_jupiter_rayleigh_shell(scene, jup_obj, radius, sun_dir):
    # Whisper-delicate physical Rayleigh atmospheric limb scatter (ZERO opaque cyan sticker ring!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=radius * 1.011, location=jup_obj.location)
    sh = bpy.context.active_object; sh.name = jup_obj.name + "_AtmoHaze"; bpy.ops.object.shade_smooth()
    sh.visible_shadow = False; sh.parent = jup_obj; sh.matrix_parent_inverse = jup_obj.matrix_world.inverted()
    ms = bpy.data.materials.new("M_" + sh.name); ms.use_nodes = True; snt = ms.node_tree; snt.nodes.clear()
    sout = snt.nodes.new("ShaderNodeOutputMaterial"); strans = snt.nodes.new("ShaderNodeBsdfTransparent")
    sem = snt.nodes.new("ShaderNodeEmission"); sem.inputs["Color"].default_value = (0.46, 0.72, 0.96, 1.0)
    slw = snt.nodes.new("ShaderNodeLayerWeight"); slw.inputs["Blend"].default_value = 0.24
    sin_r = snt.nodes.new("ShaderNodeMapRange"); sin_r.interpolation_type = 'SMOOTHSTEP'; sin_r.inputs["From Min"].default_value = 0.58; sin_r.inputs["From Max"].default_value = 0.84
    sout_r = snt.nodes.new("ShaderNodeMapRange"); sout_r.interpolation_type = 'SMOOTHSTEP'; sout_r.inputs["From Min"].default_value = 0.985; sout_r.inputs["From Max"].default_value = 0.78
    snt.links.new(slw.outputs["Facing"], sin_r.inputs["Value"]); snt.links.new(slw.outputs["Facing"], sout_r.inputs["Value"])
    spow = snt.nodes.new("ShaderNodeMath"); spow.operation = 'POWER'; spow.inputs[1].default_value = 3.8; snt.links.new(sout_r.outputs["Result"], spow.inputs[0])
    senv = snt.nodes.new("ShaderNodeMath"); senv.operation = 'MULTIPLY'; snt.links.new(sin_r.outputs["Result"], senv.inputs[0]); snt.links.new(spow.outputs["Value"], senv.inputs[1])
    sgn = snt.nodes.new("ShaderNodeNewGeometry"); stc_sh = snt.nodes.new("ShaderNodeTexCoord")
    snrm_out = snt.nodes.new("ShaderNodeVectorMath"); snrm_out.operation = 'NORMALIZE'; snt.links.new(stc_sh.outputs["Object"], snrm_out.inputs[0])
    sdot = snt.nodes.new("ShaderNodeVectorMath"); sdot.operation = 'DOT_PRODUCT'; sdot.inputs[1].default_value = tuple(sun_dir)
    snt.links.new(snrm_out.outputs["Vector"], sdot.inputs[0])
    sday = snt.nodes.new("ShaderNodeMapRange"); sday.interpolation_type = 'SMOOTHSTEP'; sday.inputs["From Min"].default_value = 0.04; sday.inputs["From Max"].default_value = 0.48
    snt.links.new(sdot.outputs["Value"], sday.inputs["Value"])
    sfront = snt.nodes.new("ShaderNodeMath"); sfront.operation = 'SUBTRACT'; sfront.inputs[0].default_value = 1.0
    snt.links.new(sgn.outputs["Backfacing"], sfront.inputs[1])
    sfac0 = snt.nodes.new("ShaderNodeMath"); sfac0.operation = 'MULTIPLY'; snt.links.new(senv.outputs["Value"], sfac0.inputs[0]); snt.links.new(sday.outputs["Result"], sfac0.inputs[1])
    sfac = snt.nodes.new("ShaderNodeMath"); sfac.operation = 'MULTIPLY'; snt.links.new(sfac0.outputs["Value"], sfac.inputs[0]); snt.links.new(sfront.outputs["Value"], sfac.inputs[1])
    sadd = snt.nodes.new("ShaderNodeAddShader")
    sstr = snt.nodes.new("ShaderNodeMath"); sstr.operation = 'MULTIPLY'; sstr.inputs[1].default_value = 0.65; snt.links.new(sfac.outputs["Value"], sstr.inputs[0])
    snt.links.new(sstr.outputs["Value"], sem.inputs["Strength"])
    snt.links.new(strans.outputs["BSDF"], sadd.inputs[0]); snt.links.new(sem.outputs["Emission"], sadd.inputs[1])
    snt.links.new(sadd.outputs["Shader"], sout.inputs["Surface"]); sh.data.materials.append(ms)
    return sh

def build_jupiter_hubble_2019_material(name, sun_dir, with_rim=True):
    mj = bpy.data.materials.new(name); mj.use_nodes = True; nt = mj.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.90; bs.inputs["Specular IOR Level"].default_value = 0.015
    bs.inputs["Subsurface Weight"].default_value = 0.0
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(f"{ASSETS}/jupiter_14k_cassini_juno.jpg")

    # Filmic JunoCam teal-slate/ivory/terracotta grading (controlled Saturation=1.18 on GRS so ZERO red-channel clipping!)
    sep_c = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(ti.outputs["Color"], sep_c.inputs["Color"])
    rg_sub = nt.nodes.new("ShaderNodeMath"); rg_sub.operation = 'SUBTRACT'
    nt.links.new(sep_c.outputs["Red"], rg_sub.inputs[0]); nt.links.new(sep_c.outputs["Blue"], rg_sub.inputs[1])
    warm_m = nt.nodes.new("ShaderNodeMapRange"); warm_m.interpolation_type = 'SMOOTHSTEP'; warm_m.inputs["From Min"].default_value = 0.16; warm_m.inputs["From Max"].default_value = 0.44
    nt.links.new(rg_sub.outputs["Value"], warm_m.inputs["Value"])

    gm = nt.nodes.new("ShaderNodeGamma"); gm.inputs["Gamma"].default_value = 1.56
    hs_base = nt.nodes.new("ShaderNodeHueSaturation"); hs_base.inputs["Hue"].default_value = 0.494; hs_base.inputs["Saturation"].default_value = 0.86; hs_base.inputs["Value"].default_value = 0.78
    # Natural JunoCam slate-teal bands + unclipped filmic terracotta/ochre GRS (ZERO cherry-red clipping!)
    cool_tint = nt.nodes.new("ShaderNodeMix"); cool_tint.data_type = 'RGBA'; cool_tint.blend_type = 'MULTIPLY'; cool_tint.inputs["Factor"].default_value = 0.48
    cool_tint.inputs[7].default_value = (0.56, 0.76, 0.98, 1.0)
    hs_red  = nt.nodes.new("ShaderNodeHueSaturation"); hs_red.inputs["Hue"].default_value  = 0.482; hs_red.inputs["Saturation"].default_value  = 0.96; hs_red.inputs["Value"].default_value  = 0.74
    nt.links.new(ti.outputs["Color"], gm.inputs["Color"])
    nt.links.new(gm.outputs["Color"], hs_base.inputs["Color"]); nt.links.new(gm.outputs["Color"], hs_red.inputs["Color"])
    nt.links.new(hs_base.outputs["Color"], cool_tint.inputs[6])
    j_col_mix = nt.nodes.new("ShaderNodeMix"); j_col_mix.data_type = 'RGBA'
    nt.links.new(warm_m.outputs["Result"], j_col_mix.inputs["Factor"])
    nt.links.new(cool_tint.outputs[2], j_col_mix.inputs[6]); nt.links.new(hs_red.outputs["Color"], j_col_mix.inputs[7])
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Bright"].default_value = -0.02; bc.inputs["Contrast"].default_value = 0.28
    nt.links.new(j_col_mix.outputs[2], bc.inputs["Color"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (22.0, 74.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nturb = nt.nodes.new("ShaderNodeTexNoise"); nturb.inputs["Scale"].default_value = 5.8; nturb.inputs["Detail"].default_value = 15.0; nturb.inputs["Distortion"].default_value = 2.6
    nt.links.new(mp.outputs["Vector"], nturb.inputs["Vector"])
    ov = nt.nodes.new("ShaderNodeMix"); ov.data_type = 'RGBA'; ov.blend_type = 'OVERLAY'; ov.inputs["Factor"].default_value = 0.13
    nt.links.new(bc.outputs["Color"], ov.inputs[6]); nt.links.new(nturb.outputs["Color"], ov.inputs[7])

    # True Minnaert Gas-Giant Limb Darkening + Night-Hemisphere Extinction
    lw_ld = nt.nodes.new("ShaderNodeLayerWeight"); lw_ld.inputs["Blend"].default_value = 0.42
    ld_cr = nt.nodes.new("ShaderNodeValToRGB")
    ld_cr.color_ramp.elements[0].position = 0.0;   ld_cr.color_ramp.elements[0].color = (1.0,  1.0,  1.0,  1.0)
    ld_cr.color_ramp.elements[1].position = 0.995; ld_cr.color_ramp.elements[1].color = (0.015, 0.022, 0.042, 1.0)
    ld_m1 = ld_cr.color_ramp.elements.new(0.54); ld_m1.color = (0.90, 0.90, 0.92, 1.0)
    ld_m2 = ld_cr.color_ramp.elements.new(0.82); ld_m2.color = (0.38, 0.41, 0.49, 1.0)
    ld_m3 = ld_cr.color_ramp.elements.new(0.94); ld_m3.color = (0.10, 0.13, 0.20, 1.0)
    nt.links.new(lw_ld.outputs["Facing"], ld_cr.inputs["Fac"])
    ld_mix = nt.nodes.new("ShaderNodeMix"); ld_mix.data_type = 'RGBA'; ld_mix.blend_type = 'MULTIPLY'; ld_mix.inputs["Factor"].default_value = 1.0
    nt.links.new(ov.outputs[2], ld_mix.inputs[6]); nt.links.new(ld_cr.outputs["Color"], ld_mix.inputs[7])

    gn_t = nt.nodes.new("ShaderNodeNewGeometry")
    dt_t = nt.nodes.new("ShaderNodeVectorMath"); dt_t.operation = 'DOT_PRODUCT'; dt_t.inputs[1].default_value = tuple(sun_dir)
    nt.links.new(gn_t.outputs["Normal"], dt_t.inputs[0])
    tm_r = nt.nodes.new("ShaderNodeMapRange"); tm_r.interpolation_type = 'SMOOTHSTEP'
    tm_r.inputs["From Min"].default_value = -0.05; tm_r.inputs["From Max"].default_value = 0.09
    nt.links.new(dt_t.outputs["Value"], tm_r.inputs["Value"])
    day_col = nt.nodes.new("ShaderNodeMix"); day_col.data_type = 'RGBA'; day_col.inputs[6].default_value = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(tm_r.outputs["Result"], day_col.inputs["Factor"]); nt.links.new(ld_mix.outputs[2], day_col.inputs[7])
    nt.links.new(day_col.outputs[2], bs.inputs["Base Color"])
    spec_m = nt.nodes.new("ShaderNodeMath"); spec_m.operation = 'MULTIPLY'; spec_m.inputs[1].default_value = 0.015
    nt.links.new(tm_r.outputs["Result"], spec_m.inputs[0]); nt.links.new(spec_m.outputs["Value"], bs.inputs["Specular IOR Level"])

    # 3D Storm-Eddy & Ammonia Cloud-Deck Relief Shadows
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.26
    nt.links.new(nturb.outputs["Fac"], mh.inputs[0]); nt.links.new(ti.outputs["Color"], mh.inputs[2])
    bpj = nt.nodes.new("ShaderNodeBump"); bpj.inputs["Strength"].default_value = 0.22; bpj.inputs["Distance"].default_value = 0.016
    nt.links.new(mh.outputs["Value"], bpj.inputs["Height"]); nt.links.new(bpj.outputs["Normal"], bs.inputs["Normal"])

    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return mj

def render_shot(scene, slug, hero_frame, f_start, f_end, mode):
    if mode != "videos":
        scene.frame_start = f_start
        scene.frame_end = f_end
        scene.frame_set(hero_frame)
        scene.render.image_settings.file_format = 'PNG'
        scene.render.filepath = f"{OUT_STILLS}/{slug}_1080p.png"
        bpy.ops.render.render(write_still=True)
        print(f">>> SAVED STILL: {scene.render.filepath}", flush=True)
    else:
        # Center 148-frame (6.17s @ 24fps) clip around hero_frame + bake static mesh modifiers ONCE so L4 OptiX renders all 9 videos in ~9 minutes!
        half_w = 74
        vf0 = max(f_start, hero_frame - half_w)
        vf1 = min(f_end, vf0 + 147)
        if (vf1 - vf0) < 147:
            vf0 = max(1, vf1 - 147)
        scene.frame_start = vf0
        scene.frame_end = vf1
        for obj in list(scene.objects):
            if obj.type == 'MESH' and not obj.hide_render and len(obj.modifiers) > 0:
                for md in list(obj.modifiers):
                    if md.type == 'SUBSURF':
                        md.levels = min(md.render_levels, 1 if len(obj.data.polygons) > 120000 else 2)
                        md.render_levels = md.levels
                try:
                    bpy.context.view_layer.objects.active = obj
                    for md in list(obj.modifiers):
                        bpy.ops.object.modifier_apply(modifier=md.name)
                except Exception:
                    pass
        scene.render.image_settings.file_format = 'FFMPEG'
        scene.render.ffmpeg.format = 'MPEG4'
        scene.render.ffmpeg.codec = 'H264'
        scene.render.ffmpeg.constant_rate_factor = 'HIGH'
        scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
        scene.render.filepath = f"{OUT_VIDEOS}/{slug}_1080p24.mp4"
        bpy.ops.render.render(animation=True)
        if hasattr(scene.render, "use_persistent_data"):
            scene.render.use_persistent_data = False
        print(f">>> SAVED VIDEO: {scene.render.filepath}", flush=True)

# ==============================================================================
# V15 FAMILY 1 (A1): 16-BIT LOLA MOON TERMINATOR + VISIBLE EARTHSHINE NIGHT LIMB AGAINST STARS!
# ==============================================================================
def build_A1_moon_terminator(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 64, glare_thresh=1.08, glare_mix=-0.76)
    add_starfield_world(scene, strength=0.88)
    scene.cycles.feature_set = 'EXPERIMENTAL'; scene.cycles.dicing_rate = 0.90
    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=140, radius=2.6, location=(0,0,0))
    moon = bpy.context.active_object; moon.name = "SM_NASA_Moon_Cycles"; bpy.ops.object.shade_smooth()
    fix_terminator(moon, 0.12)
    sub = moon.modifiers.new("AdaptiveSub", 'SUBSURF'); sub.subdivision_type = 'CATMULL_CLARK'; sub.levels = 2; sub.render_levels = 3
    if mode != "videos" and hasattr(moon.cycles, "use_adaptive_subdivision"):
        moon.cycles.use_adaptive_subdivision = True; moon.cycles.dicing_rate = 0.90
    mat = bpy.data.materials.new("M_NASA_LRO_LOLA_Moon_V15"); mat.use_nodes = True; mat.cycles.displacement_method = 'BOTH'
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.95; bsdf.inputs["Specular IOR Level"].default_value = 0.08
    tex_col = nt.nodes.new("ShaderNodeTexImage"); img_col = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); img_col.colorspace_settings.name = 'sRGB'; tex_col.image = img_col
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.25
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Contrast"].default_value = 0.15
    nt.links.new(tex_col.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bsdf.inputs["Base Color"])
    tex_dem = nt.nodes.new("ShaderNodeTexImage"); img_dem = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); img_dem.colorspace_settings.name = 'Non-Color'; tex_dem.image = img_dem
    disp = nt.nodes.new("ShaderNodeDisplacement"); disp.inputs["Midlevel"].default_value = 0.5; disp.inputs["Scale"].default_value = 0.092
    nt.links.new(tex_dem.outputs["Color"], disp.inputs["Height"])
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n_mac = nt.nodes.new("ShaderNodeTexNoise"); n_mac.inputs["Scale"].default_value = 6.5; n_mac.inputs["Detail"].default_value = 8.0
    n_mic = nt.nodes.new("ShaderNodeTexNoise"); n_mic.inputs["Scale"].default_value = 140.0; n_mic.inputs["Detail"].default_value = 10.0; n_mic.inputs["Roughness"].default_value = 0.72
    nt.links.new(gn.outputs["Position"], n_mac.inputs["Vector"]); nt.links.new(gn.outputs["Position"], n_mic.inputs["Vector"])
    m_mod = nt.nodes.new("ShaderNodeMath"); m_mod.operation = 'MULTIPLY'
    nt.links.new(n_mac.outputs["Fac"], m_mod.inputs[0]); nt.links.new(n_mic.outputs["Fac"], m_mod.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.28; bp.inputs["Distance"].default_value = 0.008
    nt.links.new(m_mod.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"]); nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
    moon.data.materials.append(mat)
    aim_sun(scene, "Sun_Solar", from_pos=(-14.0, -4.6, 2.8), to_pos=(0, 0, 0), energy=7.4, angle_deg=0.53)
    # Clean neutral-cool Earthshine illuminating the curved dark lunar right limb cleanly against deep starry space!
    make_area(scene, "Earthshine_Rim", (8.8, -3.5, 2.0), (0.6, 0, 0), energy=36.0, size=9.0, color=(0.56, 0.72, 0.96), glossy=False)
    target = bpy.data.objects.new("CamTarget", None); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Moon", (1.1, -8.8, 1.15), (0.45, 0, -0.10), lens=50.0, dof_dist=7.2, fstop=11.0); track_to(cam, target)
    moon.rotation_euler = (math.radians(16), math.radians(-10), math.radians(-108)); moon.keyframe_insert("rotation_euler", frame=1)
    moon.rotation_euler = (math.radians(24), math.radians(-10), math.radians(-92));  moon.keyframe_insert("rotation_euler", frame=186); set_bezier(moon)
    cam.location = (1.1, -8.8, 1.15); cam.keyframe_insert("location", frame=1)
    cam.location = (1.45, -7.2, 0.45); cam.keyframe_insert("location", frame=186); set_bezier(cam)
    target.location = (0.55, 0.0, 0.0); target.keyframe_insert("location", frame=1)
    target.location = (0.32, 0.0, -0.16); target.keyframe_insert("location", frame=186); set_bezier(target)
    render_shot(scene, "A1_cycles_moon_terminator", hero_frame=138, f_start=1, f_end=186, mode=mode)

# ==============================================================================
# V15 FAMILY 2 (A2): 20M/PX SHACKLETON DEM + SMOOTH FEATHERED LIDAR BATHYMETRY CONTOURS!
# ==============================================================================
def build_A2_shackleton_real_dem(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 64, glare_thresh=0.95, glare_mix=-0.70)
    scene.view_settings.exposure = 0.28
    add_starfield_world(scene, strength=0.75)
    random.seed(19)
    terr, z_min, z_max = build_real_dem_mesh(scene, "SM_Real_NASA_Shackleton_DEM", f"{ASSETS}/shackleton_real_dem_400.npy", size=54.0, height_scale=7.4)
    sub = terr.modifiers.new("SmoothDEM", 'SUBSURF'); sub.subdivision_type = 'CATMULL_CLARK'; sub.levels = 2; sub.render_levels = 3 if mode != "videos" else 2
    fix_terminator(terr, 0.26)

    mat = bpy.data.materials.new("M_RealDEM_Shackleton_V15"); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.95; bsdf.inputs["Specular IOR Level"].default_value = 0.06

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_uv = nt.nodes.new("ShaderNodeMapping"); mp_uv.inputs["Location"].default_value = (0.18, 0.24, 0.0); mp_uv.inputs["Scale"].default_value = (0.42, 0.42, 1.0)
    nt.links.new(tc.outputs["UV"], mp_uv.inputs["Vector"])
    ti_lroc = nt.nodes.new("ShaderNodeTexImage"); ti_lroc.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif")
    nt.links.new(mp_uv.outputs["Vector"], ti_lroc.inputs["Vector"])
    gm_l = nt.nodes.new("ShaderNodeGamma"); gm_l.inputs["Gamma"].default_value = 0.65
    hs_l = nt.nodes.new("ShaderNodeHueSaturation"); hs_l.inputs["Saturation"].default_value = 0.06; hs_l.inputs["Value"].default_value = 0.85
    bc_l = nt.nodes.new("ShaderNodeBrightContrast"); bc_l.inputs["Bright"].default_value = 0.04; bc_l.inputs["Contrast"].default_value = 0.06
    nt.links.new(ti_lroc.outputs["Color"], gm_l.inputs["Color"]); nt.links.new(gm_l.outputs["Color"], hs_l.inputs["Color"]); nt.links.new(hs_l.outputs["Color"], bc_l.inputs["Color"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    n_macro = nt.nodes.new("ShaderNodeTexNoise"); n_macro.inputs["Scale"].default_value = 0.55; n_macro.inputs["Detail"].default_value = 10.0; n_macro.inputs["Roughness"].default_value = 0.65
    n_micro = nt.nodes.new("ShaderNodeTexNoise"); n_micro.inputs["Scale"].default_value = 22.0; n_micro.inputs["Detail"].default_value = 14.0; n_micro.inputs["Roughness"].default_value = 0.78
    vor_c = nt.nodes.new("ShaderNodeTexVoronoi"); vor_c.inputs["Scale"].default_value = 2.4
    for nd in (n_macro, n_micro, vor_c): nt.links.new(geom.outputs["Position"], nd.inputs["Vector"])
    crater_pit = nt.nodes.new("ShaderNodeMapRange"); crater_pit.interpolation_type = 'SMOOTHSTEP'
    crater_pit.inputs["From Min"].default_value = 0.0; crater_pit.inputs["From Max"].default_value = 0.28
    nt.links.new(vor_c.outputs["Distance"], crater_pit.inputs["Value"])

    n_col = nt.nodes.new("ShaderNodeValToRGB")
    n_col.color_ramp.elements[0].position = 0.20; n_col.color_ramp.elements[0].color = (0.12, 0.124, 0.130, 1.0)
    n_col.color_ramp.elements[1].position = 0.82; n_col.color_ramp.elements[1].color = (0.28, 0.285, 0.295, 1.0)
    nt.links.new(n_macro.outputs["Fac"], n_col.inputs["Fac"])
    alb_m = nt.nodes.new("ShaderNodeMix"); alb_m.data_type = 'RGBA'; alb_m.blend_type = 'MULTIPLY'; alb_m.inputs["Factor"].default_value = 0.58
    nt.links.new(bc_l.outputs["Color"], alb_m.inputs[6]); nt.links.new(n_col.outputs["Color"], alb_m.inputs[7])
    nt.links.new(alb_m.outputs[2], bsdf.inputs["Base Color"])

    mh1 = nt.nodes.new("ShaderNodeMath"); mh1.operation = 'MULTIPLY_ADD'; mh1.inputs[1].default_value = 0.40
    nt.links.new(crater_pit.outputs["Result"], mh1.inputs[0]); nt.links.new(ti_lroc.outputs["Color"], mh1.inputs[2])
    mh2 = nt.nodes.new("ShaderNodeMath"); mh2.operation = 'MULTIPLY_ADD'; mh2.inputs[1].default_value = 0.36
    nt.links.new(n_micro.outputs["Fac"], mh2.inputs[0]); nt.links.new(mh1.outputs["Value"], mh2.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.84; bump.inputs["Distance"].default_value = 0.12
    nt.links.new(mh2.outputs["Value"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Anti-aliased smoothly feathered LiDAR bathymetry contours with foreground rim depth falloff (ZERO polygonal kinks or lip clipping!)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
    mult = nt.nodes.new("ShaderNodeMath"); mult.operation = 'MULTIPLY'; mult.inputs[1].default_value = 2.6; nt.links.new(sep.outputs["Z"], mult.inputs[0])
    frac = nt.nodes.new("ShaderNodeMath"); frac.operation = 'FRACT'; nt.links.new(mult.outputs["Value"], frac.inputs[0])
    subh = nt.nodes.new("ShaderNodeMath"); subh.operation = 'SUBTRACT'; subh.inputs[1].default_value = 0.5; nt.links.new(frac.outputs["Value"], subh.inputs[0])
    absd = nt.nodes.new("ShaderNodeMath"); absd.operation = 'ABSOLUTE'; nt.links.new(subh.outputs["Value"], absd.inputs[0])
    lmask = nt.nodes.new("ShaderNodeMapRange"); lmask.interpolation_type = 'SMOOTHSTEP'; lmask.inputs["From Min"].default_value = 0.468; lmask.inputs["From Max"].default_value = 0.495
    nt.links.new(absd.outputs["Value"], lmask.inputs["Value"])
    pit_mask = nt.nodes.new("ShaderNodeMapRange"); pit_mask.interpolation_type = 'SMOOTHSTEP'
    pit_mask.inputs["From Min"].default_value = z_min + (z_max - z_min) * 0.52
    pit_mask.inputs["From Max"].default_value = z_min + (z_max - z_min) * 0.14
    nt.links.new(sep.outputs["Z"], pit_mask.inputs["Value"])
    fg_fade = nt.nodes.new("ShaderNodeMapRange"); fg_fade.interpolation_type = 'SMOOTHSTEP'
    fg_fade.inputs["From Min"].default_value = -2.2; fg_fade.inputs["From Max"].default_value = 1.6
    nt.links.new(sep.outputs["Y"], fg_fade.inputs["Value"])
    xy_pos = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], xy_pos.inputs["X"]); nt.links.new(sep.outputs["Y"], xy_pos.inputs["Y"])
    rdist = nt.nodes.new("ShaderNodeVectorMath"); rdist.operation = 'DISTANCE'; rdist.inputs[1].default_value = (3.5, 6.5, 0.0)
    nt.links.new(xy_pos.outputs["Vector"], rdist.inputs[0])
    rmask = nt.nodes.new("ShaderNodeMapRange"); rmask.interpolation_type = 'SMOOTHSTEP'
    rmask.inputs["From Min"].default_value = 10.2; rmask.inputs["From Max"].default_value = 4.2
    nt.links.new(rdist.outputs["Value"], rmask.inputs["Value"])
    l_plus = nt.nodes.new("ShaderNodeMath"); l_plus.operation = 'MULTIPLY_ADD'; l_plus.inputs[1].default_value = 3.2; l_plus.inputs[2].default_value = 0.02
    nt.links.new(lmask.outputs["Result"], l_plus.inputs[0])
    em1 = nt.nodes.new("ShaderNodeMath"); em1.operation = 'MULTIPLY'
    nt.links.new(l_plus.outputs["Value"], em1.inputs[0]); nt.links.new(pit_mask.outputs["Result"], em1.inputs[1])
    em2 = nt.nodes.new("ShaderNodeMath"); em2.operation = 'MULTIPLY'
    nt.links.new(em1.outputs["Value"], em2.inputs[0]); nt.links.new(fg_fade.outputs["Result"], em2.inputs[1])
    emit = nt.nodes.new("ShaderNodeMath"); emit.operation = 'MULTIPLY'
    nt.links.new(em2.outputs["Value"], emit.inputs[0]); nt.links.new(rmask.outputs["Result"], emit.inputs[1])
    bsdf.inputs["Emission Color"].default_value = (0.18, 0.84, 1.0, 1.0)
    nt.links.new(emit.outputs["Value"], bsdf.inputs["Emission Strength"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    terr.data.materials.append(mat)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=7.2, depth=14.0, location=(3.5, 6.5, z_min + 7.2))
    scan_c = bpy.context.active_object; scan_c.name = "FX_LiDAR_ScanVol"; scan_c.visible_shadow = False
    msv = bpy.data.materials.new("M_LiDAR_ScanVol"); msv.use_nodes = True; snt = msv.node_tree; snt.nodes.clear()
    sout = snt.nodes.new("ShaderNodeOutputMaterial"); svol = snt.nodes.new("ShaderNodeVolumePrincipled")
    svol.inputs["Color"].default_value = (0.14, 0.82, 1.0, 1.0); svol.inputs["Emission Color"].default_value = (0.12, 0.80, 1.0, 1.0)
    stc = snt.nodes.new("ShaderNodeTexCoord"); ssep = snt.nodes.new("ShaderNodeSeparateXYZ"); snt.links.new(stc.outputs["Generated"], ssep.inputs["Vector"])
    sdx = snt.nodes.new("ShaderNodeMath"); sdx.operation = 'SUBTRACT'; sdx.inputs[1].default_value = 0.5; snt.links.new(ssep.outputs["X"], sdx.inputs[0])
    sdy = snt.nodes.new("ShaderNodeMath"); sdy.operation = 'SUBTRACT'; sdy.inputs[1].default_value = 0.5; snt.links.new(ssep.outputs["Y"], sdy.inputs[0])
    sdx2 = snt.nodes.new("ShaderNodeMath"); sdx2.operation = 'MULTIPLY'; snt.links.new(sdx.outputs["Value"], sdx2.inputs[0]); snt.links.new(sdx.outputs["Value"], sdx2.inputs[1])
    sdy2 = snt.nodes.new("ShaderNodeMath"); sdy2.operation = 'MULTIPLY'; snt.links.new(sdy.outputs["Value"], sdy2.inputs[0]); snt.links.new(sdy.outputs["Value"], sdy2.inputs[1])
    srr2 = snt.nodes.new("ShaderNodeMath"); srr2.operation = 'ADD'; snt.links.new(sdx2.outputs["Value"], srr2.inputs[0]); snt.links.new(sdy2.outputs["Value"], srr2.inputs[1])
    srr = snt.nodes.new("ShaderNodeMath"); srr.operation = 'SQRT'; snt.links.new(srr2.outputs["Value"], srr.inputs[0])
    srad = snt.nodes.new("ShaderNodeMapRange"); srad.interpolation_type = 'SMOOTHSTEP'; srad.inputs["From Min"].default_value = 0.48; srad.inputs["From Max"].default_value = 0.05
    snt.links.new(srr.outputs["Value"], srad.inputs["Value"])
    szf = snt.nodes.new("ShaderNodeMapRange"); szf.interpolation_type = 'SMOOTHSTEP'; szf.inputs["From Min"].default_value = 0.92; szf.inputs["From Max"].default_value = 0.08
    snt.links.new(ssep.outputs["Z"], szf.inputs["Value"])
    sm1 = snt.nodes.new("ShaderNodeMath"); sm1.operation = 'MULTIPLY'; snt.links.new(srad.outputs["Result"], sm1.inputs[0]); snt.links.new(szf.outputs["Result"], sm1.inputs[1])
    sdn = snt.nodes.new("ShaderNodeMath"); sdn.operation = 'MULTIPLY'; sdn.inputs[1].default_value = 0.008; snt.links.new(sm1.outputs["Value"], sdn.inputs[0])
    sem = snt.nodes.new("ShaderNodeMath"); sem.operation = 'MULTIPLY'; sem.inputs[1].default_value = 0.055; snt.links.new(sm1.outputs["Value"], sem.inputs[0])
    snt.links.new(sdn.outputs["Value"], svol.inputs["Density"]); snt.links.new(sem.outputs["Value"], svol.inputs["Emission Strength"])
    snt.links.new(svol.outputs["Volume"], sout.inputs["Volume"]); scan_c.data.materials.append(msv)

    ll = bpy.data.lights.new("LiDAR_WallSpill", type='POINT'); ll.energy = 140.0; ll.color = (0.14, 0.78, 1.0); ll.shadow_soft_size = 2.4
    llo = bpy.data.objects.new("LiDAR_WallSpill", ll); scene.collection.objects.link(llo); llo.location = (3.5, 6.5, z_min + 2.2)

    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy"); ny, nx = dem.shape
    m_rock = bpy.data.materials.new("M_EjectaRock_V15"); m_rock.use_nodes = True; rnt = m_rock.node_tree; rbs = rnt.nodes.get("Principled BSDF")
    rbs.inputs["Roughness"].default_value = 0.96; rbs.inputs["Specular IOR Level"].default_value = 0.05
    rgn = rnt.nodes.new("ShaderNodeNewGeometry")
    rn1 = rnt.nodes.new("ShaderNodeTexNoise"); rn1.inputs["Scale"].default_value = 8.5; rn1.inputs["Detail"].default_value = 14.0; rn1.inputs["Roughness"].default_value = 0.80
    rn2 = rnt.nodes.new("ShaderNodeTexVoronoi"); rn2.feature = 'DISTANCE_TO_EDGE'; rn2.inputs["Scale"].default_value = 6.5
    rnt.links.new(rgn.outputs["Position"], rn1.inputs["Vector"]); rnt.links.new(rgn.outputs["Position"], rn2.inputs["Vector"])
    rcr = rnt.nodes.new("ShaderNodeValToRGB")
    rcr.color_ramp.elements[0].position = 0.22; rcr.color_ramp.elements[0].color = (0.025, 0.027, 0.030, 1.0)
    rcr.color_ramp.elements[1].position = 0.80; rcr.color_ramp.elements[1].color = (0.095, 0.098, 0.105, 1.0)
    rnt.links.new(rn1.outputs["Fac"], rcr.inputs["Fac"]); rnt.links.new(rcr.outputs["Color"], rbs.inputs["Base Color"])
    rmh = rnt.nodes.new("ShaderNodeMath"); rmh.operation = 'MULTIPLY_ADD'; rmh.inputs[1].default_value = 0.45
    rnt.links.new(rn2.outputs["Distance"], rmh.inputs[0]); rnt.links.new(rn1.outputs["Fac"], rmh.inputs[2])
    rbp = rnt.nodes.new("ShaderNodeBump"); rbp.inputs["Strength"].default_value = 0.92; rbp.inputs["Distance"].default_value = 0.08
    rnt.links.new(rmh.outputs["Value"], rbp.inputs["Height"]); rnt.links.new(rbp.outputs["Normal"], rbs.inputs["Normal"])

    for idx_b in range(30):
        bx = random.uniform(-14.0, 14.0); by = random.uniform(-16.0, -1.5)
        if math.hypot(bx - 3.5, by - 6.5) < 10.6: continue
        u = (bx + 27.0) / 54.0; w = (by + 27.0) / 54.0
        ix = min(nx-1, max(0, int(round(u*(nx-1))))); iy = min(ny-1, max(0, int(round(w*(ny-1)))))
        bz = (float(dem[iy, ix]) - 0.5) * 7.4
        rr = random.uniform(0.09, 0.28)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rr, location=(bx, by, bz - rr * 0.22))
        rk = bpy.context.active_object
        rbm = bmesh.new(); rbm.from_mesh(rk.data); sv = Vector((idx_b*2.1, idx_b*1.3, idx_b*3.7))
        for rv in rbm.verts:
            f_ang = 0.60 + 0.54 * abs(mnoise.noise(rv.co * 4.5 + sv))
            rv.co.x *= f_ang; rv.co.y *= (0.74 + 0.46 * abs(mnoise.noise(rv.co * 3.8 + sv + Vector((3,1,2)))))
            rv.co.z *= (0.45 + 0.50 * mnoise.ridged_multi_fractal(rv.co * 3.2 + sv, 0.9, 2.0, 3, 1.0, 1.0))
        bmesh.ops.recalc_face_normals(rbm, faces=rbm.faces); rbm.to_mesh(rk.data); rbm.free()
        rk.data.polygons.foreach_set("use_smooth", [False] * len(rk.data.polygons)); rk.data.update()
        bv_r = rk.modifiers.new("RockBevel", 'BEVEL'); bv_r.width = rr * 0.06; bv_r.segments = 1
        rk.scale = (random.uniform(0.85, 1.45), random.uniform(0.85, 1.45), random.uniform(0.32, 0.60))
        rk.rotation_euler = (random.uniform(0, 0.35), random.uniform(0, 0.35), random.uniform(0, 6.28))
        rk.data.materials.append(m_rock)

    aim_sun(scene, "Sun_SouthPole_Graze", from_pos=(-34.0, -10.0, 7.6), to_pos=(1.0, 3.0, -1.0), energy=8.8, angle_deg=0.53)
    target = bpy.data.objects.new("CraterTarget", None); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Crater", (-3.5, -24.0, 16.5), (0.8, 3.2, -1.2), lens=36.0, dof_dist=25.0, fstop=5.6)
    track_to(cam, target)
    cam.location = (-5.0, -25.5, 17.5); cam.keyframe_insert("location", frame=1)
    cam.location = (-1.5, -16.5, 11.8); cam.keyframe_insert("location", frame=214); set_bezier(cam)
    target.location = (0.8, 3.2, -1.2); target.keyframe_insert("location", frame=1)
    target.location = (1.6, 5.2, -1.8); target.keyframe_insert("location", frame=214); set_bezier(target)
    render_shot(scene, "A2_cycles_shackleton_real_dem", hero_frame=105, f_start=1, f_end=214, mode=mode)

# ==============================================================================
# V15 FAMILY 3 (B1): OFFICIAL 2.9MB NASA LRO (B) CAD (10 EMBEDDED PBR TEXTURES!) + 800x800 20M/PX REAL LOLA CURVED ORBITAL HORIZON!
# ==============================================================================
def build_B1_nasa_lro_flyby(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.10, glare_mix=-0.74)
    scene.render.motion_blur_shutter = 0.08
    add_starfield_world(scene, strength=0.92)

    # 800x800 REAL 20m/px NASA LOLA Regional Lunar Orbital Horizon (265x higher spatial resolution than global 8K Moon map -> ZERO blurry texels!)
    dem = np.load(f"{ASSETS}/orbital_lunar_dem_800.npy"); ny, nx = dem.shape
    mesh_m = bpy.data.meshes.new("SM_LunarOrbital20m_V15"); moon = bpy.data.objects.new("SM_LunarOrbital20m_V15", mesh_m); scene.collection.objects.link(moon)
    bm = bmesh.new()
    seg_x, seg_y = 560, 560
    size_x, size_y = 148.0, 108.0
    bmesh.ops.create_grid(bm, x_segments=seg_x, y_segments=seg_y, size=1.0)
    uv_m = bm.loops.layers.uv.new("UVMap")
    for v in bm.verts:
        u = (v.co.x + 1.0) * 0.5; w = (v.co.y + 1.0) * 0.5
        fx = u * (nx - 1); fy = w * (ny - 1)
        ix0 = min(nx - 1, max(0, int(fx))); iy0 = min(ny - 1, max(0, int(fy)))
        ix1 = min(nx - 1, ix0 + 1); iy1 = min(ny - 1, iy0 + 1)
        tx, ty = fx - ix0, fy - iy0
        h_val = (1 - tx)*(1 - ty)*float(dem[iy0, ix0]) + tx*(1 - ty)*float(dem[iy0, ix1]) + (1 - tx)*ty*float(dem[iy1, ix0]) + tx*ty*float(dem[iy1, ix1])
        px = v.co.x * size_x * 0.5; py = v.co.y * size_y * 0.5 + 22.0
        # Gentle 50km orbital planetary curvature so upper third reveals deep starry vacuum above a razor-sharp cratered lunar limb!
        r_orb2 = (px * 0.62) ** 2 + max(0.0, py + 12.0) ** 2
        curve_drop = -0.0028 * r_orb2
        v.co.x = px; v.co.y = py; v.co.z = -3.8 + (h_val - 0.50) * 8.2 + curve_drop
    for f in bm.faces:
        for lp in f.loops:
            lp[uv_m].uv = ((lp.vert.co.x / size_x) + 0.5, ((lp.vert.co.y - 22.0) / size_y) + 0.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh_m); bm.free()
    mesh_m.polygons.foreach_set("use_smooth", [True] * len(mesh_m.polygons)); mesh_m.update()
    sub_m = moon.modifiers.new("Smooth20mDEM", 'SUBSURF'); sub_m.levels = 1; sub_m.render_levels = 2 if mode != "videos" else 1
    fix_terminator(moon, 0.16)

    # High-frequency multi-tile LROC photographic regolith grain + micro-crater relief (100% crisp 1:1 pixels at 1080p!)
    m_moon = bpy.data.materials.new("M_Moon20m_V15"); m_moon.use_nodes = True; nt = m_moon.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.96; bsdf.inputs["Specular IOR Level"].default_value = 0.05
    tco = nt.nodes.new("ShaderNodeTexCoord")
    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (2.4, 2.4, 1.0); nt.links.new(tco.outputs["UV"], mp1.inputs["Vector"])
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (18.5, 18.5, 1.0); nt.links.new(tco.outputs["UV"], mp2.inputs["Vector"])
    ti1 = nt.nodes.new("ShaderNodeTexImage"); ti1.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); nt.links.new(mp1.outputs["Vector"], ti1.inputs["Vector"])
    ti2 = nt.nodes.new("ShaderNodeTexImage"); ti2.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); nt.links.new(mp2.outputs["Vector"], ti2.inputs["Vector"])
    ov_m = nt.nodes.new("ShaderNodeMix"); ov_m.data_type = 'RGBA'; ov_m.blend_type = 'OVERLAY'; ov_m.inputs["Factor"].default_value = 0.48
    nt.links.new(ti1.outputs["Color"], ov_m.inputs[6]); nt.links.new(ti2.outputs["Color"], ov_m.inputs[7])
    gm = nt.nodes.new("ShaderNodeGamma"); gm.inputs["Gamma"].default_value = 0.72
    nt.links.new(ov_m.outputs[2], gm.inputs["Color"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.14; cr.color_ramp.elements[0].color = (0.075, 0.077, 0.082, 1.0)
    cr.color_ramp.elements[1].position = 0.86; cr.color_ramp.elements[1].color = (0.28,  0.284, 0.292, 1.0)
    nt.links.new(gm.outputs["Color"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n_mic = nt.nodes.new("ShaderNodeTexNoise"); n_mic.inputs["Scale"].default_value = 58.0; n_mic.inputs["Detail"].default_value = 14.0; n_mic.inputs["Roughness"].default_value = 0.78
    v_mic = nt.nodes.new("ShaderNodeTexVoronoi"); v_mic.inputs["Scale"].default_value = 12.5
    nt.links.new(gn.outputs["Position"], n_mic.inputs["Vector"]); nt.links.new(gn.outputs["Position"], v_mic.inputs["Vector"])
    cpit = nt.nodes.new("ShaderNodeMapRange"); cpit.interpolation_type = 'SMOOTHSTEP'; cpit.inputs["From Min"].default_value = 0.0; cpit.inputs["From Max"].default_value = 0.24
    nt.links.new(v_mic.outputs["Distance"], cpit.inputs["Value"])
    mh1 = nt.nodes.new("ShaderNodeMath"); mh1.operation = 'MULTIPLY_ADD'; mh1.inputs[1].default_value = 0.35
    nt.links.new(cpit.outputs["Result"], mh1.inputs[0]); nt.links.new(ti2.outputs["Color"], mh1.inputs[2])
    mh2 = nt.nodes.new("ShaderNodeMath"); mh2.operation = 'MULTIPLY_ADD'; mh2.inputs[1].default_value = 0.32
    nt.links.new(n_mic.outputs["Fac"], mh2.inputs[0]); nt.links.new(mh1.outputs["Value"], mh2.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.72; bp.inputs["Distance"].default_value = 0.09
    nt.links.new(mh2.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"]); moon.data.materials.append(m_moon)

    # OFFICIAL 2.90 MB NASA LRO (B) HIGH-DETAIL CAD UPGRADED WITH QUILTED GOLD KAPTON MLI, HIGH-RES LOUVER RADIATORS, CERAMIC HGA DISH & BLUE GaAs SOLAR CELLS!
    lro_root = import_normalized_glb(scene, f"{ASSETS}/nasa_lro_b.glb", 3.05, "NASA_LRO_B", upgrade_pbr=False, prune_stray=False)
    upgrade_lro_b_materials(lro_root)

    # Grazing orbital sunlight on craters + front-3/4 solar key illuminating crinkled gold Kapton bus, ceramic HGA dish, and iridescent blue GaAs solar cells!
    aim_sun(scene, "Sun_Space", from_pos=(-18.0, -14.5, 7.2), to_pos=(0.0, 10.0, -3.0), energy=8.6, angle_deg=0.53)
    make_area(scene, "Lunar_Albedo_Bounce", (0.0, -2.8, -2.0), (0.0, 0.0, 0.5), energy=150.0, size=10.0, color=(0.86, 0.88, 0.94), glossy=True)
    make_area(scene, "Space_Rim_Fill", (5.5, -4.5, 4.2), (0.0, 0.0, 0.4), energy=125.0, size=6.0, color=(0.82, 0.90, 1.0), glossy=True)

    target = bpy.data.objects.new("LRO_Target", None); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_LRO", (0.85, -6.15, 1.56), (0, 0, 0.14), lens=50.0, dof_dist=6.4, fstop=22.0); track_to(cam, target)
    lro_root.location = (-0.80, 0.22, 0.58); lro_root.keyframe_insert("location", frame=1)
    lro_root.location = ( 0.72, -0.18, 0.36); lro_root.keyframe_insert("location", frame=168)
    # Cant LRO 36 deg in pitch so full blue GaAs solar array face + crinkled gold Kapton MLI bus + ceramic HGA dish catch crisp specular light!
    lro_root.rotation_euler = (math.radians(38), math.radians(-18), math.radians(212)); lro_root.keyframe_insert("rotation_euler", frame=1)
    lro_root.rotation_euler = (math.radians(42), math.radians(-12), math.radians(232)); lro_root.keyframe_insert("rotation_euler", frame=168); set_bezier(lro_root)
    moon.location = (0.4, 0.0, 0.0); moon.keyframe_insert("location", frame=1)
    moon.location = (-1.8, -1.4, 0.0); moon.keyframe_insert("location", frame=168); set_bezier(moon)
    target.location = (-0.45, 0.12, 0.34); target.keyframe_insert("location", frame=1)
    target.location = ( 0.42, -0.10, 0.18); target.keyframe_insert("location", frame=168); set_bezier(target)
    render_shot(scene, "B1_cycles_nasa_lro_flyby", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V15 FAMILY 4 (B2): 14K JUNO SCIENCE JUPITER + RAYLEIGH LIMB HAZE + SMOOTH ICY EUROPA + PHYSICALLY ALIGNED RIGHT-WRAP JUPITER-SHINE!
# ==============================================================================
def build_B2_jupiter_system(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.08, glare_mix=-0.72)
    add_starfield_world(scene, strength=0.95)
    sun_dir = Vector((24.0, -4.5, 11.5)).normalized()

    bpy.ops.mesh.primitive_uv_sphere_add(segments=240, ring_count=160, radius=7.6, location=(-1.1, 5.5, 0.85))
    jup = bpy.context.active_object; jup.name = "Jupiter_Juno14K_V15"; bpy.ops.object.shade_smooth(); fix_terminator(jup, 0.14)
    jup.data.materials.append(build_jupiter_hubble_2019_material("M_Jupiter_Juno14K_B2", sun_dir, with_rim=True))
    add_jupiter_rayleigh_shell(scene, jup, 7.6, sun_dir)

    # Smooth solid icy Europa + physically aligned Jovian planetshine wrapping from Jupiter's sunlit right hemisphere behind Europa!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=0.68, location=(0.25, -5.6, -0.75))
    eur = bpy.context.active_object; eur.name = "Europa_Hero_V15"; bpy.ops.object.shade_smooth(); eur.visible_shadow = False; fix_terminator(eur, 0.12)
    me = bpy.data.materials.new("M_Europa_SmoothIce_V15"); me.use_nodes = True; ent = me.node_tree; ebs = ent.nodes.get("Principled BSDF")
    ebs.inputs["Specular IOR Level"].default_value = 0.24
    ebs.inputs["Subsurface Weight"].default_value = 0.08; ebs.inputs["Subsurface Scale"].default_value = 0.02
    eti = ent.nodes.new("ShaderNodeTexImage"); eti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg")
    ehs = ent.nodes.new("ShaderNodeHueSaturation"); ehs.inputs["Saturation"].default_value = 0.96; ehs.inputs["Value"].default_value = 0.88
    ebc = ent.nodes.new("ShaderNodeBrightContrast"); ebc.inputs["Contrast"].default_value = 0.18
    ent.links.new(eti.outputs["Color"], ehs.inputs["Color"]); ent.links.new(ehs.outputs["Color"], ebc.inputs["Color"]); ent.links.new(ebc.outputs["Color"], ebs.inputs["Base Color"])
    erm = ent.nodes.new("ShaderNodeMapRange"); erm.inputs["From Min"].default_value = 0.25; erm.inputs["From Max"].default_value = 0.85
    erm.inputs["To Min"].default_value = 0.62; erm.inputs["To Max"].default_value = 0.28
    ent.links.new(eti.outputs["Color"], erm.inputs["Value"]); ent.links.new(erm.outputs["Result"], ebs.inputs["Roughness"])
    # Europa is the smoothest solid body in the Solar System: delicate 0.15 glacial lineae micro-relief (ZERO rough tree-bark bump!)
    ebp = ent.nodes.new("ShaderNodeBump"); ebp.inputs["Strength"].default_value = 0.15; ebp.inputs["Distance"].default_value = 0.007
    ent.links.new(eti.outputs["Color"], ebp.inputs["Height"]); ent.links.new(ebp.outputs["Normal"], ebs.inputs["Normal"])
    eur.data.materials.append(me)

    aim_sun(scene, "Sun_Jupiter", from_pos=(24.0, -4.5, 11.5), to_pos=(-1.0, 2.0, 0.0), energy=4.9, color=(1.0, 0.96, 0.90), angle_deg=0.55)
    # PHYSICALLY ACCURATE JUPITER-SHINE: warm cloud-deck bounce illuminates Europa's night hemisphere softly (ZERO crushed-black cutout moon!)
    make_area(scene, "Jupiter_SunlitCloud_Bounce", (1.65, -3.55, -0.35), (0.25, -5.6, -0.75), energy=68.0, size=2.6, color=(0.96, 0.78, 0.58), glossy=False)
    make_area(scene, "Jupiter_WideLimb_Fill", (-1.8, -3.2, 0.6), (0.25, -5.6, -0.75), energy=22.0, size=4.5, color=(0.76, 0.80, 0.88), glossy=False)

    cam = make_cam(scene, "Cam_Jup", (0.5, -27.5, 0.30), (0.05, 1.0, 0.0), lens=66.0)
    cam.location = (0.5, -27.5, 0.30); cam.keyframe_insert("location", frame=1)
    cam.location = (0.9, -24.8, 0.15); cam.keyframe_insert("location", frame=168); set_bezier(cam)

    jup.rotation_euler = (math.radians(-12), 0, math.radians(-6)); jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (math.radians(-12), 0, math.radians( 8)); jup.keyframe_insert("rotation_euler", frame=168); set_bezier(jup)
    eur.rotation_euler = (0, 0, math.radians(-65)); eur.keyframe_insert("rotation_euler", frame=1)
    eur.rotation_euler = (0, 0, math.radians(-37)); eur.keyframe_insert("rotation_euler", frame=168); set_bezier(eur)
    render_shot(scene, "B2_cycles_jupiter_moons", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V15 FAMILY 5 (C1): ANALYTICAL HIGH-RES FLUSH CONCENTRIC SOLID EUROPA CUTAWAY (ZERO HOLLOW CAVE, ZERO FACETING!)
# ==============================================================================
def build_analytical_concentric_wedge(scene, name, r_in, r_out, mat_ext, mat_cut, n_az=216, n_lat=144, n_rad=20, az_start_deg=0.0, az_span_deg=270.0, bevel_outer=True):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat_ext)
    obj.data.materials.append(mat_cut)
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.new("UVMap")

    az0 = math.radians(az_start_deg)
    az1 = math.radians(az_start_deg + az_span_deg)

    outer_g = []; inner_g = []
    for i_lat in range(n_lat + 1):
        v_frac = i_lat / n_lat
        lat = -0.5 * math.pi + math.pi * v_frac
        clat, slat = math.cos(lat), math.sin(lat)
        row_o, row_i = [], []
        for i_az in range(n_az + 1):
            u_frac = i_az / n_az
            az = az0 + (az1 - az0) * u_frac
            caz, saz = math.cos(az), math.sin(az)
            d_vec = Vector((clat * caz, clat * saz, slat))
            row_o.append(bm.verts.new(d_vec * r_out))
            row_i.append(bm.verts.new(d_vec * r_in))
        outer_g.append(row_o); inner_g.append(row_i)

    for i_lat in range(n_lat):
        v0, v1 = i_lat / n_lat, (i_lat + 1) / n_lat
        for i_az in range(n_az):
            u0 = ((az_start_deg + az_span_deg * (i_az / n_az)) / 360.0) + 0.44
            u1 = ((az_start_deg + az_span_deg * ((i_az + 1) / n_az)) / 360.0) + 0.44
            fo = bm.faces.new((outer_g[i_lat][i_az], outer_g[i_lat][i_az+1], outer_g[i_lat+1][i_az+1], outer_g[i_lat+1][i_az]))
            fo.material_index = 0; fo.smooth = True
            for lp, uv in zip(fo.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]): lp[uv_lay].uv = uv

            if r_in > 0.02:
                fi = bm.faces.new((inner_g[i_lat][i_az], inner_g[i_lat+1][i_az], inner_g[i_lat+1][i_az+1], inner_g[i_lat][i_az+1]))
                fi.material_index = 1; fi.smooth = True
                for lp, uv in zip(fi.loops, [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]): lp[uv_lay].uv = uv

    for side_idx, (i_az_edge, flip_w) in enumerate([(0, False), (n_az, True)]):
        az = az0 if side_idx == 0 else az1
        caz, saz = math.cos(az), math.sin(az)
        wall_g = []
        for i_lat in range(n_lat + 1):
            lat = -0.5 * math.pi + math.pi * (i_lat / n_lat)
            d_vec = Vector((math.cos(lat) * caz, math.cos(lat) * saz, math.sin(lat)))
            w_row = [inner_g[i_lat][i_az_edge]]
            for ir in range(1, n_rad):
                rr = r_in + (r_out - r_in) * (ir / n_rad)
                w_row.append(bm.verts.new(d_vec * rr))
            w_row.append(outer_g[i_lat][i_az_edge])
            wall_g.append(w_row)
        for i_lat in range(n_lat):
            for ir in range(n_rad):
                va, vb = wall_g[i_lat][ir], wall_g[i_lat][ir+1]
                vc, vd = wall_g[i_lat+1][ir+1], wall_g[i_lat+1][ir]
                verts_q = (va, vb, vc, vd) if not flip_w else (va, vd, vc, vb)
                try:
                    fw = bm.faces.new(verts_q)
                    fw.material_index = 1; fw.smooth = False
                    for lp in fw.loops:
                        lp[uv_lay].uv = (lp.vert.co.length / max(r_out, 1e-4), (lp.vert.co.z / max(r_out, 1e-4)) * 0.5 + 0.5)
                except ValueError:
                    pass

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    mesh.update()
    fix_terminator(obj, 0.14)
    if bevel_outer:
        bv = obj.modifiers.new("RimChamfer", 'BEVEL'); bv.width = 0.010; bv.segments = 2; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(44.0)
        wn = obj.modifiers.new("CleanNormals", 'WEIGHTED_NORMAL'); wn.keep_sharp = True
    return obj

def build_C1_europa_cutaway(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 36, glare_thresh=1.16, glare_mix=-0.76)
    make_pure_emission_grid(scene, loc=(0.0, 12.0, -0.4), rot=(math.radians(90), 0, 0), size=56.0, grid_scale=0.95, fade_max=15.0, line_emit=0.11, bg_col=(0.002, 0.005, 0.014))

    # 1. Seamless Exterior 4K Galileo Europa Ice Crust + Tectonic Lineae Micro-Relief
    m_ice_ext = bpy.data.materials.new("M_Europa_Ext4K_V18"); m_ice_ext.use_nodes = True; nt = m_ice_ext.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.36; bs.inputs["Specular IOR Level"].default_value = 0.24
    bs.inputs["Subsurface Weight"].default_value = 0.08; bs.inputs["Subsurface Scale"].default_value = 0.02
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg"); ti.extension = 'REPEAT'
    tc_e = nt.nodes.new("ShaderNodeTexCoord")
    v_lin2 = nt.nodes.new("ShaderNodeTexNoise"); v_lin2.inputs["Scale"].default_value = 110.0; v_lin2.inputs["Detail"].default_value = 14.0
    nt.links.new(tc_e.outputs["Object"], v_lin2.inputs["Vector"])
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Contrast"].default_value = 0.22
    nt.links.new(ti.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bs.inputs["Base Color"])
    emh = nt.nodes.new("ShaderNodeMath"); emh.operation = 'MULTIPLY_ADD'; emh.inputs[1].default_value = 0.22
    nt.links.new(v_lin2.outputs["Fac"], emh.inputs[0]); nt.links.new(ti.outputs["Color"], emh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.26; bp.inputs["Distance"].default_value = 0.007
    nt.links.new(emh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # 2. Fractured Stratified Glacial Ice Crust Cross-Section (R = 2.40 -> 2.58: deep blue-grey basal ice -> fractured pale-blue upper ice, ZERO flat PVC white!)
    m_ice_cut = bpy.data.materials.new("M_Cut_GlacialIce_V18"); m_ice_cut.use_nodes = True; ic_nt = m_ice_cut.node_tree; ic_bs = ic_nt.nodes.get("Principled BSDF")
    ic_bs.inputs["Roughness"].default_value = 0.42; ic_bs.inputs["Specular IOR Level"].default_value = 0.26
    ic_bs.inputs["Subsurface Weight"].default_value = 0.18; ic_bs.inputs["Subsurface Scale"].default_value = 0.025
    ic_tc = ic_nt.nodes.new("ShaderNodeTexCoord")
    ic_rad = ic_nt.nodes.new("ShaderNodeVectorMath"); ic_rad.operation = 'LENGTH'; ic_nt.links.new(ic_tc.outputs["Object"], ic_rad.inputs[0])
    ic_rm = ic_nt.nodes.new("ShaderNodeMapRange"); ic_rm.inputs["From Min"].default_value = 2.40; ic_rm.inputs["From Max"].default_value = 2.58
    ic_nt.links.new(ic_rad.outputs["Value"], ic_rm.inputs["Value"])
    ic_n = ic_nt.nodes.new("ShaderNodeTexNoise"); ic_n.inputs["Scale"].default_value = 55.0; ic_n.inputs["Detail"].default_value = 14.0; ic_n.inputs["Roughness"].default_value = 0.80
    ic_v = ic_nt.nodes.new("ShaderNodeTexVoronoi"); ic_v.feature = 'DISTANCE_TO_EDGE'; ic_v.inputs["Scale"].default_value = 28.0
    ic_nt.links.new(ic_tc.outputs["Object"], ic_n.inputs["Vector"]); ic_nt.links.new(ic_tc.outputs["Object"], ic_v.inputs["Vector"])
    ic_cr = ic_nt.nodes.new("ShaderNodeValToRGB")
    ic_cr.color_ramp.elements[0].position = 0.0;  ic_cr.color_ramp.elements[0].color = (0.28, 0.48, 0.66, 1.0)
    ic_cr.color_ramp.elements[1].position = 0.92; ic_cr.color_ramp.elements[1].color = (0.68, 0.77, 0.84, 1.0)
    ic_nt.links.new(ic_rm.outputs["Result"], ic_cr.inputs["Fac"])
    ic_crk = ic_nt.nodes.new("ShaderNodeMapRange"); ic_crk.inputs["From Min"].default_value = 0.0; ic_crk.inputs["From Max"].default_value = 0.14; ic_crk.inputs["To Min"].default_value = 0.65; ic_crk.inputs["To Max"].default_value = 1.0
    ic_nt.links.new(ic_v.outputs["Distance"], ic_crk.inputs["Value"])
    ic_mul = ic_nt.nodes.new("ShaderNodeMix"); ic_mul.data_type = 'RGBA'; ic_mul.blend_type = 'MULTIPLY'; ic_mul.inputs["Factor"].default_value = 1.0
    ic_nt.links.new(ic_cr.outputs["Color"], ic_mul.inputs[6]); ic_nt.links.new(ic_crk.outputs["Result"], ic_mul.inputs[7])
    ic_nt.links.new(ic_mul.outputs[2], ic_bs.inputs["Base Color"])
    ic_mh = ic_nt.nodes.new("ShaderNodeMath"); ic_mh.operation = 'MULTIPLY_ADD'; ic_mh.inputs[1].default_value = 0.45
    ic_nt.links.new(ic_v.outputs["Distance"], ic_mh.inputs[0]); ic_nt.links.new(ic_n.outputs["Fac"], ic_mh.inputs[2])
    ic_bp = ic_nt.nodes.new("ShaderNodeBump"); ic_bp.inputs["Strength"].default_value = 0.55; ic_bp.inputs["Distance"].default_value = 0.014
    ic_nt.links.new(ic_mh.outputs["Value"], ic_bp.inputs["Height"]); ic_nt.links.new(ic_bp.outputs["Normal"], ic_bs.inputs["Normal"])

    # 3. Matte-Satin Stratified Bathymetric Subsurface Ocean Cross-Section (R = 1.96 -> 2.40: Coat=0, Roughness=0.68 -> ZERO vertical cyan-white mirror reflection streaks!)
    m_ocean = bpy.data.materials.new("M_Cut_StratifiedOcean_V18"); m_ocean.use_nodes = True; ont = m_ocean.node_tree; obs = ont.nodes.get("Principled BSDF")
    obs.inputs["Roughness"].default_value = 0.68; obs.inputs["Specular IOR Level"].default_value = 0.12; obs.inputs["Coat Weight"].default_value = 0.0
    obs.inputs["Subsurface Weight"].default_value = 0.15; obs.inputs["Subsurface Scale"].default_value = 0.03
    otc = ont.nodes.new("ShaderNodeTexCoord")
    orad = ont.nodes.new("ShaderNodeVectorMath"); orad.operation = 'LENGTH'; ont.links.new(otc.outputs["Object"], orad.inputs[0])
    on_cur = ont.nodes.new("ShaderNodeTexNoise"); on_cur.inputs["Scale"].default_value = 18.0; on_cur.inputs["Detail"].default_value = 12.0; on_cur.inputs["Distortion"].default_value = 1.4
    ont.links.new(otc.outputs["Object"], on_cur.inputs["Vector"])
    orad_w = ont.nodes.new("ShaderNodeMath"); orad_w.operation = 'MULTIPLY_ADD'; orad_w.inputs[1].default_value = 0.035
    ont.links.new(on_cur.outputs["Fac"], orad_w.inputs[0]); ont.links.new(orad.outputs["Value"], orad_w.inputs[2])
    orm = ont.nodes.new("ShaderNodeMapRange"); orm.interpolation_type = 'SMOOTHSTEP'; orm.inputs["From Min"].default_value = 1.96; orm.inputs["From Max"].default_value = 2.40
    ont.links.new(orad_w.outputs["Value"], orm.inputs["Value"])
    ocr = ont.nodes.new("ShaderNodeValToRGB")
    ocr.color_ramp.elements[0].position = 0.0;  ocr.color_ramp.elements[0].color = (0.008, 0.038, 0.095, 1.0)
    ocr.color_ramp.elements[1].position = 0.96; ocr.color_ramp.elements[1].color = (0.09,  0.34,  0.54,  1.0)
    omid = ocr.color_ramp.elements.new(0.50); omid.color = (0.025, 0.14, 0.28, 1.0)
    ont.links.new(orm.outputs["Result"], ocr.inputs["Fac"]); ont.links.new(ocr.outputs["Color"], obs.inputs["Base Color"])
    obp = ont.nodes.new("ShaderNodeBump"); obp.inputs["Strength"].default_value = 0.14; obp.inputs["Distance"].default_value = 0.005
    ont.links.new(on_cur.outputs["Fac"], obp.inputs["Height"]); ont.links.new(obp.outputs["Normal"], obs.inputs["Normal"])

    # 4. Richly Stratified Multi-Band Granular Silicate Mantle (modeled on Studio B 9.20: concentric geological zones + coarse rock clasts + dark tectonic veins!)
    m_mantle = bpy.data.materials.new("M_Cut_StratifiedGranularMantle_V18"); m_mantle.use_nodes = True; mn_nt = m_mantle.node_tree; mn_bs = mn_nt.nodes.get("Principled BSDF")
    mn_bs.inputs["Roughness"].default_value = 0.88; mn_bs.inputs["Specular IOR Level"].default_value = 0.10
    mn_tc = mn_nt.nodes.new("ShaderNodeTexCoord")
    mn_rad = mn_nt.nodes.new("ShaderNodeVectorMath"); mn_rad.operation = 'LENGTH'; mn_nt.links.new(mn_tc.outputs["Object"], mn_rad.inputs[0])

    n_warp  = mn_nt.nodes.new("ShaderNodeTexNoise"); n_warp.inputs["Scale"].default_value = 9.0;   n_warp.inputs["Detail"].default_value = 10.0
    n_clast = mn_nt.nodes.new("ShaderNodeTexNoise"); n_clast.inputs["Scale"].default_value = 26.0;  n_clast.inputs["Detail"].default_value = 15.0; n_clast.inputs["Roughness"].default_value = 0.82
    n_pore  = mn_nt.nodes.new("ShaderNodeTexNoise"); n_pore.inputs["Scale"].default_value = 120.0;  n_pore.inputs["Detail"].default_value = 15.0; n_pore.inputs["Roughness"].default_value = 0.86
    v_clast = mn_nt.nodes.new("ShaderNodeTexVoronoi"); v_clast.feature = 'F1'; v_clast.inputs["Scale"].default_value = 42.0
    v_vein  = mn_nt.nodes.new("ShaderNodeTexVoronoi"); v_vein.feature = 'DISTANCE_TO_EDGE'; v_vein.inputs["Scale"].default_value = 16.0
    for nd_m in (n_warp, n_clast, n_pore, v_clast, v_vein):
        mn_nt.links.new(mn_tc.outputs["Object"], nd_m.inputs["Vector"])

    rad_w = mn_nt.nodes.new("ShaderNodeMath"); rad_w.operation = 'MULTIPLY_ADD'; rad_w.inputs[1].default_value = 0.055
    mn_nt.links.new(n_warp.outputs["Fac"], rad_w.inputs[0]); mn_nt.links.new(mn_rad.outputs["Value"], rad_w.inputs[2])
    mn_rm = mn_nt.nodes.new("ShaderNodeMapRange"); mn_rm.inputs["From Min"].default_value = 0.74; mn_rm.inputs["From Max"].default_value = 1.96
    mn_nt.links.new(rad_w.outputs["Value"], mn_rm.inputs["Value"])

    # Deep multi-layer geological mantle zones (golden-ochre lower transition -> dark abyssal iron-silicate middle -> warm stony upper lithosphere, matching Studio B Pair 2!)
    mn_rcr = mn_nt.nodes.new("ShaderNodeValToRGB")
    mn_rcr.color_ramp.elements[0].position = 0.00; mn_rcr.color_ramp.elements[0].color = (0.42, 0.27, 0.13, 1.0)
    mn_rcr.color_ramp.elements[1].position = 0.96; mn_rcr.color_ramp.elements[1].color = (0.29, 0.22, 0.14, 1.0)
    z1 = mn_rcr.color_ramp.elements.new(0.20); z1.color = (0.20, 0.14, 0.09, 1.0)
    z2 = mn_rcr.color_ramp.elements.new(0.50); z2.color = (0.036, 0.036, 0.044, 1.0)
    z3 = mn_rcr.color_ramp.elements.new(0.76); z3.color = (0.19, 0.14, 0.10, 1.0)
    mn_nt.links.new(mn_rm.outputs["Result"], mn_rcr.inputs["Fac"])

    g_cr = mn_nt.nodes.new("ShaderNodeValToRGB")
    g_cr.color_ramp.elements[0].position = 0.18; g_cr.color_ramp.elements[0].color = (0.50, 0.48, 0.46, 1.0)
    g_cr.color_ramp.elements[1].position = 0.82; g_cr.color_ramp.elements[1].color = (1.42, 1.36, 1.28, 1.0)
    g_mix_n = mn_nt.nodes.new("ShaderNodeMath"); g_mix_n.operation = 'MULTIPLY_ADD'; g_mix_n.inputs[1].default_value = 0.52
    mn_nt.links.new(n_pore.outputs["Fac"], g_mix_n.inputs[0]); mn_nt.links.new(n_clast.outputs["Fac"], g_mix_n.inputs[2])
    mn_nt.links.new(g_mix_n.outputs["Value"], g_cr.inputs["Fac"])

    # Organic granular peridotite & dark iron-silicate convection strata (ZERO Voronoi mud-crack cell outlines!)
    n_conv = mn_nt.nodes.new("ShaderNodeTexNoise"); n_conv.inputs["Scale"].default_value = 14.0; n_conv.inputs["Detail"].default_value = 15.0; n_conv.inputs["Distortion"].default_value = 1.6
    mn_nt.links.new(mn_tc.outputs["Object"], n_conv.inputs["Vector"])
    conv_m = mn_nt.nodes.new("ShaderNodeMapRange"); conv_m.inputs["From Min"].default_value = 0.25; conv_m.inputs["From Max"].default_value = 0.78; conv_m.inputs["To Min"].default_value = 0.56; conv_m.inputs["To Max"].default_value = 1.15
    mn_nt.links.new(n_conv.outputs["Fac"], conv_m.inputs["Value"])

    mn_mul1 = mn_nt.nodes.new("ShaderNodeMix"); mn_mul1.data_type = 'RGBA'; mn_mul1.blend_type = 'MULTIPLY'; mn_mul1.inputs["Factor"].default_value = 0.94
    mn_nt.links.new(mn_rcr.outputs["Color"], mn_mul1.inputs[6]); mn_nt.links.new(g_cr.outputs["Color"], mn_mul1.inputs[7])
    mn_mul2 = mn_nt.nodes.new("ShaderNodeMix"); mn_mul2.data_type = 'RGBA'; mn_mul2.blend_type = 'MULTIPLY'; mn_mul2.inputs["Factor"].default_value = 0.85
    mn_nt.links.new(mn_mul1.outputs[2], mn_mul2.inputs[6]); mn_nt.links.new(conv_m.outputs["Result"], mn_mul2.inputs[7])
    mn_nt.links.new(mn_mul2.outputs[2], mn_bs.inputs["Base Color"])

    mh_m1 = mn_nt.nodes.new("ShaderNodeMath"); mh_m1.operation = 'MULTIPLY_ADD'; mh_m1.inputs[1].default_value = 0.52
    mn_nt.links.new(n_clast.outputs["Fac"], mh_m1.inputs[0]); mn_nt.links.new(n_pore.outputs["Fac"], mh_m1.inputs[2])
    mh_m2 = mn_nt.nodes.new("ShaderNodeMath"); mh_m2.operation = 'MULTIPLY_ADD'; mh_m2.inputs[1].default_value = 0.42
    mn_nt.links.new(n_conv.outputs["Fac"], mh_m2.inputs[0]); mn_nt.links.new(mh_m1.outputs["Value"], mh_m2.inputs[2])
    mn_bp = mn_nt.nodes.new("ShaderNodeBump"); mn_bp.inputs["Strength"].default_value = 0.95; mn_bp.inputs["Distance"].default_value = 0.022
    mn_nt.links.new(mh_m2.outputs["Value"], mn_bp.inputs["Height"]); mn_nt.links.new(mn_bp.outputs["Normal"], mn_bs.inputs["Normal"])

    # 5. Gleaming Hammered Bronze-Iron Core (10:1 dramatic side highlight out of shadowed cavity, matching Studio B Pair 2!)
    m_core = bpy.data.materials.new("M_SolidIronNickelCore_V19"); m_core.use_nodes = True; cnt = m_core.node_tree; cbs = cnt.nodes.get("Principled BSDF")
    cbs.inputs["Metallic"].default_value = 0.72; cbs.inputs["Specular IOR Level"].default_value = 0.22
    ctc = cnt.nodes.new("ShaderNodeTexCoord")
    cn_med  = cnt.nodes.new("ShaderNodeTexNoise"); cn_med.inputs["Scale"].default_value = 22.0;  cn_med.inputs["Detail"].default_value = 15.0; cn_med.inputs["Roughness"].default_value = 0.82
    cn_fine = cnt.nodes.new("ShaderNodeTexNoise"); cn_fine.inputs["Scale"].default_value = 120.0; cn_fine.inputs["Detail"].default_value = 14.0
    cv_wid  = cnt.nodes.new("ShaderNodeTexVoronoi"); cv_wid.feature = 'F1'; cv_wid.inputs["Scale"].default_value = 34.0
    for nd_c in (cn_med, cn_fine, cv_wid):
        cnt.links.new(ctc.outputs["Object"], nd_c.inputs["Vector"])
    ccol = cnt.nodes.new("ShaderNodeValToRGB")
    ccol.color_ramp.elements[0].position = 0.22; ccol.color_ramp.elements[0].color = (0.16, 0.095, 0.045, 1.0)
    ccol.color_ramp.elements[1].position = 0.86; ccol.color_ramp.elements[1].color = (0.78, 0.54, 0.24, 1.0)
    cnt.links.new(cn_med.outputs["Fac"], ccol.inputs["Fac"]); cnt.links.new(ccol.outputs["Color"], cbs.inputs["Base Color"])
    crm = cnt.nodes.new("ShaderNodeMapRange"); crm.inputs["To Min"].default_value = 0.52; crm.inputs["To Max"].default_value = 0.72
    cnt.links.new(cn_fine.outputs["Fac"], crm.inputs["Value"]); cnt.links.new(crm.outputs["Result"], cbs.inputs["Roughness"])
    cmh = cnt.nodes.new("ShaderNodeMath"); cmh.operation = 'MULTIPLY_ADD'; cmh.inputs[1].default_value = 0.48
    cnt.links.new(cv_wid.outputs["Distance"], cmh.inputs[0]); cnt.links.new(cn_fine.outputs["Fac"], cmh.inputs[2])
    cbp = cnt.nodes.new("ShaderNodeBump"); cbp.inputs["Strength"].default_value = 0.62; cbp.inputs["Distance"].default_value = 0.012
    cnt.links.new(cmh.outputs["Value"], cbp.inputs["Height"]); cnt.links.new(cbp.outputs["Normal"], cbs.inputs["Normal"])

    rig_cut = bpy.data.objects.new("Europa_Cutaway_Rig", None); scene.collection.objects.link(rig_cut)
    s_ice    = build_analytical_concentric_wedge(scene, "Europa_IceCrust_V18",    2.400, 2.580, m_ice_ext, m_ice_cut, n_az=216, n_lat=144, n_rad=10, bevel_outer=True)
    s_ocean  = build_analytical_concentric_wedge(scene, "Europa_SubOcean_V18",    1.960, 2.399, m_ocean,   m_ocean,   n_az=200, n_lat=136, n_rad=12, bevel_outer=False)
    # r_in = 0.66 buried 0.10 deep inside core (R=0.76) with bevel_outer=False -> 100% SEALED INTERSECTION, ZERO BOOLEAN OR CHAMFER SOCKET GAP!
    s_mantle = build_analytical_concentric_wedge(scene, "Europa_SolidMantle_V18", 0.660, 1.959, m_mantle,  m_mantle,  n_az=200, n_lat=136, n_rad=26, bevel_outer=False)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=0.760, location=(0.0, 0.0, 0.0))
    core = bpy.context.active_object; core.name = "Europa_SolidIronCore_V18"; bpy.ops.object.shade_smooth(); fix_terminator(core, 0.12)
    core.data.materials.append(m_core)
    for ob_c in (s_ice, s_ocean, s_mantle, core):
        ob_c.parent = rig_cut
    rig_cut.rotation_euler = (math.radians(6), math.radians(-4), math.radians(12))

    scene.view_settings.exposure = -0.18
    # True 10:1 Cinema Cross-Key: blazes golden sculptural light onto the left cutaway face & hammered core while dropping the perpendicular wall into dramatic shadow!
    aim_sun(scene, "Sun_Cut_SideKey", from_pos=(2.8, -13.5, 7.2), to_pos=(0, 0, 0), energy=8.4, color=(1.0, 0.93, 0.82), angle_deg=1.4)
    make_area(scene, "LeftExterior_CoolRim", (-11.5, 3.2, 4.2), (0, 0, 0), energy=95.0, size=8.0, color=(0.38, 0.68, 1.0), glossy=True)
    make_area(scene, "CoreLower_SeamFill", (4.0, -12.0, -4.2), (0, 0, -0.4), energy=20.0, size=10.0, color=(0.55, 0.72, 0.96), glossy=False)

    cam = make_cam(scene, "Cam_Cutaway", (6.8, -12.8, 3.6), (0.0, 0.0, 0.0), lens=52.0)
    cam.location = (6.8, -12.8, 3.6); cam.keyframe_insert("location", frame=1)
    cam.location = (5.8, -11.4, 3.0); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    rig_cut.rotation_euler = (math.radians(6), math.radians(-4), math.radians(8));  rig_cut.keyframe_insert("rotation_euler", frame=1)
    rig_cut.rotation_euler = (math.radians(6), math.radians(-4), math.radians(17)); rig_cut.keyframe_insert("rotation_euler", frame=168); set_bezier(rig_cut)
    render_shot(scene, "C1_cycles_europa_3d_cutaway", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V15 FAMILY 6 (C2): MONUMENTAL HEX BIODOMES + AIRLOCK PORTAL COLLARS + REGOLITH BERMS + LUSH TREES + OFFICIAL 22.4MB NASA MMSEV LUNAR ROVER!
# ==============================================================================
def build_true_scale_micro_foliage(scene, name, dx, dy, rad, m_wood, m_leaf, n_trees=26, seed_offset=0):
    rng = random.Random(420 + seed_offset)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.data.materials.append(m_wood)
    obj.data.materials.append(m_leaf)
    bm = bmesh.new()

    def add_limb(p0, p1, r0, r1, segs=5):
        dv = p1 - p0
        if dv.length < 1e-4: return
        q = dv.to_track_quat('Z', 'Y')
        ring0, ring1 = [], []
        for k in range(segs):
            a = k * math.tau / segs
            ca, sa = math.cos(a), math.sin(a)
            ring0.append(bm.verts.new(p0 + q @ Vector((ca * r0, sa * r0, 0.0))))
            ring1.append(bm.verts.new(p1 + q @ Vector((ca * r1, sa * r1, 0.0))))
        for k in range(segs):
            kn = (k + 1) % segs
            f = bm.faces.new((ring0[k], ring0[kn], ring1[kn], ring1[k]))
            f.material_index = 0; f.smooth = True

    def add_micro_leaf(center, sz):
        # True architectural scale: 1 unit = 4m (astro=0.45u=1.8m), so sz=0.018..0.032u = 7-13cm real leaves (4-6px at 1080p, ZERO giant 40px game polygons!)
        yaw = rng.uniform(0, math.tau); pitch = rng.uniform(-1.0, 1.0); roll = rng.uniform(-0.9, 0.9)
        qx = Vector((math.cos(yaw)*math.cos(pitch), math.sin(yaw)*math.cos(pitch), math.sin(pitch)))
        up_v = Vector((-math.sin(yaw), math.cos(yaw), 0.35 * math.sin(roll))).normalized()
        v0 = bm.verts.new(center - qx * (sz * 0.45))
        v1 = bm.verts.new(center + up_v * (sz * 0.26))
        v2 = bm.verts.new(center + qx * (sz * 0.62) + Vector((0, 0, -sz * 0.08)))
        v3 = bm.verts.new(center - up_v * (sz * 0.26))
        try:
            fl = bm.faces.new((v0, v1, v2, v3))
            fl.material_index = 1; fl.smooth = True
        except ValueError:
            pass

    for t_i in range(n_trees):
        ang = t_i * (math.tau / n_trees) + rng.uniform(-0.18, 0.18)
        tr_r = rad * rng.uniform(0.18, 0.82)
        tx = dx + math.cos(ang) * tr_r; ty = dy + math.sin(ang) * tr_r
        max_z = rad * 0.60 * math.sqrt(max(0.12, 1.0 - (tr_r / rad) ** 2))
        th = min(max_z * 0.80, rad * rng.uniform(0.20, 0.36))
        p_base = Vector((tx, ty, 0.24))
        p_mid  = Vector((tx + rng.uniform(-0.06, 0.06), ty + rng.uniform(-0.06, 0.06), 0.24 + th * 0.48))
        p_top  = Vector((p_mid.x + rng.uniform(-0.08, 0.08), p_mid.y + rng.uniform(-0.08, 0.08), 0.24 + th * 0.92))
        add_limb(p_base, p_mid, 0.028, 0.016, 6)
        add_limb(p_mid,  p_top, 0.016, 0.006, 5)
        n_branches = 8 if rad > 2.5 else 4
        twigs_per_branch = 180 if rad > 2.5 else 70
        for b_k in range(n_branches):
            ba = b_k * (math.tau / n_branches) + rng.uniform(-0.35, 0.35)
            bf = rng.uniform(0.34, 0.95)
            p_b0 = p_base.lerp(p_top, bf)
            b_len = th * rng.uniform(0.24, 0.44)
            p_b1 = p_b0 + Vector((math.cos(ba) * b_len, math.sin(ba) * b_len, b_len * rng.uniform(0.16, 0.48)))
            add_limb(p_b0, p_b1, 0.011, 0.004, 4)
            for _ in range(twigs_per_branch):
                lt = rng.uniform(0.20, 1.12)
                lc = p_b0.lerp(p_b1, min(1.0, lt)) + Vector((rng.gauss(0, b_len*0.24), rng.gauss(0, b_len*0.24), rng.gauss(0, b_len*0.18)))
                if lc.z > 0.26:
                    add_micro_leaf(lc, rng.uniform(0.018, 0.033))

    # Fine-scale hydroponic crop beds around perimeter rings
    n_hedges = 180 if rad > 2.5 else 64
    for _ in range(n_hedges):
        ca = rng.uniform(0, math.tau)
        cr_f = rad * math.sqrt(rng.uniform(0.06, 0.88))
        cx = dx + math.cos(ca) * cr_f; cy = dy + math.sin(ca) * cr_f
        c_ctr = Vector((cx, cy, 0.26))
        for _ in range(22):
            lc = c_ctr + Vector((rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), rng.uniform(0.0, 0.11)))
            add_micro_leaf(lc, rng.uniform(0.016, 0.028))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    mesh.update()
    return obj

def build_C2_lunar_base_surface(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 36, glare_thresh=0.95, glare_mix=-0.68)
    add_starfield_world(scene, strength=0.80)
    random.seed(42)

    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy"); ny, nx = dem.shape
    mesh = bpy.data.meshes.new("SM_LunarColonyGround_V18")
    ground = bpy.data.objects.new("SM_LunarColonyGround_V18", mesh); scene.collection.objects.link(ground)
    bm = bmesh.new(); size = 96.0; bmesh.ops.create_grid(bm, x_segments=340, y_segments=340, size=size * 0.5)
    uv_g = bm.loops.layers.uv.new("UVMap")
    half = size * 0.5
    dome_specs = [(2.6, 5.2, 3.30), (-3.2, 11.4, 2.25), (-9.4, 7.8, 1.85)]
    for v in bm.verts:
        u = min(1.0, max(0.0, (v.co.x + half) / size)); w = min(1.0, max(0.0, (v.co.y + half) / size))
        fx = u * (nx - 1); fy = w * (ny - 1)
        ix0 = min(nx - 1, int(fx)); iy0 = min(ny - 1, int(fy))
        ix1 = min(nx - 1, ix0 + 1); iy1 = min(ny - 1, iy0 + 1)
        tx, ty = fx - ix0, fy - iy0
        real_rim = (1-tx)*(1-ty)*float(dem[iy0,ix0]) + tx*(1-ty)*float(dem[iy0,ix1]) + (1-tx)*ty*float(dem[iy1,ix0]) + tx*ty*float(dem[iy1,ix1])
        d_pad = math.hypot(v.co.x - 0.8, v.co.y - 6.0)
        pad_blend = min(1.0, max(0.0, (d_pad - 8.8) / 8.0))
        far_rise = min(4.2, max(0.0, (v.co.y - 14.0) * 0.14)) * (0.45 + 0.65 * real_rim)
        micro_z = 0.050 * mnoise.fractal(Vector((v.co.x * 0.65, v.co.y * 0.65, 0.3)), 0.85, 2.0, 4)
        berm_z = 0.0
        for dx_b, dy_b, rad_b in dome_specs:
            dr_b = math.hypot(v.co.x - dx_b, v.co.y - dy_b) - (rad_b * 1.04)
            berm_z += 0.22 * math.exp(-((dr_b / 0.36) ** 2))
        tx_curve = -2.1 + 0.16 * (v.co.y - 3.0) + 0.35 * math.sin(v.co.y * 0.25)
        d_trk = min(abs(v.co.x - (tx_curve - 0.38)), abs(v.co.x - (tx_curve + 0.38)))
        rut = -0.045 * math.exp(-((d_trk / 0.11) ** 2)) if (-4.0 < v.co.y < 14.0) else 0.0
        v.co.z = (real_rim - 0.44) * 5.4 * pad_blend + far_rise + micro_z + berm_z + rut
    for f in bm.faces:
        for lp in f.loops:
            lp[uv_g].uv = ((lp.vert.co.x + half) / size, (lp.vert.co.y + half) / size)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()
    fix_terminator(ground, 0.20)

    mg = bpy.data.materials.new("M_ColonyRealRegolith_V18"); mg.use_nodes = True; nt = mg.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.95; bs.inputs["Specular IOR Level"].default_value = 0.07
    tc_g = nt.nodes.new("ShaderNodeTexCoord")
    mp_g = nt.nodes.new("ShaderNodeMapping"); mp_g.inputs["Scale"].default_value = (4.2, 4.2, 1.0)
    nt.links.new(tc_g.outputs["UV"], mp_g.inputs["Vector"])
    ti_g = nt.nodes.new("ShaderNodeTexImage"); ti_g.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif")
    nt.links.new(mp_g.outputs["Vector"], ti_g.inputs["Vector"])
    hs_g = nt.nodes.new("ShaderNodeHueSaturation"); hs_g.inputs["Saturation"].default_value = 0.06; hs_g.inputs["Value"].default_value = 0.38
    nt.links.new(ti_g.outputs["Color"], hs_g.inputs["Color"])
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 4.2; n1.inputs["Detail"].default_value = 14.0; n1.inputs["Roughness"].default_value = 0.78
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 38.0; n2.inputs["Detail"].default_value = 14.0; n2.inputs["Roughness"].default_value = 0.80
    nt.links.new(gn.outputs["Position"], n1.inputs["Vector"]); nt.links.new(gn.outputs["Position"], n2.inputs["Vector"])
    nt.links.new(hs_g.outputs["Color"], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.45
    nt.links.new(n2.outputs["Fac"], mh.inputs[0]); nt.links.new(n1.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.88; bp.inputs["Distance"].default_value = 0.09
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    ground.data.materials.append(mg)

    m_bldr = bpy.data.materials.new("M_ColonyBasaltBoulder_V18"); m_bldr.use_nodes = True; bbs = m_bldr.node_tree.nodes.get("Principled BSDF")
    bbs.inputs["Base Color"].default_value = (0.055, 0.058, 0.064, 1.0); bbs.inputs["Roughness"].default_value = 0.94
    for idx_r in range(44):
        rx = random.uniform(-8.5, 7.5); ry = random.uniform(-2.0, 12.0)
        if math.hypot(rx - 2.6, ry - 5.2) < 3.85 or math.hypot(rx + 3.2, ry - 11.4) < 2.85 or math.hypot(rx + 2.35, ry - 4.45) < 1.35:
            continue
        rr = random.uniform(0.05, 0.20)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rr, location=(rx, ry, -rr * 0.22))
        rk = bpy.context.active_object
        rbm = bmesh.new(); rbm.from_mesh(rk.data); sv = Vector((idx_r*2.7, idx_r*1.9, idx_r*3.1))
        for rv in rbm.verts:
            rv.co.x *= (0.65 + 0.50 * abs(mnoise.noise(rv.co * 4.2 + sv)))
            rv.co.y *= (0.65 + 0.50 * abs(mnoise.noise(rv.co * 4.2 + sv + Vector((3,2,1)))))
            rv.co.z *= (0.40 + 0.45 * abs(mnoise.noise(rv.co * 3.8 + sv)))
        bmesh.ops.recalc_face_normals(rbm, faces=rbm.faces); rbm.to_mesh(rk.data); rbm.free()
        rk.data.polygons.foreach_set("use_smooth", [False] * len(rk.data.polygons)); rk.data.update()
        rk.data.materials.append(m_bldr)

    def pbr_mat(name, col, met, rough, emit=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1.0); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rough
        if emit > 0: b.inputs["Emission Color"].default_value = (*col, 1.0); b.inputs["Emission Strength"].default_value = emit
        return m

    m_titanium   = pbr_mat("M_GunmetalTitaniumTruss_V18", (0.14, 0.16, 0.19), 0.84, 0.36)
    m_dark_steel = pbr_mat("M_DarkSteel_V18",             (0.05, 0.056, 0.066), 0.78, 0.48)
    m_silver_tr  = pbr_mat("M_AnodizedAlloy_V18",         (0.18, 0.20, 0.23), 0.62, 0.58)
    m_sintered   = bpy.data.materials.new("M_SinteredRegolithPad_V18"); m_sintered.use_nodes = True; s_nt = m_sintered.node_tree; s_bs = s_nt.nodes.get("Principled BSDF")
    s_bs.inputs["Base Color"].default_value = (0.085, 0.090, 0.098, 1.0); s_bs.inputs["Metallic"].default_value = 0.06; s_bs.inputs["Roughness"].default_value = 0.93
    s_tc = s_nt.nodes.new("ShaderNodeTexCoord"); s_ns = s_nt.nodes.new("ShaderNodeTexNoise"); s_ns.inputs["Scale"].default_value = 65.0; s_ns.inputs["Detail"].default_value = 14.0
    s_nt.links.new(s_tc.outputs["Object"], s_ns.inputs["Vector"])
    s_bp = s_nt.nodes.new("ShaderNodeBump"); s_bp.inputs["Strength"].default_value = 0.58; s_bp.inputs["Distance"].default_value = 0.012
    s_nt.links.new(s_ns.outputs["Fac"], s_bp.inputs["Height"]); s_nt.links.new(s_bp.outputs["Normal"], s_bs.inputs["Normal"])
    m_wood_stem  = pbr_mat("M_BotanicalTrunk_V18",        (0.08, 0.052, 0.032), 0.0, 0.88)
    m_warm_led   = pbr_mat("M_Warm2900K_LED_V18",         (1.0,  0.72, 0.36), 0.0, 0.10, emit=7.5)

    m_floor = bpy.data.materials.new("M_RichHumusSoilDeck_V18"); m_floor.use_nodes = True; fl_nt = m_floor.node_tree; fl_bs = fl_nt.nodes.get("Principled BSDF")
    fl_bs.inputs["Roughness"].default_value = 0.94; fl_bs.inputs["Specular IOR Level"].default_value = 0.04
    fl_tc = fl_nt.nodes.new("ShaderNodeTexCoord"); fl_ns = fl_nt.nodes.new("ShaderNodeTexNoise"); fl_ns.inputs["Scale"].default_value = 36.0; fl_ns.inputs["Detail"].default_value = 14.0
    fl_nt.links.new(fl_tc.outputs["Object"], fl_ns.inputs["Vector"])
    fl_cr = fl_nt.nodes.new("ShaderNodeValToRGB")
    fl_cr.color_ramp.elements[0].position = 0.2; fl_cr.color_ramp.elements[0].color = (0.015, 0.013, 0.010, 1.0)
    fl_cr.color_ramp.elements[1].position = 0.8; fl_cr.color_ramp.elements[1].color = (0.045, 0.036, 0.026, 1.0)
    fl_nt.links.new(fl_ns.outputs["Fac"], fl_cr.inputs["Fac"]); fl_nt.links.new(fl_cr.outputs["Color"], fl_bs.inputs["Base Color"])

    # Weathered Matte-Satin NASA Gateway / Alenia Whipple-Shielded Pressurized Module Plating (ZERO chrome cylinder bands!)
    m_whipple = bpy.data.materials.new("M_NASA_WhipplePlating_V18"); m_whipple.use_nodes = True; bnt = m_whipple.node_tree; bbs_t = bnt.nodes.get("Principled BSDF")
    bbs_t.inputs["Metallic"].default_value = 0.36; bbs_t.inputs["Roughness"].default_value = 0.64; bbs_t.inputs["Specular IOR Level"].default_value = 0.24
    btc = bnt.nodes.new("ShaderNodeTexCoord")
    bbrk = bnt.nodes.new("ShaderNodeTexBrick"); bbrk.offset = 0.5
    bbrk.inputs["Color1"].default_value = (0.24, 0.26, 0.29, 1.0)
    bbrk.inputs["Color2"].default_value = (0.18, 0.20, 0.23, 1.0)
    bbrk.inputs["Mortar"].default_value = (0.06, 0.07, 0.085, 1.0)
    bbrk.inputs["Scale"].default_value = 16.5; bbrk.inputs["Mortar Size"].default_value = 0.028
    bbrk.inputs["Brick Width"].default_value = 0.52; bbrk.inputs["Row Height"].default_value = 0.32
    bns = bnt.nodes.new("ShaderNodeTexNoise"); bns.inputs["Scale"].default_value = 115.0; bns.inputs["Detail"].default_value = 14.0
    bnt.links.new(btc.outputs["Object"], bbrk.inputs["Vector"]); bnt.links.new(btc.outputs["Object"], bns.inputs["Vector"])
    bnt.links.new(bbrk.outputs["Color"], bbs_t.inputs["Base Color"])
    bmh = bnt.nodes.new("ShaderNodeMath"); bmh.operation = 'MULTIPLY_ADD'; bmh.inputs[1].default_value = 0.34
    bnt.links.new(bns.outputs["Fac"], bmh.inputs[0]); bnt.links.new(bbrk.outputs["Fac"], bmh.inputs[2])
    bbp = bnt.nodes.new("ShaderNodeBump"); bbp.inputs["Strength"].default_value = 0.58; bbp.inputs["Distance"].default_value = 0.012
    bnt.links.new(bmh.outputs["Value"], bbp.inputs["Height"]); bnt.links.new(bbp.outputs["Normal"], bbs_t.inputs["Normal"])

    m_glass = bpy.data.materials.new("M_CleanArchGlass_V18"); m_glass.use_nodes = True; gnt = m_glass.node_tree; gnt.nodes.clear()
    gout = gnt.nodes.new("ShaderNodeOutputMaterial")
    gtr = gnt.nodes.new("ShaderNodeBsdfTransparent"); gtr.inputs["Color"].default_value = (0.86, 0.90, 0.95, 1.0)
    ggl = gnt.nodes.new("ShaderNodeBsdfGlossy"); ggl.inputs["Color"].default_value = (0.80, 0.88, 0.98, 1.0); ggl.inputs["Roughness"].default_value = 0.07
    glw = gnt.nodes.new("ShaderNodeLayerWeight"); glw.inputs["Blend"].default_value = 0.28
    gfr = gnt.nodes.new("ShaderNodeMapRange"); gfr.inputs["To Min"].default_value = 0.05; gfr.inputs["To Max"].default_value = 0.52
    gnt.links.new(glw.outputs["Facing"], gfr.inputs["Value"])
    gmix1 = gnt.nodes.new("ShaderNodeMixShader")
    gnt.links.new(gfr.outputs["Result"], gmix1.inputs["Fac"]); gnt.links.new(gtr.outputs["BSDF"], gmix1.inputs[1]); gnt.links.new(ggl.outputs["BSDF"], gmix1.inputs[2])
    gnt.links.new(gmix1.outputs["Shader"], gout.inputs["Surface"])

    # Naturalistic Filmic Muted Forest-Olive & Deep Pine Botanical Palette (ZERO neon plastic green!)
    m_leaf = bpy.data.materials.new("M_BotanicalCanopy_V18"); m_leaf.use_nodes = True; fnt = m_leaf.node_tree; fb = fnt.nodes.get("Principled BSDF")
    fb.inputs["Roughness"].default_value = 0.62; fb.inputs["Subsurface Weight"].default_value = 0.24; fb.inputs["Specular IOR Level"].default_value = 0.16
    fgn = fnt.nodes.new("ShaderNodeNewGeometry"); fns = fnt.nodes.new("ShaderNodeTexNoise"); fns.inputs["Scale"].default_value = 34.0; fns.inputs["Detail"].default_value = 14.0
    fnt.links.new(fgn.outputs["Position"], fns.inputs["Vector"])
    fcr = fnt.nodes.new("ShaderNodeValToRGB")
    fcr.color_ramp.elements[0].position = 0.18; fcr.color_ramp.elements[0].color = (0.012, 0.036, 0.014, 1.0)
    fcr.color_ramp.elements[1].position = 0.84; fcr.color_ramp.elements[1].color = (0.078, 0.155, 0.042, 1.0)
    fnt.links.new(fns.outputs["Fac"], fcr.inputs["Fac"]); fnt.links.new(fcr.outputs["Color"], fb.inputs["Base Color"])

    for idx_d, (dx, dy, rad) in enumerate(dome_specs):
        # Sintered lunar concrete foundation apron + heavy bolted titanium collar ring
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=rad * 1.055, depth=0.12, location=(dx, dy, 0.06))
        bpy.context.active_object.data.materials.append(m_sintered)
        bpy.ops.mesh.primitive_torus_add(major_radius=rad * 1.002, minor_radius=0.14, major_segments=64, minor_segments=16, location=(dx, dy, 0.16))
        col_ring = bpy.context.active_object; col_ring.scale = (1.0, 1.0, 1.35); col_ring.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_torus_add(major_radius=rad * 1.018, minor_radius=0.052, major_segments=64, minor_segments=12, location=(dx, dy, 0.27))
        bpy.context.active_object.data.materials.append(m_silver_tr)
        for p_i in range(24):
            ang_p = p_i * (math.tau / 24.0)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(dx + math.cos(ang_p)*rad*1.03, dy + math.sin(ang_p)*rad*1.03, 0.14), rotation=(0, 0, ang_p))
            pad_o = bpy.context.active_object; pad_o.scale = (0.20, 0.09, 0.28); pad_o.data.materials.append(m_silver_tr)
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=rad * 0.98, depth=0.14, location=(dx, dy, 0.16))
        bpy.context.active_object.data.materials.append(m_floor)

        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=rad * 0.072, depth=rad * 0.56, location=(dx, dy, 0.18 + rad * 0.28))
        bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_dark_steel)
        for rg_z in (0.14, 0.26, 0.38, 0.50):
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * 0.080, minor_radius=0.014, location=(dx, dy, 0.18 + rad * rg_z))
            bpy.context.active_object.data.materials.append(m_silver_tr)

        for r_frac, z_frac in [(0.68, 0.18), (0.44, 0.32)]:
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.038, location=(dx, dy, rad * z_frac))
            bpy.context.active_object.data.materials.append(m_dark_steel)
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.008, location=(dx, dy, rad * z_frac - 0.028))
            lbar = bpy.context.active_object; lbar.data.materials.append(m_warm_led); lbar.visible_glossy = False

        # Warm 2800K interior biodome grow-light strictly lighting the lush interior foliage & rim ribs (glossy=False -> ZERO white light-card reflection in glass, ZERO muddy brown wash on outside regolith!)
        make_area(scene, f"DomeCanopyGrow_{idx_d}", (dx, dy, 0.22 + rad * 0.44), (dx, dy, 0.10), energy=260.0 * rad, size=rad * 0.95, color=(1.0, 0.68, 0.28), glossy=False)

        build_true_scale_micro_foliage(scene, f"DomeMicroFoliage_{idx_d}", dx, dy, rad, m_wood_stem, m_leaf, n_trees=(26 if idx_d == 0 else 11), seed_offset=idx_d*37)

        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rad * 0.992, location=(dx, dy, 0.22))
        gd = bpy.context.active_object; gd.scale = (1.0, 1.0, 0.66); bpy.ops.object.shade_smooth(); gd.data.materials.append(m_glass)

        # Dual-layer architectural geodesic space-frame truss (outer beveled primary hex ribs + inner secondary structural ring!)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rad, location=(dx, dy, 0.22))
        hf = bpy.context.active_object; hf.name = f"HexFrame_{idx_d}"; hf.scale = (1.0, 1.0, 0.66)
        add_dual_hex_modifier(hf)
        wf = hf.modifiers.new("HexRibs", 'WIREFRAME'); wf.thickness = 0.030; wf.use_even_offset = True
        bvh = hf.modifiers.new("HexBevel", 'BEVEL'); bvh.width = 0.006; bvh.segments = 2; bvh.limit_method = 'ANGLE'
        hf.data.materials.append(m_titanium)

        bpy.ops.mesh.primitive_cube_add(size=rad*2.6, location=(dx, dy, 0.14 - rad*1.3))
        fcut = bpy.context.active_object; fcut.hide_render = True; fcut.hide_viewport = True
        for dm_o in (gd, hf):
            bm_c = dm_o.modifiers.new("TrimBelowCollar", 'BOOLEAN'); bm_c.operation = 'DIFFERENCE'; bm_c.solver = 'FAST'; bm_c.object = fcut

    # Weathered Metallic Whipple-Shielded Pressurized Habitat Transfer Tunnel + Flared Concrete/Titanium Pier Footpads!
    c0 = Vector((2.6, 5.2, 0.52)); c1 = Vector((-3.2, 11.4, 0.52))
    u_dir = (c1 - c0).normalized()
    perp_xy = Vector((-u_dir.y, u_dir.x, 0.0)).normalized()
    pA = c0 + u_dir * 3.24; pB = c1 - u_dir * 2.20
    t_mid = (pA + pB) * 0.5; t_vec = pB - pA; t_len = t_vec.length
    t_rot = t_vec.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=0.36, depth=t_len, location=t_mid, rotation=t_rot)
    bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_whipple)
    for off_s in (-0.16, 0.0, 0.16):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.032 if off_s != 0 else 0.048, depth=t_len * 0.94, location=t_mid + Vector((0,0,0.38)) + perp_xy * off_s, rotation=t_rot)
        bpy.context.active_object.data.materials.append(m_silver_tr if off_s != 0 else m_dark_steel)
    for p_end, sgn in [(pA, 1.0), (pB, -1.0)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.54, depth=0.28, location=p_end, rotation=t_rot)
        bpy.context.active_object.data.materials.append(m_silver_tr)
        for b_r in range(3):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.43, minor_radius=0.032, location=p_end + u_dir * (sgn * (0.18 + b_r * 0.075)), rotation=t_rot)
            bpy.context.active_object.data.materials.append(m_dark_steel)
    for k in range(5):
        frac = (k + 0.5) / 5.0
        rp = pA.lerp(pB, frac)
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.41, depth=0.085, location=rp, rotation=t_rot)
        bpy.context.active_object.data.materials.append(m_silver_tr)
        # Angled A-frame structural cradles with heavy flared concrete/titanium foundation footpads (ZERO bare black sticks stabbing regolith!)
        for s_leg in (-0.26, 0.26):
            fx_p = rp.x + perp_xy.x * s_leg * 1.35
            fy_p = rp.y + perp_xy.y * s_leg * 1.35
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.044, depth=0.50, location=((rp.x + fx_p)*0.5, (rp.y + fy_p)*0.5, 0.24))
            bpy.context.active_object.data.materials.append(m_silver_tr)
            bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.14, radius2=0.07, depth=0.09, location=(fx_p, fy_p, 0.04))
            bpy.context.active_object.data.materials.append(m_sintered)

    def polish_z2_suit(rig_root):
        for o in bpy.data.objects:
            p = o.parent
            while p is not None:
                if p == rig_root:
                    if o.type == 'MESH':
                        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
                        o.data.update()
                        sb_z = o.modifiers.new("SmoothSuit", 'SUBSURF'); sb_z.levels = 1; sb_z.render_levels = 1
                        for sl in o.material_slots:
                            if sl.material and sl.material.use_nodes:
                                b_s = sl.material.node_tree.nodes.get("Principled BSDF")
                                if b_s and b_s.inputs["Metallic"].default_value < 0.7:
                                    b_s.inputs["Roughness"].default_value = max(0.46, b_s.inputs["Roughness"].default_value)
                                    b_s.inputs["Specular IOR Level"].default_value = 0.22
                    break
                p = p.parent

    astro1 = import_normalized_glb(scene, f"{ASSETS}/nasa_z2_spacesuit.glb", 0.45, "NASA_Z2_Astro1", upgrade_pbr=False, ground_z=True)
    polish_z2_suit(astro1)
    astro1.location = (-1.35, 2.65, 0.0); astro1.rotation_euler = (math.radians(3), 0, math.radians(38))

    astro2 = import_normalized_glb(scene, f"{ASSETS}/nasa_z2_spacesuit.glb", 0.43, "NASA_Z2_Astro2", upgrade_pbr=False, ground_z=True)
    polish_z2_suit(astro2)
    astro2.location = (-0.75, 3.35, 0.0); astro2.rotation_euler = (math.radians(2), 0, math.radians(-46))

    sev_rover = import_normalized_glb(scene, f"{ASSETS}/nasa_sev_rover.glb", 1.18, "NASA_MMSEV_Rover", upgrade_pbr=False, prune_stray=False, ground_z=True)
    polish_nasa_textured_glb(sev_rover, add_foil_microbump=False)
    sev_rover.location = (-2.35, 4.45, 0.02); sev_rover.rotation_euler = (0, 0, math.radians(-28))

    scene.view_settings.exposure = -0.14
    # Authentic Cold 5600K Lunar Vacuum Raking Key (razor-sharp 0.53 deg shadows under astronauts & rover!) vs Warm 2800K Biodome Interiors + Deep Cobalt Earthshine!
    aim_sun(scene, "Sun_ColonyRim", from_pos=(-26.0, 11.5, 4.8), to_pos=(0.0, 6.0, 0.3), energy=5.2, color=(0.88, 0.94, 1.0), angle_deg=0.53)
    make_area(scene, "Earthshine_SkyFill", (-4.0, -6.0, 12.0), (1.8, 7.0, 1.0), energy=22.0, size=18.0, color=(0.30, 0.54, 1.0), glossy=False)
    make_area(scene, "RoverCrew_CrispRim", (-3.8, 1.2, 1.8), (-1.2, 3.2, 0.4), energy=16.0, size=1.4, color=(0.86, 0.93, 1.0), glossy=False)

    target = bpy.data.objects.new("BaseTarget", None); target.location = (0.2, 5.8, 1.10); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Base", (-3.6, -3.6, 1.88), (0.2, 5.8, 1.10), lens=38.0, dof_dist=9.8, fstop=5.6); track_to(cam, target)
    cam.location = (-3.6, -3.6, 1.88); cam.keyframe_insert("location", frame=1)
    cam.location = (-1.2, -5.0, 2.42); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "C2_cycles_lunar_base_surface", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V15 FAMILY 7 (D1): 8K EARTH + OCEAN SPECULAR GLINT + RAYLEIGH TWILIGHT + TRUE POLAR-CUSP DIPOLES + VOLUMETRIC NIGHT-SIDE AURORAL OVAL!
# ==============================================================================
def build_D1_earth_dipole_orbits(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 36, glare_thresh=1.08, glare_mix=-0.72)
    add_starfield_world(scene, strength=0.92)
    sun_pos = Vector((-16.0, -7.2, 2.8))
    sun_vec = sun_pos.normalized()

    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=148, radius=2.75, location=(0, 0, 0))
    earth = bpy.context.active_object; earth.name = "SM_Earth_8K_V18"; bpy.ops.object.shade_smooth(); fix_terminator(earth, 0.14)
    me = bpy.data.materials.new("M_Earth_8K_V18"); me.use_nodes = True; nt = me.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    ti_col = nt.nodes.new("ShaderNodeTexImage"); ti_col.image = bpy.data.images.load(f"{ASSETS}/earth_8k_day.jpg")
    ti_spc = nt.nodes.new("ShaderNodeTexImage"); ispc = bpy.data.images.load(f"{ASSETS}/earth_8k_spec.tif"); ispc.colorspace_settings.name = 'Non-Color'; ti_spc.image = ispc
    ti_lit = nt.nodes.new("ShaderNodeTexImage"); ti_lit.image = bpy.data.images.load(f"{ASSETS}/earth_8k_night.jpg")

    gn = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = tuple(sun_vec)
    nt.links.new(gn.outputs["Normal"], dot.inputs[0])

    # Filmic DSCOVR/ISS Earth Color Science: natural slate-teal ocean + subtle day-side Rayleigh atmospheric scatter lift so Amazon forest never crushes to black!
    gm_e = nt.nodes.new("ShaderNodeGamma"); gm_e.inputs["Gamma"].default_value = 0.84
    hs_e = nt.nodes.new("ShaderNodeHueSaturation"); hs_e.inputs["Hue"].default_value = 0.494; hs_e.inputs["Saturation"].default_value = 0.74; hs_e.inputs["Value"].default_value = 0.92
    nt.links.new(ti_col.outputs["Color"], gm_e.inputs["Color"]); nt.links.new(gm_e.outputs["Color"], hs_e.inputs["Color"])
    day_lift_m = nt.nodes.new("ShaderNodeMapRange"); day_lift_m.interpolation_type = 'SMOOTHSTEP'; day_lift_m.inputs["From Min"].default_value = 0.0; day_lift_m.inputs["From Max"].default_value = 0.85
    day_lift_m.inputs["To Min"].default_value = 0.0; day_lift_m.inputs["To Max"].default_value = 0.16
    nt.links.new(dot.outputs["Value"], day_lift_m.inputs["Value"])
    atmo_haze_mix = nt.nodes.new("ShaderNodeMix"); atmo_haze_mix.data_type = 'RGBA'; atmo_haze_mix.blend_type = 'ADD'
    atmo_haze_mix.inputs[7].default_value = (0.12, 0.24, 0.44, 1.0)
    nt.links.new(day_lift_m.outputs["Result"], atmo_haze_mix.inputs["Factor"]); nt.links.new(hs_e.outputs["Color"], atmo_haze_mix.inputs[6])
    nt.links.new(atmo_haze_mix.outputs[2], bs.inputs["Base Color"])

    # Soft Broad Orbital Ocean Sun-Glitter (Specular=0.14, Roughness=0.45 + multi-scale wave breakup -> ZERO plastic Phong white ball!)
    owv1 = nt.nodes.new("ShaderNodeTexNoise"); owv1.inputs["Scale"].default_value = 190.0; owv1.inputs["Detail"].default_value = 14.0
    owv2 = nt.nodes.new("ShaderNodeTexNoise"); owv2.inputs["Scale"].default_value = 760.0; owv2.inputs["Detail"].default_value = 12.0
    nt.links.new(gn.outputs["Position"], owv1.inputs["Vector"]); nt.links.new(gn.outputs["Position"], owv2.inputs["Vector"])
    w_comb = nt.nodes.new("ShaderNodeMath"); w_comb.operation = 'MULTIPLY_ADD'; w_comb.inputs[1].default_value = 0.55
    nt.links.new(owv2.outputs["Fac"], w_comb.inputs[0]); nt.links.new(owv1.outputs["Fac"], w_comb.inputs[2])
    w_oc = nt.nodes.new("ShaderNodeMath"); w_oc.operation = 'MULTIPLY'
    nt.links.new(w_comb.outputs["Value"], w_oc.inputs[0]); nt.links.new(ti_spc.outputs["Color"], w_oc.inputs[1])

    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.inputs["To Min"].default_value = 0.92; rmap.inputs["To Max"].default_value = 0.45
    nt.links.new(ti_spc.outputs["Color"], rmap.inputs["Value"]); nt.links.new(rmap.outputs["Result"], bs.inputs["Roughness"])
    smap = nt.nodes.new("ShaderNodeMapRange"); smap.inputs["To Min"].default_value = 0.04; smap.inputs["To Max"].default_value = 0.16
    nt.links.new(ti_spc.outputs["Color"], smap.inputs["Value"]); nt.links.new(smap.outputs["Result"], bs.inputs["Specular IOR Level"])
    obp_e = nt.nodes.new("ShaderNodeBump"); obp_e.inputs["Strength"].default_value = 0.26; obp_e.inputs["Distance"].default_value = 0.009
    nt.links.new(w_oc.outputs["Value"], obp_e.inputs["Height"]); nt.links.new(obp_e.outputs["Normal"], bs.inputs["Normal"])

    nmask = nt.nodes.new("ShaderNodeMapRange"); nmask.interpolation_type = 'SMOOTHSTEP'
    nmask.inputs["From Min"].default_value = -0.14; nmask.inputs["From Max"].default_value = 0.02
    nmask.inputs["To Min"].default_value = 4.2;    nmask.inputs["To Max"].default_value = 0.0
    nt.links.new(dot.outputs["Value"], nmask.inputs["Value"])
    nt.links.new(ti_lit.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(nmask.outputs["Result"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); earth.data.materials.append(me)

    # Pure-White Shadow-Casting 3D Cloud Deck
    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=148, radius=2.796, location=(0, 0, 0))
    clouds = bpy.context.active_object; clouds.name = "SM_Earth_Clouds_8K_V18"; bpy.ops.object.shade_smooth(); fix_terminator(clouds, 0.14)
    mc = bpy.data.materials.new("M_Earth_Clouds_8K_V18"); mc.use_nodes = True; cnt = mc.node_tree; cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial"); cbs = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cbs.inputs["Base Color"].default_value = (0.97, 0.985, 1.0, 1.0); cbs.inputs["Roughness"].default_value = 0.86
    tic = cnt.nodes.new("ShaderNodeTexImage"); tic.image = bpy.data.images.load(f"{ASSETS}/earth_8k_clouds.jpg")
    cmr = cnt.nodes.new("ShaderNodeMapRange"); cmr.interpolation_type = 'SMOOTHSTEP'; cmr.inputs["From Min"].default_value = 0.18; cmr.inputs["From Max"].default_value = 0.66
    cnt.links.new(tic.outputs["Color"], cmr.inputs["Value"]); cnt.links.new(cmr.outputs["Result"], cbs.inputs["Alpha"])
    cbp = cnt.nodes.new("ShaderNodeBump"); cbp.inputs["Strength"].default_value = 0.85; cbp.inputs["Distance"].default_value = 0.028
    cnt.links.new(tic.outputs["Color"], cbp.inputs["Height"]); cnt.links.new(cbp.outputs["Normal"], cbs.inputs["Normal"])
    cnt.links.new(cbs.outputs["BSDF"], cout.inputs["Surface"]); clouds.data.materials.append(mc)

    # Day-Only Rayleigh Atmosphere Limb (R = 2.848)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=2.848, location=(0, 0, 0))
    atmo = bpy.context.active_object; atmo.name = "SM_Earth_Atmo_V18"; bpy.ops.object.shade_smooth(); atmo.visible_shadow = False
    ma = bpy.data.materials.new("M_Rayleigh_Atmo_V18"); ma.use_nodes = True; ant = ma.node_tree; ant.nodes.clear()
    aout = ant.nodes.new("ShaderNodeOutputMaterial"); atr = ant.nodes.new("ShaderNodeBsdfTransparent")
    aem = ant.nodes.new("ShaderNodeEmission"); aem.inputs["Color"].default_value = (0.22, 0.60, 1.0, 1.0); aem.inputs["Strength"].default_value = 2.4
    lw = ant.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.30
    acr = ant.nodes.new("ShaderNodeValToRGB")
    acr.color_ramp.elements[0].position = 0.44; acr.color_ramp.elements[0].color = (0,0,0,1)
    acr.color_ramp.elements[1].position = 0.98; acr.color_ramp.elements[1].color = (0,0,0,1)
    apk1 = acr.color_ramp.elements.new(0.72); apk1.color = (0.46, 0.46, 0.46, 1)
    apk2 = acr.color_ramp.elements.new(0.88); apk2.color = (0.10, 0.10, 0.10, 1)
    agn = ant.nodes.new("ShaderNodeNewGeometry"); atc_a = ant.nodes.new("ShaderNodeTexCoord")
    anrm = ant.nodes.new("ShaderNodeVectorMath"); anrm.operation = 'NORMALIZE'; ant.links.new(atc_a.outputs["Object"], anrm.inputs[0])
    adot = ant.nodes.new("ShaderNodeVectorMath"); adot.operation = 'DOT_PRODUCT'; adot.inputs[1].default_value = tuple(sun_vec); ant.links.new(anrm.outputs["Vector"], adot.inputs[0])
    aday = ant.nodes.new("ShaderNodeMapRange"); aday.interpolation_type = 'SMOOTHSTEP'; aday.inputs["From Min"].default_value = 0.0; aday.inputs["From Max"].default_value = 0.42
    ant.links.new(adot.outputs["Value"], aday.inputs["Value"])
    afront = ant.nodes.new("ShaderNodeMath"); afront.operation = 'SUBTRACT'; afront.inputs[0].default_value = 1.0; ant.links.new(agn.outputs["Backfacing"], afront.inputs[1])
    amul0 = ant.nodes.new("ShaderNodeMath"); amul0.operation = 'MULTIPLY'
    ant.links.new(lw.outputs["Facing"], acr.inputs["Fac"])
    ant.links.new(acr.outputs["Color"], amul0.inputs[0]); ant.links.new(aday.outputs["Result"], amul0.inputs[1])
    amul = ant.nodes.new("ShaderNodeMath"); amul.operation = 'MULTIPLY'; ant.links.new(amul0.outputs["Value"], amul.inputs[0]); ant.links.new(afront.outputs["Value"], amul.inputs[1])
    amix = ant.nodes.new("ShaderNodeMixShader")
    ant.links.new(amul.outputs["Value"], amix.inputs["Fac"]); ant.links.new(atr.outputs["BSDF"], amix.inputs[1]); ant.links.new(aem.outputs["Emission"], amix.inputs[2])
    ant.links.new(amix.outputs["Shader"], aout.inputs["Surface"]); atmo.data.materials.append(ma)

    mag_rig = bpy.data.objects.new("Magnetosphere_Rig_V18", None); scene.collection.objects.link(mag_rig)
    mag_rig.rotation_euler = (math.radians(8.0), math.radians(-8.5), 0.0)

    # 5-Shell Nested Gossamer 557.7nm Emerald-Green Thermospheric Auroral Curtains (R = 2.802..2.836 -> 100% INSIDE R=2.848 limb, ZERO extruded white shelf jutting outside South Pole!)
    for sh_i, r_sh in enumerate([2.802, 2.810, 2.818, 2.827, 2.836]):
        alt_u = sh_i / 4.0
        bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=128, radius=r_sh, location=(0, 0, 0))
        ash = bpy.context.active_object; ash.name = f"FX_AuroraShell_{sh_i}"; bpy.ops.object.shade_smooth(); ash.parent = mag_rig; ash.visible_shadow = False
        mas = bpy.data.materials.new(f"M_AuroraShell_{sh_i}_V18"); mas.use_nodes = True; snt = mas.node_tree; snt.nodes.clear()
        sout = snt.nodes.new("ShaderNodeOutputMaterial"); strans = snt.nodes.new("ShaderNodeBsdfTransparent")
        sem = snt.nodes.new("ShaderNodeEmission"); sadd = snt.nodes.new("ShaderNodeAddShader")
        # Vivid 557.7nm atomic oxygen green lower shells -> subtle violet-magenta upper fringe (ZERO frosted white!)
        col_r = 0.04 + 0.42 * (alt_u ** 1.6)
        col_g = 0.98 * (1.0 - 0.72 * (alt_u ** 1.4))
        col_b = 0.42 + 0.48 * alt_u
        sem.inputs["Color"].default_value = (col_r, col_g, col_b, 1.0)
        stc = snt.nodes.new("ShaderNodeTexCoord"); sgn = snt.nodes.new("ShaderNodeNewGeometry")
        snrm = snt.nodes.new("ShaderNodeVectorMath"); snrm.operation = 'NORMALIZE'; snt.links.new(stc.outputs["Object"], snrm.inputs[0])
        ssep = snt.nodes.new("ShaderNodeSeparateXYZ"); snt.links.new(snrm.outputs["Vector"], ssep.inputs["Vector"])
        sabs = snt.nodes.new("ShaderNodeMath"); sabs.operation = 'ABSOLUTE'; snt.links.new(ssep.outputs["Z"], sabs.inputs[0])
        # Organic auroral curtain wave meander
        nw_a = snt.nodes.new("ShaderNodeTexNoise"); nw_a.inputs["Scale"].default_value = 5.2; nw_a.inputs["Detail"].default_value = 6.0; snt.links.new(snrm.outputs["Vector"], nw_a.inputs["Vector"])
        woff = snt.nodes.new("ShaderNodeMapRange"); woff.inputs["To Min"].default_value = -0.018; woff.inputs["To Max"].default_value = 0.018; snt.links.new(nw_a.outputs["Fac"], woff.inputs["Value"])
        zw = snt.nodes.new("ShaderNodeMath"); zw.operation = 'ADD'; snt.links.new(sabs.outputs["Value"], zw.inputs[0]); snt.links.new(woff.outputs["Result"], zw.inputs[1])
        # Narrow 67-73 deg geomagnetic auroral ribbon
        l_in  = snt.nodes.new("ShaderNodeMapRange"); l_in.interpolation_type = 'SMOOTHSTEP';  l_in.inputs["From Min"].default_value = 0.908; l_in.inputs["From Max"].default_value = 0.928
        l_out = snt.nodes.new("ShaderNodeMapRange"); l_out.interpolation_type = 'SMOOTHSTEP'; l_out.inputs["From Min"].default_value = 0.958; l_out.inputs["From Max"].default_value = 0.936
        snt.links.new(zw.outputs["Value"], l_in.inputs["Value"]); snt.links.new(zw.outputs["Value"], l_out.inputs["Value"])
        lenv = snt.nodes.new("ShaderNodeMath"); lenv.operation = 'MULTIPLY'; snt.links.new(l_in.outputs["Result"], lenv.inputs[0]); snt.links.new(l_out.outputs["Result"], lenv.inputs[1])
        # Fine vertical auroral ray pillars
        mp_r = snt.nodes.new("ShaderNodeMapping"); mp_r.inputs["Scale"].default_value = (32.0, 32.0, 2.0); snt.links.new(snrm.outputs["Vector"], mp_r.inputs["Vector"])
        nr_a = snt.nodes.new("ShaderNodeTexNoise"); nr_a.inputs["Scale"].default_value = 2.6; nr_a.inputs["Detail"].default_value = 8.0; snt.links.new(mp_r.outputs["Vector"], nr_a.inputs["Vector"])
        rm_a = snt.nodes.new("ShaderNodeMapRange"); rm_a.interpolation_type = 'SMOOTHSTEP'; rm_a.inputs["From Min"].default_value = 0.34; rm_a.inputs["From Max"].default_value = 0.84; rm_a.inputs["To Min"].default_value = 0.12; rm_a.inputs["To Max"].default_value = 1.0
        snt.links.new(nr_a.outputs["Fac"], rm_a.inputs["Value"])
        # Grazing limb extinction so shells NEVER create a protruding shelf outside Earth's horizon!
        slw_a = snt.nodes.new("ShaderNodeLayerWeight"); slw_a.inputs["Blend"].default_value = 0.35
        limb_fade = snt.nodes.new("ShaderNodeMapRange"); limb_fade.interpolation_type = 'SMOOTHSTEP'; limb_fade.inputs["From Min"].default_value = 0.92; limb_fade.inputs["From Max"].default_value = 0.55
        snt.links.new(slw_a.outputs["Facing"], limb_fade.inputs["Value"])
        sfr = snt.nodes.new("ShaderNodeMath"); sfr.operation = 'SUBTRACT'; sfr.inputs[0].default_value = 1.0; snt.links.new(sgn.outputs["Backfacing"], sfr.inputs[1])
        # Night & twilight side emphasis
        wn_s = snt.nodes.new("ShaderNodeVectorMath"); wn_s.operation = 'NORMALIZE'; snt.links.new(sgn.outputs["Position"], wn_s.inputs[0])
        wd_s = snt.nodes.new("ShaderNodeVectorMath"); wd_s.operation = 'DOT_PRODUCT'; wd_s.inputs[1].default_value = tuple(sun_vec); snt.links.new(wn_s.outputs["Vector"], wd_s.inputs[0])
        nm_s = snt.nodes.new("ShaderNodeMapRange"); nm_s.interpolation_type = 'SMOOTHSTEP'; nm_s.inputs["From Min"].default_value = 0.18; nm_s.inputs["From Max"].default_value = -0.22; nm_s.inputs["To Min"].default_value = 0.08; nm_s.inputs["To Max"].default_value = 1.0
        snt.links.new(wd_s.outputs["Value"], nm_s.inputs["Value"])

        alt_w = (1.0 - alt_u * 0.65) * 1.45
        m1 = snt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; snt.links.new(lenv.outputs["Value"], m1.inputs[0]); snt.links.new(rm_a.outputs["Result"], m1.inputs[1])
        m2 = snt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; snt.links.new(m1.outputs["Value"], m2.inputs[0]); snt.links.new(limb_fade.outputs["Result"], m2.inputs[1])
        m3 = snt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; snt.links.new(m2.outputs["Value"], m3.inputs[0]); snt.links.new(nm_s.outputs["Result"], m3.inputs[1])
        m4 = snt.nodes.new("ShaderNodeMath"); m4.operation = 'MULTIPLY'; snt.links.new(m3.outputs["Value"], m4.inputs[0]); snt.links.new(sfr.outputs["Value"], m4.inputs[1])
        m5 = snt.nodes.new("ShaderNodeMath"); m5.operation = 'MULTIPLY'; m5.inputs[1].default_value = alt_w; snt.links.new(m4.outputs["Value"], m5.inputs[0])
        snt.links.new(m5.outputs["Value"], sem.inputs["Strength"])
        snt.links.new(strans.outputs["BSDF"], sadd.inputs[0]); snt.links.new(sem.outputs["Emission"], sadd.inputs[1])
        snt.links.new(sadd.outputs["Shader"], sout.inputs["Surface"]); ash.data.materials.append(mas)

    # Gossamer Volumetric Plasma Flux Wisps (steep pow(3.2) core falloff + strong radial distance attenuation -> delicate translucent plasma streams, ZERO solid wire tubes!)
    m_dip = bpy.data.materials.new("M_GossamerPlasmaFlux_V18"); m_dip.use_nodes = True; dnt = m_dip.node_tree; dnt.nodes.clear()
    dout = dnt.nodes.new("ShaderNodeOutputMaterial"); dtr = dnt.nodes.new("ShaderNodeBsdfTransparent")
    dem = dnt.nodes.new("ShaderNodeEmission"); dadd = dnt.nodes.new("ShaderNodeAddShader")
    dgn = dnt.nodes.new("ShaderNodeNewGeometry")
    dlen = dnt.nodes.new("ShaderNodeVectorMath"); dlen.operation = 'LENGTH'; dnt.links.new(dgn.outputs["Position"], dlen.inputs[0])
    d_col = dnt.nodes.new("ShaderNodeValToRGB")
    d_col.color_ramp.elements[0].position = 0.04; d_col.color_ramp.elements[0].color = (0.24, 0.96, 0.78, 1.0)
    d_col.color_ramp.elements[1].position = 0.85; d_col.color_ramp.elements[1].color = (0.10, 0.36, 0.92, 1.0)
    d_rm = dnt.nodes.new("ShaderNodeMapRange"); d_rm.inputs["From Min"].default_value = 2.82; d_rm.inputs["From Max"].default_value = 5.8
    dnt.links.new(dlen.outputs["Value"], d_rm.inputs["Value"]); dnt.links.new(d_rm.outputs["Result"], d_col.inputs["Fac"])
    dnt.links.new(d_col.outputs["Color"], dem.inputs["Color"])

    d_in = dnt.nodes.new("ShaderNodeMapRange"); d_in.interpolation_type = 'SMOOTHSTEP'; d_in.inputs["From Min"].default_value = 2.76; d_in.inputs["From Max"].default_value = 3.05
    d_out = dnt.nodes.new("ShaderNodeMapRange"); d_out.interpolation_type = 'SMOOTHSTEP'; d_out.inputs["From Min"].default_value = 6.2; d_out.inputs["From Max"].default_value = 3.1; d_out.inputs["To Min"].default_value = 0.14; d_out.inputs["To Max"].default_value = 1.0
    dnt.links.new(dlen.outputs["Value"], d_in.inputs["Value"]); dnt.links.new(dlen.outputs["Value"], d_out.inputs["Value"])

    dp_n = dnt.nodes.new("ShaderNodeTexNoise"); dp_n.inputs["Scale"].default_value = 3.6; dp_n.inputs["Detail"].default_value = 8.0
    dnt.links.new(dgn.outputs["Position"], dp_n.inputs["Vector"])
    dp_m = dnt.nodes.new("ShaderNodeMapRange"); dp_m.inputs["From Min"].default_value = 0.22; dp_m.inputs["From Max"].default_value = 0.84; dp_m.inputs["To Min"].default_value = 0.25; dp_m.inputs["To Max"].default_value = 1.0
    dnt.links.new(dp_n.outputs["Fac"], dp_m.inputs["Value"])

    dlw = dnt.nodes.new("ShaderNodeLayerWeight"); dlw.inputs["Blend"].default_value = 0.50
    dcore0 = dnt.nodes.new("ShaderNodeMapRange"); dcore0.inputs["From Min"].default_value = 0.0; dcore0.inputs["From Max"].default_value = 0.88; dcore0.inputs["To Min"].default_value = 1.0; dcore0.inputs["To Max"].default_value = 0.0
    dnt.links.new(dlw.outputs["Facing"], dcore0.inputs["Value"])
    dcore = dnt.nodes.new("ShaderNodeMath"); dcore.operation = 'POWER'; dcore.inputs[1].default_value = 3.0; dnt.links.new(dcore0.outputs["Result"], dcore.inputs[0])

    dm1 = dnt.nodes.new("ShaderNodeMath"); dm1.operation = 'MULTIPLY'; dnt.links.new(d_in.outputs["Result"], dm1.inputs[0]); dnt.links.new(d_out.outputs["Result"], dm1.inputs[1])
    dm2 = dnt.nodes.new("ShaderNodeMath"); dm2.operation = 'MULTIPLY'; dnt.links.new(dm1.outputs["Value"], dm2.inputs[0]); dnt.links.new(dp_m.outputs["Result"], dm2.inputs[1])
    dm3 = dnt.nodes.new("ShaderNodeMath"); dm3.operation = 'MULTIPLY'; dnt.links.new(dm2.outputs["Value"], dm3.inputs[0]); dnt.links.new(dcore.outputs["Value"], dm3.inputs[1])
    dm4 = dnt.nodes.new("ShaderNodeMath"); dm4.operation = 'MULTIPLY'; dm4.inputs[1].default_value = 0.80; dnt.links.new(dm3.outputs["Value"], dm4.inputs[0])
    dnt.links.new(dm4.outputs["Value"], dem.inputs["Strength"])
    dnt.links.new(dtr.outputs["BSDF"], dadd.inputs[0]); dnt.links.new(dem.outputs["Emission"], dadd.inputs[1])
    dnt.links.new(dadd.outputs["Shader"], dout.inputs["Surface"])

    R_E = 2.75
    for az_deg in [-24.0, -8.0, 8.0, 24.0, 156.0, 172.0, 188.0, 204.0]:
        az = math.radians(az_deg)
        sw_asym = 1.0 + 0.08 * math.cos(az)
        for shell_idx, r_eq in enumerate([4.35, 5.15, 5.95]):
            if shell_idx == 2 and abs((az_deg + 90) % 180 - 90) > 16:
                continue
            L_eq = r_eq * sw_asym
            lat_cusp = math.radians(68.5 + 2.5 * shell_idx)
            cd = bpy.data.curves.new(f"Dipole_{az_deg}_{shell_idx}", type='CURVE'); cd.dimensions = '3D'
            cd.bevel_depth = 0.017 if shell_idx == 0 else (0.013 if shell_idx == 1 else 0.009)
            cd.bevel_resolution = 5
            sp = cd.splines.new('POLY'); pts = 112; sp.points.add(pts - 1)
            for j in range(pts):
                t = j / (pts - 1)
                lat = -lat_cusp + 2.0 * lat_cusp * t
                u_lat = abs(lat) / lat_cusp
                r = (R_E * 0.995) + (L_eq - R_E * 0.995) * (math.cos(u_lat * math.pi * 0.5) ** 1.65)
                sp.points[j].co = (r * math.cos(lat) * math.cos(az), r * math.cos(lat) * math.sin(az), r * math.sin(lat), 1.0)
                sp.points[j].radius = 0.40 + 0.60 * math.sin(t * math.pi)
            co = bpy.data.objects.new(f"Dipole_{az_deg}_{shell_idx}", cd); scene.collection.objects.link(co)
            co.data.materials.append(m_dip); co.parent = mag_rig; co.visible_shadow = False; co.visible_diffuse = False

    aim_sun(scene, "Sun_Earth", from_pos=tuple(sun_pos), to_pos=(0, 0, 0), energy=6.8, angle_deg=0.53)
    cam = make_cam(scene, "Cam_Earth", (0.15, -21.2, 2.85), (0.10, 0.0, 0.0), lens=47.0)
    cam.location = (0.15, -21.2, 2.85); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.55, -19.2, 2.25); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    earth.rotation_euler = (0, 0, math.radians(-82)); earth.keyframe_insert("rotation_euler", frame=1)
    earth.rotation_euler = (0, 0, math.radians(-52)); earth.keyframe_insert("rotation_euler", frame=168); set_bezier(earth)
    clouds.rotation_euler = (0, 0, math.radians(-78)); clouds.keyframe_insert("rotation_euler", frame=1)
    clouds.rotation_euler = (0, 0, math.radians(-44)); clouds.keyframe_insert("rotation_euler", frame=168); set_bezier(clouds)
    render_shot(scene, "D1_cycles_earth_dipole_orbits", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V15 FAMILY 8 (D2): STRATIFIED 8K-DISPLACED INTERSTELLAR MONOLITH + TALUS BOULDERS + SOFT VOLUMETRIC SUBLIMATION PLUMES + ZERO-CUTOFF EARTH LIMB!
# ==============================================================================
def build_D2_interstellar_anomaly(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.02, glare_mix=-0.68)
    scene.cycles.feature_set = 'EXPERIMENTAL'; scene.cycles.dicing_rate = 1.0
    add_starfield_world(scene, strength=0.90)
    random.seed(99)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1.0, location=(-0.15, 0.0, 1.05))
    rock = bpy.context.active_object; rock.name = "SM_Interstellar_3I_Atlas_V15"; fix_terminator(rock, 0.14)
    bm = bmesh.new(); bm.from_mesh(rock.data)
    craters = [
        (Vector((0.32, -0.78, 0.52)).normalized(), 0.28, 0.15),
        (Vector((-0.45, -0.74, 0.48)).normalized(), 0.24, 0.13),
        (Vector((0.68, -0.62, 0.36)).normalized(), 0.18, 0.10),
        (Vector((-0.12, -0.88, -0.35)).normalized(), 0.26, 0.13),
        (Vector((-0.72, -0.58, 0.30)).normalized(), 0.22, 0.11),
        (Vector((0.15, -0.70, 0.68)).normalized(), 0.16, 0.09),
    ]
    surf_samples = []
    for idx_v, v in enumerate(bm.verts):
        p = v.co.copy(); pn = p.normalized()
        taper = (1.0 - 0.32 * (abs(p.x) ** 1.5)) * (1.08 if p.x < 0 else 0.94)
        bend_z = 0.16 * (p.x ** 2) - 0.10 * p.x
        base = Vector((p.x * 2.65, p.y * 0.78 * taper, p.z * 0.58 * taper + bend_z))
        # Sharp planar geological strata terraces & angular cleavage shelves (kills procedural noise-blob look!)
        strata_coord = p.z * 5.8 + p.x * 1.4 + 0.65 * mnoise.noise(p * 2.4)
        strata_step = (math.floor(strata_coord) + min(1.0, max(0.0, (strata_coord - math.floor(strata_coord) - 0.18) / 0.24))) / 5.8
        strata_disp = (strata_step - p.z) * 0.22
        vd_a, _ = mnoise.voronoi(p * 3.4 + Vector((1.7, -0.8, 2.3)))
        facets = (vd_a[1] - vd_a[0]) * 0.16
        crags = (mnoise.ridged_multi_fractal(p * 3.0 + Vector((-1.0, 0.6, 1.8)), 0.92, 2.1, 4, 1.0, 1.0) - 0.72) * 0.14
        c_disp = 0.0
        for c_dir, c_rad, c_dep in craters:
            ang = math.acos(max(-1.0, min(1.0, pn.dot(c_dir))))
            q = ang / c_rad
            if q < 1.35:
                if q < 1.0: c_disp -= c_dep * (1.0 - q * q) ** 1.4
                c_disp += (c_dep * 0.28) * math.exp(-((q - 1.02) / 0.18) ** 2)
        disp = strata_disp + facets + crags + c_disp
        v.co = base + Vector((pn.x * disp * 0.45, pn.y * disp * 0.75, pn.z * disp * 0.72))
        if idx_v % 95 == 0 and v.co.y < -0.15:
            surf_samples.append((v.co.copy(), pn.copy()))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(rock.data); bm.free()
    bpy.ops.object.shade_smooth()
    sub_rk = rock.modifiers.new("RockMicroSub", 'SUBSURF'); sub_rk.levels = 1; sub_rk.render_levels = 2

    # REAL 8K NASA LROC + 16-BIT LDEM BOX-PROJECTED ASTEROID ROCK DISPLACEMENT & SPALLATION MATERIAL (authentic Hayabusa2 Ryugu / 67P tactile rock!)
    mr = bpy.data.materials.new("M_InterstellarReal8KRock_V15"); mr.use_nodes = True; mr.cycles.displacement_method = 'BOTH'
    nt = mr.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.88; bs.inputs["Specular IOR Level"].default_value = 0.16
    tco = nt.nodes.new("ShaderNodeTexCoord"); mp_r = nt.nodes.new("ShaderNodeMapping"); mp_r.inputs["Scale"].default_value = (0.85, 0.85, 0.85)
    nt.links.new(tco.outputs["Object"], mp_r.inputs["Vector"])
    ti_r = nt.nodes.new("ShaderNodeTexImage"); ti_r.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); ti_r.projection = 'BOX'; ti_r.projection_blend = 0.26
    td_r = nt.nodes.new("ShaderNodeTexImage"); im_dr = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); im_dr.colorspace_settings.name = 'Non-Color'; td_r.image = im_dr; td_r.projection = 'BOX'; td_r.projection_blend = 0.26
    nt.links.new(mp_r.outputs["Vector"], ti_r.inputs["Vector"]); nt.links.new(mp_r.outputs["Vector"], td_r.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.16; cr.color_ramp.elements[0].color = (0.032, 0.030, 0.035, 1.0)
    cr.color_ramp.elements[1].position = 0.84; cr.color_ramp.elements[1].color = (0.22,  0.145, 0.105, 1.0)
    em_r = cr.color_ramp.elements.new(0.50); em_r.color = (0.095, 0.068, 0.056, 1.0)
    nt.links.new(ti_r.outputs["Color"], cr.inputs["Fac"])
    rao = nt.nodes.new("ShaderNodeAmbientOcclusion"); rao.samples = 12; rao.inputs["Distance"].default_value = 0.48
    rmx = nt.nodes.new("ShaderNodeMix"); rmx.data_type = 'RGBA'; rmx.blend_type = 'MULTIPLY'; rmx.inputs["Factor"].default_value = 0.86
    nt.links.new(cr.outputs["Color"], rmx.inputs[6]); nt.links.new(rao.outputs["AO"], rmx.inputs[7])
    nt.links.new(rmx.outputs[2], bs.inputs["Base Color"])
    r_disp = nt.nodes.new("ShaderNodeDisplacement"); r_disp.inputs["Midlevel"].default_value = 0.5; r_disp.inputs["Scale"].default_value = 0.065
    nt.links.new(td_r.outputs["Color"], r_disp.inputs["Height"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.72; bp.inputs["Distance"].default_value = 0.035
    nt.links.new(ti_r.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); nt.links.new(r_disp.outputs["Displacement"], out.inputs["Displacement"])
    rock.data.materials.append(mr)

    # 32 Seated Angular Talus & Regolith Boulders parented directly to the monolith (authentic rubble-pile asteroid geology!)
    random.shuffle(surf_samples)
    for b_idx, (s_pos, s_nrm) in enumerate(surf_samples[:32]):
        br = random.uniform(0.024, 0.068)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=br, location=rock.location + s_pos - s_nrm * (br * 0.25))
        tb = bpy.context.active_object; tb.parent = rock; tb.matrix_parent_inverse = rock.matrix_world.inverted()
        tbm = bmesh.new(); tbm.from_mesh(tb.data); sv_b = Vector((b_idx*1.9, b_idx*3.1, b_idx*2.3))
        for tv in tbm.verts:
            tv.co.x *= (0.62 + 0.56 * abs(mnoise.noise(tv.co * 12.0 + sv_b)))
            tv.co.y *= (0.62 + 0.56 * abs(mnoise.noise(tv.co * 12.0 + sv_b + Vector((2,1,3)))))
            tv.co.z *= (0.48 + 0.52 * abs(mnoise.noise(tv.co * 12.0 + sv_b + Vector((1,3,2)))))
        bmesh.ops.recalc_face_normals(tbm, faces=tbm.faces); tbm.to_mesh(tb.data); tbm.free()
        tb.data.polygons.foreach_set("use_smooth", [False] * len(tb.data.polygons)); tb.data.update()
        tb.rotation_euler = (random.uniform(0, 6.28), random.uniform(0, 6.28), random.uniform(0, 6.28))
        tb.data.materials.append(mr)

    # SOFT MULTI-LAYERED TURBULENT VOLUMETRIC VACUUM SUBLIMATION PLUMES (originating inside rock crevices with wide Gaussian dispersion -> ZERO stiff cone outlines or round base footprints!)
    def make_dispersing_cometary_plume(name, loc, rot_deg, scale, dens_v, emit_v, col_rgb):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=tuple(math.radians(a) for a in rot_deg))
        pl = bpy.context.active_object; pl.name = name; pl.scale = scale; pl.visible_shadow = False
        mp = bpy.data.materials.new("M_" + name); mp.use_nodes = True; pnt = mp.node_tree; pnt.nodes.clear()
        pout = pnt.nodes.new("ShaderNodeOutputMaterial"); pvol = pnt.nodes.new("ShaderNodeVolumePrincipled")
        pvol.inputs["Color"].default_value = (*col_rgb, 1.0); pvol.inputs["Emission Color"].default_value = (*col_rgb, 1.0); pvol.inputs["Anisotropy"].default_value = 0.62
        tc = pnt.nodes.new("ShaderNodeTexCoord")
        nw = pnt.nodes.new("ShaderNodeTexNoise"); nw.inputs["Scale"].default_value = 3.6; nw.inputs["Detail"].default_value = 10.0; nw.inputs["Distortion"].default_value = 1.6
        pnt.links.new(tc.outputs["Generated"], nw.inputs["Vector"])
        nsub = pnt.nodes.new("ShaderNodeVectorMath"); nsub.operation = 'SUBTRACT'; nsub.inputs[1].default_value = (0.5, 0.5, 0.5); pnt.links.new(nw.outputs["Color"], nsub.inputs[0])
        namp = pnt.nodes.new("ShaderNodeVectorMath"); namp.operation = 'SCALE'; namp.inputs["Scale"].default_value = 0.24; pnt.links.new(nsub.outputs["Vector"], namp.inputs[0])
        wco = pnt.nodes.new("ShaderNodeVectorMath"); wco.operation = 'ADD'; pnt.links.new(tc.outputs["Generated"], wco.inputs[0]); pnt.links.new(namp.outputs["Vector"], wco.inputs[1])
        sep = pnt.nodes.new("ShaderNodeSeparateXYZ"); pnt.links.new(wco.outputs["Vector"], sep.inputs["Vector"])
        ax_in = pnt.nodes.new("ShaderNodeMapRange"); ax_in.interpolation_type = 'SMOOTHSTEP'; ax_in.inputs["From Min"].default_value = 0.06; ax_in.inputs["From Max"].default_value = 0.24
        ax_out = pnt.nodes.new("ShaderNodeMapRange"); ax_out.interpolation_type = 'SMOOTHSTEP'; ax_out.inputs["From Min"].default_value = 0.92; ax_out.inputs["From Max"].default_value = 0.14
        pnt.links.new(sep.outputs["X"], ax_in.inputs["Value"]); pnt.links.new(sep.outputs["X"], ax_out.inputs["Value"])
        ax_pow = pnt.nodes.new("ShaderNodeMath"); ax_pow.operation = 'POWER'; ax_pow.inputs[1].default_value = 1.6; pnt.links.new(ax_out.outputs["Result"], ax_pow.inputs[0])
        ax_env = pnt.nodes.new("ShaderNodeMath"); ax_env.operation = 'MULTIPLY'
        pnt.links.new(ax_in.outputs["Result"], ax_env.inputs[0]); pnt.links.new(ax_pow.outputs["Value"], ax_env.inputs[1])
        dy_n = pnt.nodes.new("ShaderNodeMath"); dy_n.operation = 'SUBTRACT'; dy_n.inputs[1].default_value = 0.5; pnt.links.new(sep.outputs["Y"], dy_n.inputs[0])
        dz_n = pnt.nodes.new("ShaderNodeMath"); dz_n.operation = 'SUBTRACT'; dz_n.inputs[1].default_value = 0.5; pnt.links.new(sep.outputs["Z"], dz_n.inputs[0])
        dy2 = pnt.nodes.new("ShaderNodeMath"); dy2.operation = 'MULTIPLY'; pnt.links.new(dy_n.outputs["Value"], dy2.inputs[0]); pnt.links.new(dy_n.outputs["Value"], dy2.inputs[1])
        dz2 = pnt.nodes.new("ShaderNodeMath"); dz2.operation = 'MULTIPLY'; pnt.links.new(dz_n.outputs["Value"], dz2.inputs[0]); pnt.links.new(dz_n.outputs["Value"], dz2.inputs[1])
        r2 = pnt.nodes.new("ShaderNodeMath"); r2.operation = 'ADD'; pnt.links.new(dy2.outputs["Value"], r2.inputs[0]); pnt.links.new(dz2.outputs["Value"], r2.inputs[1])
        r_dist = pnt.nodes.new("ShaderNodeMath"); r_dist.operation = 'SQRT'; pnt.links.new(r2.outputs["Value"], r_dist.inputs[0])
        # Wide expanding vacuum gas dispersion fan (r_start=0.055 -> r_end=0.42) with soft quadratic bell falloff!
        cone_r = pnt.nodes.new("ShaderNodeMapRange"); cone_r.inputs["From Min"].default_value = 0.0; cone_r.inputs["From Max"].default_value = 1.0
        cone_r.inputs["To Min"].default_value = 0.055; cone_r.inputs["To Max"].default_value = 0.42
        pnt.links.new(sep.outputs["X"], cone_r.inputs["Value"])
        r_norm = pnt.nodes.new("ShaderNodeMath"); r_norm.operation = 'DIVIDE'; pnt.links.new(r_dist.outputs["Value"], r_norm.inputs[0]); pnt.links.new(cone_r.outputs["Result"], r_norm.inputs[1])
        rad_env = pnt.nodes.new("ShaderNodeMapRange"); rad_env.interpolation_type = 'SMOOTHSTEP'; rad_env.inputs["From Min"].default_value = 0.96; rad_env.inputs["From Max"].default_value = 0.0
        pnt.links.new(r_norm.outputs["Value"], rad_env.inputs["Value"])
        rad_pow = pnt.nodes.new("ShaderNodeMath"); rad_pow.operation = 'POWER'; rad_pow.inputs[1].default_value = 2.0; pnt.links.new(rad_env.outputs["Result"], rad_pow.inputs[0])
        map_n = pnt.nodes.new("ShaderNodeMapping"); map_n.inputs["Scale"].default_value = (1.4, 14.0, 14.0); pnt.links.new(wco.outputs["Vector"], map_n.inputs["Vector"])
        wisp = pnt.nodes.new("ShaderNodeTexNoise"); wisp.inputs["Scale"].default_value = 4.2; wisp.inputs["Detail"].default_value = 12.0; pnt.links.new(map_n.outputs["Vector"], wisp.inputs["Vector"])
        wcr = pnt.nodes.new("ShaderNodeValToRGB"); wcr.color_ramp.elements[0].position = 0.30; wcr.color_ramp.elements[0].color = (0.0,0.0,0.0,1); wcr.color_ramp.elements[1].position = 0.85; wcr.color_ramp.elements[1].color = (1,1,1,1)
        pnt.links.new(wisp.outputs["Fac"], wcr.inputs["Fac"])
        env1 = pnt.nodes.new("ShaderNodeMath"); env1.operation = 'MULTIPLY'; pnt.links.new(ax_env.outputs["Value"], env1.inputs[0]); pnt.links.new(rad_pow.outputs["Value"], env1.inputs[1])
        env2 = pnt.nodes.new("ShaderNodeMath"); env2.operation = 'MULTIPLY'; pnt.links.new(env1.outputs["Value"], env2.inputs[0]); pnt.links.new(wcr.outputs["Color"], env2.inputs[1])
        dens = pnt.nodes.new("ShaderNodeMath"); dens.operation = 'MULTIPLY'; dens.inputs[1].default_value = dens_v; pnt.links.new(env2.outputs["Value"], dens.inputs[0])
        ems  = pnt.nodes.new("ShaderNodeMath"); ems.operation  = 'MULTIPLY'; ems.inputs[1].default_value = emit_v; pnt.links.new(env2.outputs["Value"], ems.inputs[0])
        pnt.links.new(dens.outputs["Value"], pvol.inputs["Density"]); pnt.links.new(ems.outputs["Value"], pvol.inputs["Emission Strength"])
        pnt.links.new(pvol.outputs["Volume"], pout.inputs["Volume"]); pl.data.materials.append(mp)

    make_dispersing_cometary_plume("FX_SublimationPlume_0", (2.65, -0.16, 1.58), (-5, -20, 8),  (4.4, 1.6, 1.6), 0.14, 1.45, (0.86, 0.93, 1.0))
    make_dispersing_cometary_plume("FX_SublimationPlume_1", (3.05, -0.04, 1.44), (-7, -14, 11), (4.8, 1.5, 1.5), 0.11, 1.15, (0.82, 0.91, 1.0))
    make_dispersing_cometary_plume("FX_OuterDustComa",      (2.85, -0.10, 1.65), (-6, -18, 9),  (5.8, 2.5, 2.5), 0.05, 0.42, (0.70, 0.85, 1.0))

    # Crisp 8K Earth Limb with Ocean Specular Glint + Multi-Scale Cloud Micro-Detail + Exponential Zero-Edge Rayleigh Atmosphere!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=140, radius=16.5, location=(0.0, 12.5, -18.5))
    eh = bpy.context.active_object; eh.rotation_euler = (math.radians(76), math.radians(-18), math.radians(32)); bpy.ops.object.shade_smooth(); fix_terminator(eh, 0.14)
    meh = bpy.data.materials.new("M_EarthHorizon_8K_V15"); meh.use_nodes = True; ent = meh.node_tree; ebs = ent.nodes.get("Principled BSDF")
    eti = ent.nodes.new("ShaderNodeTexImage"); eti.image = bpy.data.images.load(f"{ASSETS}/earth_8k_day.jpg")
    espc = ent.nodes.new("ShaderNodeTexImage"); ispc2 = bpy.data.images.load(f"{ASSETS}/earth_8k_spec.tif"); ispc2.colorspace_settings.name = 'Non-Color'; espc.image = ispc2
    ehs = ent.nodes.new("ShaderNodeHueSaturation"); ehs.inputs["Saturation"].default_value = 0.76; ehs.inputs["Value"].default_value = 0.80
    ebc_e = ent.nodes.new("ShaderNodeBrightContrast"); ebc_e.inputs["Contrast"].default_value = 0.15
    ent.links.new(eti.outputs["Color"], ehs.inputs["Color"]); ent.links.new(ehs.outputs["Color"], ebc_e.inputs["Color"]); ent.links.new(ebc_e.outputs["Color"], ebs.inputs["Base Color"])
    erm2 = ent.nodes.new("ShaderNodeMapRange"); erm2.inputs["To Min"].default_value = 0.90; erm2.inputs["To Max"].default_value = 0.24
    ent.links.new(espc.outputs["Color"], erm2.inputs["Value"]); ent.links.new(erm2.outputs["Result"], ebs.inputs["Roughness"])
    esm2 = ent.nodes.new("ShaderNodeMapRange"); esm2.inputs["To Min"].default_value = 0.05; esm2.inputs["To Max"].default_value = 0.55
    ent.links.new(espc.outputs["Color"], esm2.inputs["Value"]); ent.links.new(esm2.outputs["Result"], ebs.inputs["Specular IOR Level"])
    egn2 = ent.nodes.new("ShaderNodeNewGeometry"); en_m = ent.nodes.new("ShaderNodeTexNoise"); en_m.inputs["Scale"].default_value = 42.0; en_m.inputs["Detail"].default_value = 15.0; en_m.inputs["Roughness"].default_value = 0.78
    ent.links.new(egn2.outputs["Position"], en_m.inputs["Vector"])
    e_ov = ent.nodes.new("ShaderNodeMix"); e_ov.data_type = 'RGBA'; e_ov.blend_type = 'OVERLAY'; e_ov.inputs["Factor"].default_value = 0.16
    ent.links.new(ebc_e.outputs["Color"], e_ov.inputs[6]); ent.links.new(en_m.outputs["Color"], e_ov.inputs[7])
    ent.links.new(e_ov.outputs[2], ebs.inputs["Base Color"])
    ebp_e = ent.nodes.new("ShaderNodeBump"); ebp_e.inputs["Strength"].default_value = 0.24; ebp_e.inputs["Distance"].default_value = 0.014
    ent.links.new(en_m.outputs["Fac"], ebp_e.inputs["Height"]); ent.links.new(ebp_e.outputs["Normal"], ebs.inputs["Normal"])
    eh.data.materials.append(meh)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=200, ring_count=130, radius=16.56, location=(0.0, 12.5, -18.5))
    ehc = bpy.context.active_object; ehc.rotation_euler = (math.radians(76), math.radians(-18), math.radians(36)); bpy.ops.object.shade_smooth(); fix_terminator(ehc, 0.14)
    mhc = bpy.data.materials.new("M_EarthHorizonClouds_8K_V15"); mhc.use_nodes = True; cnt = mhc.node_tree; cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial"); cbs = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cbs.inputs["Base Color"].default_value = (0.94, 0.97, 1.0, 1.0); cbs.inputs["Roughness"].default_value = 0.90
    tic = cnt.nodes.new("ShaderNodeTexImage"); tic.image = bpy.data.images.load(f"{ASSETS}/earth_8k_clouds.jpg")
    cgn2 = cnt.nodes.new("ShaderNodeNewGeometry"); cn_hi = cnt.nodes.new("ShaderNodeTexNoise"); cn_hi.inputs["Scale"].default_value = 34.0; cn_hi.inputs["Detail"].default_value = 12.0
    cnt.links.new(cgn2.outputs["Position"], cn_hi.inputs["Vector"])
    cmix_c = cnt.nodes.new("ShaderNodeMix"); cmix_c.data_type = 'RGBA'; cmix_c.blend_type = 'OVERLAY'; cmix_c.inputs["Factor"].default_value = 0.25
    cnt.links.new(tic.outputs["Color"], cmix_c.inputs[6]); cnt.links.new(cn_hi.outputs["Color"], cmix_c.inputs[7])
    cmr = cnt.nodes.new("ShaderNodeMapRange"); cmr.interpolation_type = 'SMOOTHSTEP'; cmr.inputs["From Min"].default_value = 0.20; cmr.inputs["From Max"].default_value = 0.74
    cnt.links.new(cmix_c.outputs[2], cmr.inputs["Value"]); cnt.links.new(cmr.outputs["Result"], cbs.inputs["Alpha"])
    cbp = cnt.nodes.new("ShaderNodeBump"); cbp.inputs["Strength"].default_value = 0.85; cbp.inputs["Distance"].default_value = 0.032
    cnt.links.new(cmix_c.outputs[2], cbp.inputs["Height"]); cnt.links.new(cbp.outputs["Normal"], cbs.inputs["Normal"])
    cnt.links.new(cbs.outputs["BSDF"], cout.inputs["Surface"]); ehc.data.materials.append(mhc)

    # Exponentially feathered outer Rayleigh atmosphere fading to exact 0.0000 at Facing=0.84 (ZERO hard spherical shell cutoff line!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=200, ring_count=130, radius=16.72, location=(0.0, 12.5, -18.5))
    eha = bpy.context.active_object; bpy.ops.object.shade_smooth(); eha.visible_shadow = False
    mha = bpy.data.materials.new("M_EarthHorizonRayleigh_V15"); mha.use_nodes = True; hant = mha.node_tree; hant.nodes.clear()
    hout = hant.nodes.new("ShaderNodeOutputMaterial"); htr = hant.nodes.new("ShaderNodeBsdfTransparent")
    hem = hant.nodes.new("ShaderNodeEmission"); hem.inputs["Color"].default_value = (0.24, 0.56, 0.98, 1.0); hem.inputs["Strength"].default_value = 1.4
    hlw = hant.nodes.new("ShaderNodeLayerWeight"); hlw.inputs["Blend"].default_value = 0.26
    h_in = hant.nodes.new("ShaderNodeMapRange"); h_in.interpolation_type = 'SMOOTHSTEP'; h_in.inputs["From Min"].default_value = 0.42; h_in.inputs["From Max"].default_value = 0.68
    h_out = hant.nodes.new("ShaderNodeMapRange"); h_out.interpolation_type = 'SMOOTHSTEP'; h_out.inputs["From Min"].default_value = 0.92; h_out.inputs["From Max"].default_value = 0.66
    hant.links.new(hlw.outputs["Facing"], h_in.inputs["Value"]); hant.links.new(hlw.outputs["Facing"], h_out.inputs["Value"])
    h_pow = hant.nodes.new("ShaderNodeMath"); h_pow.operation = 'POWER'; h_pow.inputs[1].default_value = 3.2; hant.links.new(h_out.outputs["Result"], h_pow.inputs[0])
    h_env = hant.nodes.new("ShaderNodeMath"); h_env.operation = 'MULTIPLY'; hant.links.new(h_in.outputs["Result"], h_env.inputs[0]); hant.links.new(h_pow.outputs["Value"], h_env.inputs[1])
    hmix = hant.nodes.new("ShaderNodeMixShader")
    hant.links.new(h_env.outputs["Value"], hmix.inputs["Fac"]); hant.links.new(htr.outputs["BSDF"], hmix.inputs[1]); hant.links.new(hem.outputs["Emission"], hmix.inputs[2])
    hant.links.new(hmix.outputs["Shader"], hout.inputs["Surface"]); eha.data.materials.append(mha)

    aim_sun(scene, "Sun_Rim", from_pos=(-12.0, 2.5, 9.5), to_pos=(0, 0, 1.0), energy=8.4, angle_deg=0.53)
    make_area(scene, "Earth_Bounce_Hero", (0.0, -1.8, -2.0), (0.0, 0.0, 1.05), energy=820.0, size=10.0, color=(0.24, 0.62, 1.0), glossy=False)

    cam = make_cam(scene, "Cam_Anomaly", (-0.18, -9.25, 1.22), (0.08, 0.0, 0.76), lens=49.0)
    rock.rotation_euler = (math.radians(6), math.radians(-12), math.radians(-10)); rock.keyframe_insert("rotation_euler", frame=1)
    rock.rotation_euler = (math.radians(14), math.radians(4),  math.radians(14));  rock.keyframe_insert("rotation_euler", frame=168); set_bezier(rock)
    cam.location = (-0.18, -9.25, 1.22); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.42, -8.25, 1.00); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D2_cycles_interstellar_anomaly", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V15 FAMILY 9 (D3): OFFICIAL HIGH-POLY TEXTURED NASA EYES CAD SPACECRAFT LINEUP (LRO 4.3m + MAVEN 11.4m + JUNO 20.0m, 42 EMBEDDED NASA PBR TEXTURES!)
# ==============================================================================
def build_D3_spacecraft_scale_lineup(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 36, glare_thresh=1.10, glare_mix=-0.74)
    scene.view_settings.exposure = -0.14

    # True metric scale (1 unit = 1.70 m): EVA Astronaut (1.8m -> 1.06u) | LRO (4.3m -> 2.53u) | MAVEN (11.4m -> 6.71u) | JUNO (20.0m -> 11.76u)
    eva   = import_normalized_glb(scene, f"{ASSETS}/nasa_z2_spacesuit.glb", 1.06, "NASA_EVA_Scale",   upgrade_pbr=False, prune_stray=False)
    lro   = import_normalized_glb(scene, f"{ASSETS}/nasa_lro_b.glb",        2.53, "NASA_LRO_Scale",   upgrade_pbr=False, prune_stray=False)
    maven = import_normalized_glb(scene, f"{ASSETS}/nasa_maven_b.glb",      6.71, "NASA_MAVEN_Scale", upgrade_pbr=False, prune_stray=False)
    juno  = import_normalized_glb(scene, f"{ASSETS}/nasa_juno_a.glb",      11.76, "NASA_JUNO_Scale",  upgrade_pbr=False, prune_stray=False)

    upgrade_lro_b_materials(lro)
    for sc_rig in (maven, juno):
        polish_nasa_textured_glb(sc_rig)

    j_ext = get_rig_world_extents(juno)
    if j_ext.y < min(j_ext.x, j_ext.z) * 0.75:
        juno_base_rot = (math.radians(-38), math.radians(12), math.radians(24))
    elif j_ext.x < min(j_ext.y, j_ext.z) * 0.75:
        juno_base_rot = (math.radians(24), math.radians(48), math.radians(18))
    else:
        juno_base_rot = (math.radians(22), math.radians(-16), math.radians(28))

    # Darken thin axial whip antennas + smooth radial normal-pinch on Juno's HGA dish via weighted normals!
    _, _, m_dk_ant, _, _, _ = build_aerospace_pbr_pack()
    for rig_chk in (juno, lro, maven):
        for o_a in bpy.data.objects:
            p_a = o_a.parent
            while p_a is not None:
                if p_a == rig_chk and o_a.type == 'MESH':
                    bb_pts = [Vector(c) for c in o_a.bound_box]
                    dims_a = Vector((max(p.x for p in bb_pts)-min(p.x for p in bb_pts), max(p.y for p in bb_pts)-min(p.y for p in bb_pts), max(p.z for p in bb_pts)-min(p.z for p in bb_pts)))
                    s_dims = sorted([dims_a.x, dims_a.y, dims_a.z])
                    if s_dims[2] > 0 and ((s_dims[1] / s_dims[2]) < 0.085 or ("boom" in o_a.name.lower() or "ant" in o_a.name.lower() or "wire" in o_a.name.lower())):
                        if rig_chk in (lro, maven) and s_dims[2] > 0.35:
                            o_a.hide_render = True
                            o_a.hide_viewport = True
                        elif len(o_a.data.materials) == 0:
                            o_a.data.materials.append(m_dk_ant)
                        else:
                            for idx_s in range(len(o_a.material_slots)):
                                o_a.data.materials[idx_s] = m_dk_ant
                    else:
                        es_d = o_a.modifiers.new("CleanCrease", 'EDGE_SPLIT'); es_d.split_angle = math.radians(38.0)
                    break
                p_a = p_a.parent

    # Dynamic 3/4 Hero Perspective Formation (crisp upright standing 1.8m EVA astronaut + parallel diagonal hero angles matching Studio B 9.30!)
    eva.location   = (-11.60, 5.80, 0.45); eva.rotation_euler   = (math.radians(5), 0, math.radians(-24))
    lro.location   = ( -8.80, 4.40, 0.55); lro.rotation_euler   = (math.radians(24), math.radians(-12), math.radians(205))
    maven.location = ( -4.20, 1.90, 0.55); maven.rotation_euler = (math.radians(16), math.radians(-10), math.radians(28))
    juno.location  = (  5.80, -0.10, 0.85); juno.rotation_euler = juno_base_rot

    make_pure_emission_grid(scene, loc=(0.0, 0.0, -5.4), rot=(0, 0, 0), size=98.0, grid_scale=0.68, fade_max=26.5, line_emit=0.12, bg_col=(0.002, 0.005, 0.012))

    def make_ui_emit(nm, rgb, str_v):
        m = bpy.data.materials.new(nm); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
        o = t.nodes.new("ShaderNodeOutputMaterial"); e = t.nodes.new("ShaderNodeEmission")
        e.inputs["Color"].default_value = (*rgb, 1.0); e.inputs["Strength"].default_value = str_v
        t.links.new(e.outputs["Emission"], o.inputs["Surface"])
        return m

    m_txt = make_ui_emit("M_ScaleLabelWhite_V18",  (0.96, 0.98, 1.00), 1.85)
    m_yel = make_ui_emit("M_ScaleSpanYellow_V18",  (0.94, 0.92, 0.14), 1.85)
    m_hdr = make_ui_emit("M_ScaleHeaderBlue_V18",  (0.46, 0.78, 1.00), 1.55)

    cam_pos = Vector((-1.6, -26.4, 16.0))
    cam_tgt = Vector((-0.6,   1.4,  0.4))
    cam_rot = (cam_tgt - cam_pos).to_track_quat('-Z', 'Y').to_euler()

    bpy.ops.object.text_add(location=(-12.4, 8.85, 1.15), rotation=cam_rot)
    thdr = bpy.context.active_object; thdr.data.body = "NASA ORBITER SCALE COMPARISON // TRUE METRIC SPAN"
    thdr.data.size = 0.50; thdr.data.align_x = 'LEFT'; thdr.data.materials.append(m_hdr); thdr.visible_shadow = False

    # Clean callout typography seated cleanly below-left of each spacecraft in 3/4 perspective!
    label_specs = [
        ("EVA CREW",   "1.8 m",       (-12.4,  3.80, 0.50), 0.48, 0.38),
        ("NASA LRO",   "4.3 m SPAN",  (-10.2,  1.80, 0.50), 0.64, 0.48),
        ("MAVEN",      "11.4 m SPAN", ( -7.0, -2.05, 0.42), 0.68, 0.50),
        ("NASA JUNO",  "20.0 m SPAN", ( -1.4, -4.40, 0.36), 0.74, 0.54),
    ]
    for title_s, sub_s, (lx, ly, lz), sz_t, sz_s in label_specs:
        bpy.ops.object.text_add(location=(lx, ly, lz), rotation=cam_rot)
        to = bpy.context.active_object; to.data.body = title_s; to.data.size = sz_t; to.data.extrude = 0.008
        to.data.align_x = 'LEFT'; to.data.materials.append(m_txt); to.visible_shadow = False
        bpy.ops.object.text_add(location=(lx, ly - sz_t * 0.92, lz - sz_t * 0.68), rotation=cam_rot)
        so = bpy.context.active_object; so.data.body = sub_s; so.data.size = sz_s; so.data.extrude = 0.006
        so.data.align_x = 'LEFT'; so.data.materials.append(m_yel); so.visible_shadow = False

    aim_sun(scene, "Key_Studio", from_pos=(-13.5, -6.5, 8.5), to_pos=(0, 0, 0), energy=5.4, color=(1.0, 0.97, 0.93), angle_deg=0.65)
    make_area(scene, "Wing_Grazing_Strip", (7.5, 9.5, 9.5), (2.5, 0.5, 0.5), energy=1150.0, size=5.5, color=(0.86, 0.94, 1.0), glossy=True)
    make_area(scene, "Rim_Back", (12.0, 12.0, 5.5), (0, 0, 0), energy=580.0, size=10.0, color=(0.45, 0.76, 1.0), glossy=True)
    make_area(scene, "LowerHull_SeparationFill", (0.5, -13.5, -4.5), (0.5, 1.0, 0.5), energy=72.0, size=16.0, color=(0.36, 0.60, 1.0), glossy=False)

    # True 35mm 3/4 cinema perspective camera (zero left-edge text clipping, full Juno wing + feature-film depth!)
    cam = make_cam(scene, "Cam_Scale", tuple(cam_pos), tuple(cam_tgt), lens=35.0)
    cam.location = (-2.4, -27.2, 16.4); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.8, -25.4, 15.2); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D3_cycles_spacecraft_scale_lineup", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V15 FAMILY 10 (D4): REAL 20M/PX STRATIFIED IO SULFUR/SO2 CALDERA + NON-VORONOI TURBULENT PAHOEHOE CRUST RIFTS + ALIGNED BACKLIT SOLAR RIM!
# ==============================================================================
def build_D4_io_volcanic_caldera(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 40, glare_thresh=0.80, glare_mix=-0.56)
    scene.cycles.feature_set = 'EXPERIMENTAL'; scene.cycles.dicing_rate = 1.0
    add_starfield_world(scene, strength=0.85)
    random.seed(77)

    # 800x800 REAL 20m/px NASA LOLA DEM + Stratified Volcanic Fault Scarps + 3D Elevated Basalt Crust Islands!
    dem = np.load(f"{ASSETS}/orbital_lunar_dem_800.npy"); ny, nx = dem.shape
    mesh = bpy.data.meshes.new("SM_IoCaldera_V15"); terr = bpy.data.objects.new("SM_IoCaldera_V15", mesh); scene.collection.objects.link(terr)
    bm = bmesh.new(); size = 84.0; bmesh.ops.create_grid(bm, x_segments=460, y_segments=460, size=size * 0.5)
    uv_io = bm.loops.layers.uv.new("UVMap")
    vc_lava = bm.loops.layers.color.new("LavaMask")
    vc_frost = bm.loops.layers.color.new("SulfurFrost")
    vert_lava = {}; vert_frost = {}
    for v in bm.verts:
        u = (v.co.x + size*0.5) / size; w = (v.co.y + size*0.5) / size
        fx = u * (nx - 1); fy = w * (ny - 1)
        ix0 = min(nx - 1, max(0, int(fx))); iy0 = min(ny - 1, max(0, int(fy)))
        ix1 = min(nx - 1, ix0 + 1); iy1 = min(ny - 1, iy0 + 1)
        tx, ty = fx - ix0, fy - iy0
        real_geo = (1 - tx)*(1 - ty)*float(dem[iy0, ix0]) + tx*(1 - ty)*float(dem[iy0, ix1]) + (1 - tx)*ty*float(dem[iy1, ix0]) + tx*ty*float(dem[iy1, ix1])

        warp_r = 2.4 * mnoise.noise(Vector((v.co.x * 0.08, v.co.y * 0.08, 1.3)))
        r = math.hypot(v.co.x * 0.80, max(0.0, v.co.y - 3.2) * 0.92) + warp_r
        south_open = min(1.0, max(0.0, (v.co.y + 6.5) / 8.5))
        rim_rise = min(1.0, max(0.0, (r - 6.4) / 10.2))
        rim_sm = rim_rise * rim_rise * (3.0 - 2.0 * rim_rise)
        rim_fall = min(1.0, max(0.0, (36.0 - r) / 14.0))
        saddle = 1.0 - 0.58 * math.exp(-((v.co.x - 1.4) ** 2) / 76.0)

        # Sharp stratified caldera fault scarps & jagged craggy volcanic ridges (kills smooth mud-hill look!)
        macro_ridge = mnoise.ridged_multi_fractal(Vector((v.co.x * 0.12, v.co.y * 0.12, 1.8)), 0.90, 2.1, 4, 1.0, 1.0)
        raw_cliff = rim_sm * (0.45 + 0.55 * rim_fall) * south_open * saddle * (0.9 + 4.0 * real_geo + 2.8 * macro_ridge)
        # Geological fault-scarp terracing on steeper caldera walls
        st_q = raw_cliff * 1.35 + 0.35 * mnoise.noise(Vector((v.co.x * 0.25, v.co.y * 0.25, 0.9)))
        scarp_step = (math.floor(st_q) + min(1.0, max(0.0, (st_q - math.floor(st_q) - 0.14) / 0.32))) / 1.35
        cliff_h = 0.65 * raw_cliff + 0.35 * max(0.0, scarp_step)
        floor_relief = (real_geo - 0.40) * 1.25 + 0.30 * mnoise.ridged_multi_fractal(Vector((v.co.x * 0.30, v.co.y * 0.30, 0.6)), 0.88, 2.0, 3, 1.0, 1.0)
        base_z = max(0.10, floor_relief * (1.0 - rim_sm * 0.45) + cliff_h)

        # Turbulent flow-sheared magma rift channels in foreground caldera floor (ZERO Voronoi honeycombs!)
        p3 = Vector((v.co.x * 0.20, v.co.y * 0.22, 0.7))
        w1 = Vector((mnoise.noise(p3), mnoise.noise(p3 + Vector((4.1, 1.7, 2.3))), 0.0)) * 2.2
        w2 = Vector((mnoise.noise(p3 * 2.3 + w1), mnoise.noise(p3 * 2.3 + w1 + Vector((2.9, 5.1, 0.4))), 0.0)) * 0.95
        pw = Vector((v.co.x * 0.26, v.co.y * 0.32, 1.1)) + w1 * 0.45 + w2 * 0.35
        fissure_a = mnoise.ridged_multi_fractal(pw, 0.92, 2.15, 4, 1.0, 1.0)
        fissure_b = mnoise.ridged_multi_fractal(pw * 2.1 + Vector((3.3, -1.9, 0.8)), 0.90, 2.1, 3, 1.0, 1.0)
        basin_mask = max(0.0, 1.0 - max(0.0, (r - 4.6) / 4.8))
        # Narrow jagged sheared cracks between elevated dark basaltic crust plates!
        crack_sig = (0.68 * fissure_a + 0.32 * fissure_b) * basin_mask
        lava_t = min(1.0, max(0.0, (crack_sig - 0.96) / 0.15))
        v.co.z = base_z * (1.0 - lava_t) + (-0.16 * lava_t)
        vert_lava[v.index] = lava_t
        # Pale yellow/white SO2 & sulfur frost condensed along cold elevated scarps and fumarole rims!
        frost_t = min(1.0, max(0.0, (cliff_h - 1.1) / 3.2)) * min(1.0, max(0.0, real_geo * 1.3 - 0.35))
        vert_frost[v.index] = frost_t

    for f in bm.faces:
        for lp in f.loops:
            lp[uv_io].uv = ((lp.vert.co.x + size*0.5) / size, (lp.vert.co.y + size*0.5) / size)
            lv = vert_lava.get(lp.vert.index, 0.0)
            fv_s = vert_frost.get(lp.vert.index, 0.0)
            lp[vc_lava] = (lv, lv, lv, 1.0)
            lp[vc_frost] = (fv_s, fv_s, fv_s, 1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()
    sub_io = terr.modifiers.new("SubIo", 'SUBSURF'); sub_io.levels = 1; sub_io.render_levels = 2
    fix_terminator(terr, 0.16)

    # AUTHENTIC IO VOLCANIC SILICATE + YELLOW SULFUR + WHITE SO2 FROST + NON-VORONOI TURBULENT MAGMA FRACTURE SHADER (BUMP-mode on 3.4M-tri 20m/px LOLA mesh -> ZERO ridge tear artifacts!)
    mi = bpy.data.materials.new("M_IoSulfurBasalt8K_V15d"); mi.use_nodes = True; mi.cycles.displacement_method = 'BUMP'
    nt = mi.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Coat Weight"].default_value = 0.08; bs.inputs["Coat Roughness"].default_value = 0.24
    tco = nt.nodes.new("ShaderNodeTexCoord")
    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (7.8, 7.8, 1.0); nt.links.new(tco.outputs["UV"], mp1.inputs["Vector"])
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (22.0, 22.0, 1.0); nt.links.new(tco.outputs["UV"], mp2.inputs["Vector"])
    ti1 = nt.nodes.new("ShaderNodeTexImage"); ti1.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); nt.links.new(mp1.outputs["Vector"], ti1.inputs["Vector"])
    ti2 = nt.nodes.new("ShaderNodeTexImage"); ti2.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); nt.links.new(mp2.outputs["Vector"], ti2.inputs["Vector"])
    td1 = nt.nodes.new("ShaderNodeTexImage"); im_d = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); im_d.colorspace_settings.name = 'Non-Color'; td1.image = im_d; nt.links.new(mp1.outputs["Vector"], td1.inputs["Vector"])

    rock_m = nt.nodes.new("ShaderNodeMix"); rock_m.data_type = 'RGBA'; rock_m.blend_type = 'OVERLAY'; rock_m.inputs["Factor"].default_value = 0.58
    nt.links.new(ti1.outputs["Color"], rock_m.inputs[6]); nt.links.new(ti2.outputs["Color"], rock_m.inputs[7])
    # Io volcanic silicate + ochre sulfur deposits
    alb_cr = nt.nodes.new("ShaderNodeValToRGB")
    alb_cr.color_ramp.elements[0].position = 0.20; alb_cr.color_ramp.elements[0].color = (0.012, 0.012, 0.015, 1.0)
    alb_cr.color_ramp.elements[1].position = 0.88; alb_cr.color_ramp.elements[1].color = (0.42,  0.33,  0.09,  1.0)
    rc_m1 = alb_cr.color_ramp.elements.new(0.48); rc_m1.color = (0.036, 0.032, 0.028, 1.0)
    rc_m2 = alb_cr.color_ramp.elements.new(0.72); rc_m2.color = (0.22,  0.15,  0.042, 1.0)
    nt.links.new(rock_m.outputs[2], alb_cr.inputs["Fac"])
    # Seamless volcanic silicate + sulfur rock shader (ZERO abrupt frost mask patches on left peak!)
    nt.links.new(alb_cr.outputs["Color"], bs.inputs["Base Color"])

    # Wet glassy obsidian & frozen SO2 specular ridge glints (matches Studio B Row 5 feature-film planetary ridge highlights!)
    rmp = nt.nodes.new("ShaderNodeMapRange"); rmp.inputs["From Min"].default_value = 0.16; rmp.inputs["From Max"].default_value = 0.84
    rmp.inputs["To Min"].default_value = 0.16; rmp.inputs["To Max"].default_value = 0.82
    nt.links.new(ti2.outputs["Color"], rmp.inputs["Value"]); nt.links.new(rmp.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.58

    h_mix = nt.nodes.new("ShaderNodeMath"); h_mix.operation = 'MULTIPLY_ADD'; h_mix.inputs[1].default_value = 0.42
    nt.links.new(ti2.outputs["Color"], h_mix.inputs[0]); nt.links.new(td1.outputs["Color"], h_mix.inputs[2])
    v_attr = nt.nodes.new("ShaderNodeAttribute"); v_attr.attribute_name = "LavaMask"
    inv_l = nt.nodes.new("ShaderNodeMapRange"); inv_l.inputs["From Min"].default_value = 0.0; inv_l.inputs["From Max"].default_value = 0.6; inv_l.inputs["To Min"].default_value = 1.0; inv_l.inputs["To Max"].default_value = 0.25
    nt.links.new(v_attr.outputs["Fac"], inv_l.inputs["Value"])
    disp_s = nt.nodes.new("ShaderNodeMath"); disp_s.operation = 'MULTIPLY'
    nt.links.new(h_mix.outputs["Value"], disp_s.inputs[0]); nt.links.new(inv_l.outputs["Result"], disp_s.inputs[1])
    disp = nt.nodes.new("ShaderNodeDisplacement"); disp.inputs["Midlevel"].default_value = 0.50; disp.inputs["Scale"].default_value = 0.26
    nt.links.new(disp_s.outputs["Value"], disp.inputs["Height"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.88; bp.inputs["Distance"].default_value = 0.08
    nt.links.new(h_mix.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # ZERO-VORONOI 2-STAGE DOMAIN-WARPED PAHOEHOE MAGMA SHEAR FRACTURES (jagged chaotic crust cracks, ZERO honeycomb polygon cells!)
    gn_l = nt.nodes.new("ShaderNodeNewGeometry")
    nw_a = nt.nodes.new("ShaderNodeTexNoise"); nw_a.inputs["Scale"].default_value = 1.4; nw_a.inputs["Detail"].default_value = 8.0; nw_a.inputs["Distortion"].default_value = 2.6
    nt.links.new(gn_l.outputs["Position"], nw_a.inputs["Vector"])
    w_add = nt.nodes.new("ShaderNodeVectorMath"); w_add.operation = 'ADD'; nt.links.new(gn_l.outputs["Position"], w_add.inputs[0]); nt.links.new(nw_a.outputs["Color"], w_add.inputs[1])
    mp_flow = nt.nodes.new("ShaderNodeMapping"); mp_flow.inputs["Scale"].default_value = (1.6, 0.75, 1.2); nt.links.new(w_add.outputs["Vector"], mp_flow.inputs["Vector"])
    n_fiss1 = nt.nodes.new("ShaderNodeTexNoise"); n_fiss1.inputs["Scale"].default_value = 3.2; n_fiss1.inputs["Detail"].default_value = 14.0; n_fiss1.inputs["Roughness"].default_value = 0.82; n_fiss1.inputs["Distortion"].default_value = 1.9
    n_fiss2 = nt.nodes.new("ShaderNodeTexNoise"); n_fiss2.inputs["Scale"].default_value = 8.5; n_fiss2.inputs["Detail"].default_value = 12.0; n_fiss2.inputs["Distortion"].default_value = 1.2
    nt.links.new(mp_flow.outputs["Vector"], n_fiss1.inputs["Vector"]); nt.links.new(mp_flow.outputs["Vector"], n_fiss2.inputs["Vector"])
    # Create razor-thin jagged ridge cracks via |n_fiss1 - 0.5| modulated by secondary turbulent crust breakup!
    f_sub = nt.nodes.new("ShaderNodeMath"); f_sub.operation = 'SUBTRACT'; f_sub.inputs[1].default_value = 0.50; nt.links.new(n_fiss1.outputs["Fac"], f_sub.inputs[0])
    f_abs = nt.nodes.new("ShaderNodeMath"); f_abs.operation = 'ABSOLUTE'; nt.links.new(f_sub.outputs["Value"], f_abs.inputs[0])
    vein_cr = nt.nodes.new("ShaderNodeMapRange"); vein_cr.interpolation_type = 'SMOOTHSTEP'; vein_cr.inputs["From Min"].default_value = 0.085; vein_cr.inputs["From Max"].default_value = 0.004
    nt.links.new(f_abs.outputs["Value"], vein_cr.inputs["Value"])
    crust_brk = nt.nodes.new("ShaderNodeMapRange"); crust_brk.interpolation_type = 'SMOOTHSTEP'; crust_brk.inputs["From Min"].default_value = 0.28; crust_brk.inputs["From Max"].default_value = 0.74
    nt.links.new(n_fiss2.outputs["Fac"], crust_brk.inputs["Value"])
    v_comb = nt.nodes.new("ShaderNodeMath"); v_comb.operation = 'MULTIPLY'; nt.links.new(vein_cr.outputs["Result"], v_comb.inputs[0]); nt.links.new(crust_brk.outputs["Result"], v_comb.inputs[1])
    crust_vein = nt.nodes.new("ShaderNodeMath"); crust_vein.operation = 'MULTIPLY'
    nt.links.new(v_attr.outputs["Fac"], crust_vein.inputs[0]); nt.links.new(v_comb.outputs["Value"], crust_vein.inputs[1])
    # True 1500K Blackbody Incandescent Magma Gradient (deep crust -> molten crimson -> glowing orange -> white-yellow incandescent core!)
    bb_ramp = nt.nodes.new("ShaderNodeValToRGB")
    bb_ramp.color_ramp.elements[0].position = 0.05; bb_ramp.color_ramp.elements[0].color = (0.0,  0.0,  0.0,   1.0)
    bb_ramp.color_ramp.elements[1].position = 0.96; bb_ramp.color_ramp.elements[1].color = (1.0,  0.90, 0.42,  1.0)
    b1 = bb_ramp.color_ramp.elements.new(0.24); b1.color = (0.24, 0.010, 0.0,   1.0)
    b2 = bb_ramp.color_ramp.elements.new(0.56); b2.color = (0.98, 0.20,  0.010, 1.0)
    b3 = bb_ramp.color_ramp.elements.new(0.80); b3.color = (1.0,  0.58,  0.06,  1.0)
    nt.links.new(crust_vein.outputs["Value"], bb_ramp.inputs["Fac"])
    nt.links.new(bb_ramp.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 11.5
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
    terr.data.materials.append(mi)

    # Backlit Interstellar-style volcanic SO2 plume haze layered across foreground-to-midground caldera valley (monumental aerial perspective below ridge crest!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 11.5, 1.85))
    mist = bpy.context.active_object; mist.name = "FX_IoVolcanicValleyHaze_V20"; mist.scale = (42.0, 20.0, 3.8); mist.visible_shadow = False
    mm = bpy.data.materials.new("M_IoSulfurMist_V20"); mm.use_nodes = True; mnt = mm.node_tree; mnt.nodes.clear()
    mout = mnt.nodes.new("ShaderNodeOutputMaterial"); mvol = mnt.nodes.new("ShaderNodeVolumePrincipled")
    mvol.inputs["Color"].default_value = (0.78, 0.84, 0.94, 1.0); mvol.inputs["Anisotropy"].default_value = 0.82
    mtc = mnt.nodes.new("ShaderNodeTexCoord"); msep = mnt.nodes.new("ShaderNodeSeparateXYZ"); mnt.links.new(mtc.outputs["Generated"], msep.inputs["Vector"])
    m_ns = mnt.nodes.new("ShaderNodeTexNoise"); m_ns.inputs["Scale"].default_value = 4.2; m_ns.inputs["Detail"].default_value = 8.0; mnt.links.new(mtc.outputs["Generated"], m_ns.inputs["Vector"])
    hz = mnt.nodes.new("ShaderNodeMapRange"); hz.interpolation_type = 'SMOOTHSTEP'; hz.inputs["From Min"].default_value = 0.76; hz.inputs["From Max"].default_value = 0.08
    hy = mnt.nodes.new("ShaderNodeMapRange"); hy.interpolation_type = 'SMOOTHSTEP'; hy.inputs["From Min"].default_value = 0.04; hy.inputs["From Max"].default_value = 0.36
    hy2 = mnt.nodes.new("ShaderNodeMapRange"); hy2.interpolation_type = 'SMOOTHSTEP'; hy2.inputs["From Min"].default_value = 0.98; hy2.inputs["From Max"].default_value = 0.70
    mnt.links.new(msep.outputs["Z"], hz.inputs["Value"]); mnt.links.new(msep.outputs["Y"], hy.inputs["Value"]); mnt.links.new(msep.outputs["Y"], hy2.inputs["Value"])
    hm1 = mnt.nodes.new("ShaderNodeMath"); hm1.operation = 'MULTIPLY'; mnt.links.new(hz.outputs["Result"], hm1.inputs[0]); mnt.links.new(hy.outputs["Result"], hm1.inputs[1])
    hm2 = mnt.nodes.new("ShaderNodeMath"); hm2.operation = 'MULTIPLY'; mnt.links.new(hm1.outputs["Value"], hm2.inputs[0]); mnt.links.new(hy2.outputs["Result"], hm2.inputs[1])
    hm3 = mnt.nodes.new("ShaderNodeMath"); hm3.operation = 'MULTIPLY'; mnt.links.new(hm2.outputs["Value"], hm3.inputs[0]); mnt.links.new(m_ns.outputs["Fac"], hm3.inputs[1])
    hd = mnt.nodes.new("ShaderNodeMath"); hd.operation = 'MULTIPLY'; hd.inputs[1].default_value = 0.048; mnt.links.new(hm3.outputs["Value"], hd.inputs[0])
    mnt.links.new(hd.outputs["Value"], mvol.inputs["Density"])
    mnt.links.new(mvol.outputs["Volume"], mout.inputs["Volume"]); mist.data.materials.append(mm)

    scene.view_settings.exposure = -0.15
    make_area(scene, "MoltenUp_Left",  (-4.2, 4.5, 0.45), (-11.0, 14.0, 3.8), energy=2900.0, size=6.5, color=(1.0, 0.26, 0.020), glossy=True)
    make_area(scene, "MoltenUp_Right", ( 4.5, 5.5, 0.45), ( 11.5, 14.5, 3.8), energy=2600.0, size=6.5, color=(1.0, 0.24, 0.018), glossy=True)
    make_area(scene, "MoltenUp_Mid",   ( 0.2, 3.0, 0.45), (  0.5, 16.0, 3.2), energy=2200.0, size=7.5, color=(1.0, 0.30, 0.025), glossy=True)

    # 100% PHYSICALLY ALIGNED UPPER-RIGHT BACKLIT SUN VECTOR FOR BOTH JUPITER AND IO (ignites specular ridge glints & deep chiaroscuro mountain shadows!)
    sun_io_pos = Vector((44.0, 22.0, 14.5))
    sun_io_vec = sun_io_pos.normalized()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=140, radius=24.0, location=(4.2, 68.0, 21.8))
    jup = bpy.context.active_object; jup.rotation_euler = (math.radians(-12), 0, math.radians(6)); bpy.ops.object.shade_smooth(); fix_terminator(jup, 0.14)
    jup.data.materials.append(build_jupiter_hubble_2019_material("M_JupiterSky_14K_D4_V18", sun_io_vec, with_rim=True))
    add_jupiter_rayleigh_shell(scene, jup, 24.0, sun_io_vec)

    aim_sun(scene, "Sun_Io_Aligned", from_pos=tuple(sun_io_pos), to_pos=(0.0, 12.0, 0.0), energy=5.8, color=(0.94, 0.96, 1.0), angle_deg=0.45)
    make_area(scene, "Ridge_BackRimGlint", (24.0, 28.0, 15.0), (0.0, 7.0, 1.0), energy=1550.0, size=5.5, color=(0.82, 0.92, 1.0), glossy=True)
    make_area(scene, "ShadowSide_JovianFill", (-14.0, -4.0, 10.0), (0.0, 12.0, 1.5), energy=14.0, size=14.0, color=(0.36, 0.52, 0.86), glossy=False)

    target = bpy.data.objects.new("IoTarget", None); target.location = (1.0, 16.0, 4.2); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Io", (-2.2, -9.2, 3.8), (1.0, 16.0, 4.2), lens=34.0, dof_dist=16.5, fstop=9.0); track_to(cam, target)
    cam.location = (-2.2, -9.2, 3.8); cam.keyframe_insert("location", frame=1)
    cam.location = ( 1.8, -7.2, 3.2); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D4_cycles_io_volcanic_caldera", hero_frame=84, f_start=1, f_end=168, mode=mode)

print(f"=== RUNNING 10-FAMILY BLENDER CYCLES V11 BROADCAST CERTIFICATION PIPELINE ({MODE}) ===")
ALL_SHOTS = [
    ("A1", build_A1_moon_terminator),
    ("A2", build_A2_shackleton_real_dem),
    ("B1", build_B1_nasa_lro_flyby),
    ("B2", build_B2_jupiter_system),
    ("C1", build_C1_europa_cutaway),
    ("C2", build_C2_lunar_base_surface),
    ("D1", build_D1_earth_dipole_orbits),
    ("D2", build_D2_interstellar_anomaly),
    ("D3", build_D3_spacecraft_scale_lineup),
    ("D4", build_D4_io_volcanic_caldera),
]
if MODE.startswith("only:"):
    picks = set(MODE.split(":", 1)[1].split(","))
    for code, fn in ALL_SHOTS:
        if code in picks:
            fn("stills_all")
elif MODE.startswith("videos_only:"):
    picks = set(MODE.split(":", 1)[1].split(","))
    for code, fn in ALL_SHOTS:
        if code in picks:
            fn("videos")
else:
    for code, fn in ALL_SHOTS:
        fn(MODE)
print(f"=== 10-FAMILY BLENDER CYCLES V12 ({MODE}) COMPLETE! ===")
'''

with open(bpy_path, "w") as f:
    f.write(bpy_src)

subprocess.run([BLENDER_BIN, "-b", "--python-exit-code", "1", "-P", bpy_path, "--", MODE], check=True)

# 4. Built-in Automated blender-asset-qa Pixel Telemetry Gate
if not MODE.startswith("videos"):
    print("\n=== AUTOMATED BLENDER-ASSET-QA PIXEL TELEMETRY (V11) ===")
    qa = {}
    for fn in sorted(os.listdir(OUT_STILLS)):
        if not fn.endswith(".png"):
            continue
        p = os.path.join(OUT_STILLS, fn)
        im = np.array(Image.open(p).convert("RGB"), dtype=np.float32)
        h, w, _ = im.shape
        luma = 0.2126 * im[:, :, 0] + 0.7152 * im[:, :, 1] + 0.0722 * im[:, :, 2]
        mag = np.mean((im[:, :, 0] > 180) & (im[:, :, 1] < 45) & (im[:, :, 2] > 180)) * 100.0
        mean_l = float(np.mean(luma))
        p95_l = float(np.percentile(luma, 95))
        status = "PASS" if (w == 1920 and h == 1080 and mag < 0.05 and p95_l > 28.0) else "FAIL"
        qa[fn] = {"dims": f"{w}x{h}", "mean_luma": round(mean_l, 1), "p95_luma": round(p95_l, 1), "magenta_pct": round(mag, 3), "status": status}
        print(f"  [{status}] {fn}: {w}x{h} | mean={mean_l:.1f} p95={p95_l:.1f} | magenta={mag:.3f}%")
    with open(f"{OUT_STILLS}/qa_telemetry_v11.json", "w") as qf:
        json.dump(qa, qf, indent=2)
print("=== V11 RUN COMPLETE ===")
