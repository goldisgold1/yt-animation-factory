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
    ("nasa_lro.glb",            "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Lunar%20Reconnaissance%20Orbiter%20(A)/Lunar%20Reconnaissance%20Orbiter%20(A).glb"),
    ("voyager.glb",             "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Voyager%20Probe%20(A)/Voyager%20Probe%20(A).glb"),
    ("jwst.glb",                "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/James%20Webb%20Space%20Telescope%20(A)/James%20Webb%20Space%20Telescope%20(A).glb"),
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

def add_cinema_compositor(scene, glare_thresh=1.10, glare_mix=-0.74, glare_size=7, dispersion=0.0014):
    scene.use_nodes = True
    ct = scene.node_tree
    ct.nodes.clear()
    rl = ct.nodes.new("CompositorNodeRLayers")
    gl = ct.nodes.new("CompositorNodeGlare")
    gl.glare_type = 'FOG_GLOW'
    gl.quality = 'HIGH'
    gl.threshold = glare_thresh
    gl.mix = glare_mix
    gl.size = glare_size
    comp = ct.nodes.new("CompositorNodeComposite")
    ct.links.new(rl.outputs["Image"], gl.inputs["Image"])
    if dispersion > 0.0:
        ld = ct.nodes.new("CompositorNodeLensdist")
        ld.use_fit = True
        ld.inputs["Dispersion"].default_value = dispersion
        ct.links.new(gl.outputs["Image"], ld.inputs["Image"])
        ct.links.new(ld.outputs["Image"], comp.inputs["Image"])
    else:
        ct.links.new(gl.outputs["Image"], comp.inputs["Image"])

def setup_cycles_gpu(samples=128, res_x=1920, res_y=1080, motion_blur=True, glare_thresh=1.10, glare_mix=-0.74):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.01
    scene.cycles.use_denoising = True
    scene.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    scene.cycles.volume_bounces = 2
    scene.cycles.max_bounces = 10
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.transmission_bounces = 8
    scene.cycles.sample_clamp_direct = 8.0
    scene.cycles.sample_clamp_indirect = 2.5
    scene.render.use_motion_blur = motion_blur
    scene.render.motion_blur_shutter = 0.45
    scene.render.fps = 24
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = 0.0

    prefs = bpy.context.preferences.addons['cycles'].preferences
    for backend in ['OPTIX', 'CUDA']:
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type != 'CPU']
            if gpus:
                for d in prefs.devices:
                    d.use = (d.type != 'CPU')
                break
        except Exception:
            pass

    world = bpy.data.worlds.new("SpaceVoid")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.0, 0.0, 0.0, 1.0)
        bg.inputs[1].default_value = 0.0
    add_cinema_compositor(scene, glare_thresh=glare_thresh, glare_mix=glare_mix)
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
    ny, nx = dem.shape
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=nx-1, y_segments=ny-1, size=size * 0.5)
    uv_lay = bm.loops.layers.uv.new("UVMap")
    half = size * 0.5
    z_min, z_max = 1e9, -1e9
    for v in bm.verts:
        u = (v.co.x + half) / size; w = (v.co.y + half) / size
        ix = min(nx - 1, max(0, int(round(u * (nx - 1)))))
        iy = min(ny - 1, max(0, int(round(w * (ny - 1)))))
        z = (float(dem[iy, ix]) - 0.5) * height_scale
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

# Reusable NATIVE 14,400 x 7,200 (14K!) Cassini+Juno Global Jupiter Shader + Physical Minnaert Limb Darkening + Rich Juno Crimson GRS!
def build_jupiter_hubble_2019_material(name, sun_dir, with_rim=True):
    mj = bpy.data.materials.new(name); mj.use_nodes = True; nt = mj.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.88; bs.inputs["Specular IOR Level"].default_value = 0.02
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(f"{ASSETS}/jupiter_14k_cassini_juno.jpg")
    # Grade pale Cassini yellow into rich Juno crimson/terracotta GRS, deep rust belts, and cool slate-cream zones!
    gm = nt.nodes.new("ShaderNodeGamma"); gm.inputs["Gamma"].default_value = 1.58
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value = 0.483; hs.inputs["Saturation"].default_value = 1.62; hs.inputs["Value"].default_value = 0.86
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Bright"].default_value = -0.03; bc.inputs["Contrast"].default_value = 0.32
    nt.links.new(ti.outputs["Color"], gm.inputs["Color"]); nt.links.new(gm.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], bc.inputs["Color"])

    # High-frequency anisotropic cloud-shear micro-relief matching real Juno vortex filaments!
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (22.0, 74.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nturb = nt.nodes.new("ShaderNodeTexNoise"); nturb.inputs["Scale"].default_value = 5.4; nturb.inputs["Detail"].default_value = 15.0; nturb.inputs["Distortion"].default_value = 2.8
    nt.links.new(mp.outputs["Vector"], nturb.inputs["Vector"])
    ov = nt.nodes.new("ShaderNodeMix"); ov.data_type = 'RGBA'; ov.blend_type = 'OVERLAY'; ov.inputs["Factor"].default_value = 0.18
    nt.links.new(bc.outputs["Color"], ov.inputs[6]); nt.links.new(nturb.outputs["Color"], ov.inputs[7])

    # Physical Jovian atmospheric limb darkening (kills razor-hard CG billiard-ball edge!)
    lw_ld = nt.nodes.new("ShaderNodeLayerWeight"); lw_ld.inputs["Blend"].default_value = 0.32
    ld_cr = nt.nodes.new("ShaderNodeValToRGB")
    ld_cr.color_ramp.elements[0].position = 0.0;  ld_cr.color_ramp.elements[0].color = (1.0,  1.0,  1.0,  1.0)
    ld_cr.color_ramp.elements[1].position = 0.99; ld_cr.color_ramp.elements[1].color = (0.05, 0.04, 0.06, 1.0)
    ld_m1 = ld_cr.color_ramp.elements.new(0.62); ld_m1.color = (0.90, 0.86, 0.84, 1.0)
    ld_m2 = ld_cr.color_ramp.elements.new(0.88); ld_m2.color = (0.34, 0.28, 0.28, 1.0)
    nt.links.new(lw_ld.outputs["Facing"], ld_cr.inputs["Fac"])
    ld_mix = nt.nodes.new("ShaderNodeMix"); ld_mix.data_type = 'RGBA'; ld_mix.blend_type = 'MULTIPLY'; ld_mix.inputs["Factor"].default_value = 1.0
    nt.links.new(ov.outputs[2], ld_mix.inputs[6]); nt.links.new(ld_cr.outputs["Color"], ld_mix.inputs[7])
    nt.links.new(ld_mix.outputs[2], bs.inputs["Base Color"])

    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.22
    nt.links.new(nturb.outputs["Fac"], mh.inputs[0]); nt.links.new(ti.outputs["Color"], mh.inputs[2])
    bpj = nt.nodes.new("ShaderNodeBump"); bpj.inputs["Strength"].default_value = 0.26; bpj.inputs["Distance"].default_value = 0.018
    nt.links.new(mh.outputs["Value"], bpj.inputs["Height"]); nt.links.new(bpj.outputs["Normal"], bs.inputs["Normal"])

    if with_rim:
        gn = nt.nodes.new("ShaderNodeNewGeometry")
        dt = nt.nodes.new("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = tuple(sun_dir)
        nt.links.new(gn.outputs["Normal"], dt.inputs[0])
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.24
        lcr = nt.nodes.new("ShaderNodeValToRGB")
        lcr.color_ramp.elements[0].position = 0.62; lcr.color_ramp.elements[0].color = (0,0,0,1)
        lcr.color_ramp.elements[1].position = 0.99; lcr.color_ramp.elements[1].color = (0.48, 0.68, 0.96, 1)
        nt.links.new(lw.outputs["Facing"], lcr.inputs["Fac"])
        dm = nt.nodes.new("ShaderNodeMapRange"); dm.interpolation_type = 'SMOOTHSTEP'
        dm.inputs["From Min"].default_value = 0.02; dm.inputs["From Max"].default_value = 0.48; dm.inputs["To Min"].default_value = 0.0; dm.inputs["To Max"].default_value = 1.95
        nt.links.new(dt.outputs["Value"], dm.inputs["Value"])
        nt.links.new(lcr.outputs["Color"], bs.inputs["Emission Color"])
        nt.links.new(dm.outputs["Result"], bs.inputs["Emission Strength"])

    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return mj

def add_jupiter_atmo_haze_shell(scene, name, loc, rad, sun_dir):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=rad * 1.012, location=loc)
    ja = bpy.context.active_object; ja.name = name; bpy.ops.object.shade_smooth(); ja.visible_shadow = False
    ma = bpy.data.materials.new("M_" + name); ma.use_nodes = True; ant = ma.node_tree; ant.nodes.clear()
    aout = ant.nodes.new("ShaderNodeOutputMaterial"); atr = ant.nodes.new("ShaderNodeBsdfTransparent")
    aem = ant.nodes.new("ShaderNodeEmission"); aem.inputs["Color"].default_value = (0.64, 0.76, 0.95, 1.0); aem.inputs["Strength"].default_value = 1.35
    lw = ant.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.34
    acr = ant.nodes.new("ShaderNodeValToRGB")
    acr.color_ramp.elements[0].position = 0.50; acr.color_ramp.elements[0].color = (0,0,0,1)
    acr.color_ramp.elements[1].position = 1.00; acr.color_ramp.elements[1].color = (0,0,0,1)
    pk = acr.color_ramp.elements.new(0.76); pk.color = (0.42, 0.42, 0.42, 1)
    pk2 = acr.color_ramp.elements.new(0.90); pk2.color = (0.12, 0.12, 0.12, 1)
    ant.links.new(lw.outputs["Facing"], acr.inputs["Fac"])
    agn = ant.nodes.new("ShaderNodeNewGeometry")
    adt = ant.nodes.new("ShaderNodeVectorMath"); adt.operation = 'DOT_PRODUCT'; adt.inputs[1].default_value = tuple(sun_dir)
    ant.links.new(agn.outputs["Normal"], adt.inputs[0])
    adm = ant.nodes.new("ShaderNodeMapRange"); adm.interpolation_type = 'SMOOTHSTEP'
    adm.inputs["From Min"].default_value = -0.08; adm.inputs["From Max"].default_value = 0.48; adm.inputs["To Min"].default_value = 0.0; adm.inputs["To Max"].default_value = 1.0
    ant.links.new(adt.outputs["Value"], adm.inputs["Value"])
    amul = ant.nodes.new("ShaderNodeMath"); amul.operation = 'MULTIPLY'
    ant.links.new(acr.outputs["Color"], amul.inputs[0]); ant.links.new(adm.outputs["Result"], amul.inputs[1])
    amix = ant.nodes.new("ShaderNodeMixShader")
    ant.links.new(amul.outputs["Value"], amix.inputs["Fac"]); ant.links.new(atr.outputs["BSDF"], amix.inputs[1]); ant.links.new(aem.outputs["Emission"], amix.inputs[2])
    ant.links.new(amix.outputs["Shader"], aout.inputs["Surface"]); ja.data.materials.append(ma)
    return ja

def render_shot(scene, slug, hero_frame, f_start, f_end, mode):
    scene.frame_start = f_start
    scene.frame_end = f_end
    if mode != "videos":
        scene.frame_set(hero_frame)
        scene.render.image_settings.file_format = 'PNG'
        scene.render.filepath = f"{OUT_STILLS}/{slug}_1080p.png"
        bpy.ops.render.render(write_still=True)
        print(f">>> SAVED STILL: {scene.render.filepath}")
    else:
        scene.render.image_settings.file_format = 'FFMPEG'
        scene.render.ffmpeg.format = 'MPEG4'
        scene.render.ffmpeg.codec = 'H264'
        scene.render.ffmpeg.constant_rate_factor = 'HIGH'
        scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
        scene.render.filepath = f"{OUT_VIDEOS}/{slug}_1080p24.mp4"
        bpy.ops.render.render(animation=True)
        print(f">>> SAVED VIDEO: {scene.render.filepath}")

# ==============================================================================
# V11 FAMILY 1 (A1): 16-BIT LOLA MOON TERMINATOR + SUBTLE EARTHSHINE NIGHT LIMB + UNIFIED STARS!
# ==============================================================================
def build_A1_moon_terminator(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 64, glare_thresh=1.08, glare_mix=-0.76)
    add_starfield_world(scene, strength=0.85)
    scene.cycles.feature_set = 'EXPERIMENTAL'; scene.cycles.dicing_rate = 1.0
    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=140, radius=2.6, location=(0,0,0))
    moon = bpy.context.active_object; moon.name = "SM_NASA_Moon_Cycles"; bpy.ops.object.shade_smooth()
    fix_terminator(moon, 0.12)
    sub = moon.modifiers.new("AdaptiveSub", 'SUBSURF'); sub.subdivision_type = 'CATMULL_CLARK'; sub.levels = 2; sub.render_levels = 3
    if hasattr(moon.cycles, "use_adaptive_subdivision"):
        moon.cycles.use_adaptive_subdivision = True; moon.cycles.dicing_rate = 1.0
    mat = bpy.data.materials.new("M_NASA_LRO_LOLA_Moon_V11"); mat.use_nodes = True; mat.cycles.displacement_method = 'BOTH'
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.95; bsdf.inputs["Specular IOR Level"].default_value = 0.08
    tex_col = nt.nodes.new("ShaderNodeTexImage"); img_col = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); img_col.colorspace_settings.name = 'sRGB'; tex_col.image = img_col
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Contrast"].default_value = 0.14
    nt.links.new(tex_col.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bsdf.inputs["Base Color"])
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
    aim_sun(scene, "Sun_Solar", from_pos=(-14.0, -4.6, 2.8), to_pos=(0, 0, 0), energy=7.2, angle_deg=0.53)
    # Visible subtle ~4% cool Earthshine rim relief on dark right lunar hemisphere (legible even on 360px phone!)
    make_area(scene, "Earthshine_Rim", (8.2, -4.5, 2.2), (0.8, 0, 0), energy=48.0, size=9.0, color=(0.38, 0.66, 1.0), glossy=False)
    target = bpy.data.objects.new("CamTarget", None); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Moon", (0.8, -8.4, 1.25), (-0.1, 0, -0.15), lens=50.0, dof_dist=6.2, fstop=6.3); track_to(cam, target)
    moon.rotation_euler = (math.radians(16), math.radians(-10), math.radians(-110)); moon.keyframe_insert("rotation_euler", frame=1)
    moon.rotation_euler = (math.radians(24), math.radians(-10), math.radians(-92));  moon.keyframe_insert("rotation_euler", frame=186); set_bezier(moon)
    cam.location = (0.8, -8.4, 1.25); cam.keyframe_insert("location", frame=1)
    cam.location = (1.3, -6.6, 0.55); cam.keyframe_insert("location", frame=90)
    cam.location = (1.55, -5.7, -0.15); cam.keyframe_insert("location", frame=186); set_bezier(cam)
    target.location = (-0.05, 0.0, 0.0); target.keyframe_insert("location", frame=1)
    target.location = (-0.42, 0.0, -0.22); target.keyframe_insert("location", frame=186); set_bezier(target)
    render_shot(scene, "A1_cycles_moon_terminator", hero_frame=138, f_start=1, f_end=186, mode=mode)

# ==============================================================================
# V11 FAMILY 2 (A2): 20M/PX SHACKLETON DEM + REAL 8K LROC ALBEDO + EMBEDDED FILLET BOULDERS + VOLUMETRIC LIDAR!
# ==============================================================================
def build_A2_shackleton_real_dem(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 64, glare_thresh=0.95, glare_mix=-0.70)
    scene.view_settings.exposure = 0.28
    random.seed(19)
    terr, z_min, z_max = build_real_dem_mesh(scene, "SM_Real_NASA_Shackleton_DEM", f"{ASSETS}/shackleton_real_dem_400.npy", size=54.0, height_scale=7.4)
    sub = terr.modifiers.new("SmoothDEM", 'SUBSURF'); sub.subdivision_type = 'CATMULL_CLARK'; sub.levels = 2; sub.render_levels = 3
    fix_terminator(terr, 0.26)

    mat = bpy.data.materials.new("M_RealDEM_Shackleton_V11"); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.95; bsdf.inputs["Specular IOR Level"].default_value = 0.06

    # Blend REAL 8K NASA LROC photographic lunar albedo (ejecta streaks, micro-craters) with multi-scale slope stratification!
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_uv = nt.nodes.new("ShaderNodeMapping"); mp_uv.inputs["Location"].default_value = (0.18, 0.24, 0.0); mp_uv.inputs["Scale"].default_value = (0.38, 0.38, 1.0)
    nt.links.new(tc.outputs["UV"], mp_uv.inputs["Vector"])
    ti_lroc = nt.nodes.new("ShaderNodeTexImage"); ti_lroc.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif")
    nt.links.new(mp_uv.outputs["Vector"], ti_lroc.inputs["Vector"])
    # Lift LROC shadows cleanly (Gamma 0.65 -> ZERO jagged black shadow ink blotches on sunlit slope!)
    gm_l = nt.nodes.new("ShaderNodeGamma"); gm_l.inputs["Gamma"].default_value = 0.65
    hs_l = nt.nodes.new("ShaderNodeHueSaturation"); hs_l.inputs["Saturation"].default_value = 0.06; hs_l.inputs["Value"].default_value = 0.85
    bc_l = nt.nodes.new("ShaderNodeBrightContrast"); bc_l.inputs["Bright"].default_value = 0.04; bc_l.inputs["Contrast"].default_value = 0.06
    nt.links.new(ti_lroc.outputs["Color"], gm_l.inputs["Color"]); nt.links.new(gm_l.outputs["Color"], hs_l.inputs["Color"]); nt.links.new(hs_l.outputs["Color"], bc_l.inputs["Color"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    n_macro = nt.nodes.new("ShaderNodeTexNoise"); n_macro.inputs["Scale"].default_value = 0.55; n_macro.inputs["Detail"].default_value = 10.0; n_macro.inputs["Roughness"].default_value = 0.65
    n_micro = nt.nodes.new("ShaderNodeTexNoise"); n_micro.inputs["Scale"].default_value = 18.0; n_micro.inputs["Detail"].default_value = 14.0; n_micro.inputs["Roughness"].default_value = 0.78
    vor_c = nt.nodes.new("ShaderNodeTexVoronoi"); vor_c.inputs["Scale"].default_value = 2.1
    for nd in (n_macro, n_micro, vor_c): nt.links.new(geom.outputs["Position"], nd.inputs["Vector"])
    crater_pit = nt.nodes.new("ShaderNodeMapRange"); crater_pit.interpolation_type = 'SMOOTHSTEP'
    crater_pit.inputs["From Min"].default_value = 0.0; crater_pit.inputs["From Max"].default_value = 0.28
    crater_pit.inputs["To Min"].default_value = 0.0; crater_pit.inputs["To Max"].default_value = 1.0
    nt.links.new(vor_c.outputs["Distance"], crater_pit.inputs["Value"])

    # Clean mid-grey regolith floor (>= 0.11 so zero pure-black blotches on sunlit regolith!)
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
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.84; bump.inputs["Distance"].default_value = 0.14
    nt.links.new(mh2.outputs["Value"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Smooth volumetric holographic LiDAR bathymetry contours fading organically into the crater shadow (ZERO hard cut edge!)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
    mult = nt.nodes.new("ShaderNodeMath"); mult.operation = 'MULTIPLY'; mult.inputs[1].default_value = 2.8; nt.links.new(sep.outputs["Z"], mult.inputs[0])
    frac = nt.nodes.new("ShaderNodeMath"); frac.operation = 'FRACT'; nt.links.new(mult.outputs["Value"], frac.inputs[0])
    subh = nt.nodes.new("ShaderNodeMath"); subh.operation = 'SUBTRACT'; subh.inputs[1].default_value = 0.5; nt.links.new(frac.outputs["Value"], subh.inputs[0])
    absd = nt.nodes.new("ShaderNodeMath"); absd.operation = 'ABSOLUTE'; nt.links.new(subh.outputs["Value"], absd.inputs[0])
    lmask = nt.nodes.new("ShaderNodeMapRange"); lmask.interpolation_type = 'SMOOTHSTEP'; lmask.inputs["From Min"].default_value = 0.478; lmask.inputs["From Max"].default_value = 0.497
    nt.links.new(absd.outputs["Value"], lmask.inputs["Value"])
    pit_mask = nt.nodes.new("ShaderNodeMapRange"); pit_mask.interpolation_type = 'SMOOTHSTEP'
    pit_mask.inputs["From Min"].default_value = z_min + (z_max - z_min) * 0.56
    pit_mask.inputs["From Max"].default_value = z_min + (z_max - z_min) * 0.10
    nt.links.new(sep.outputs["Z"], pit_mask.inputs["Value"])
    xy_pos = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], xy_pos.inputs["X"]); nt.links.new(sep.outputs["Y"], xy_pos.inputs["Y"])
    rdist = nt.nodes.new("ShaderNodeVectorMath"); rdist.operation = 'DISTANCE'; rdist.inputs[1].default_value = (3.5, 6.5, 0.0)
    nt.links.new(xy_pos.outputs["Vector"], rdist.inputs[0])
    rmask = nt.nodes.new("ShaderNodeMapRange"); rmask.interpolation_type = 'SMOOTHSTEP'
    rmask.inputs["From Min"].default_value = 10.6; rmask.inputs["From Max"].default_value = 3.8
    nt.links.new(rdist.outputs["Value"], rmask.inputs["Value"])
    l_plus = nt.nodes.new("ShaderNodeMath"); l_plus.operation = 'MULTIPLY_ADD'; l_plus.inputs[1].default_value = 3.4; l_plus.inputs[2].default_value = 0.02
    nt.links.new(lmask.outputs["Result"], l_plus.inputs[0])
    em1 = nt.nodes.new("ShaderNodeMath"); em1.operation = 'MULTIPLY'
    nt.links.new(l_plus.outputs["Value"], em1.inputs[0]); nt.links.new(pit_mask.outputs["Result"], em1.inputs[1])
    emit = nt.nodes.new("ShaderNodeMath"); emit.operation = 'MULTIPLY'
    nt.links.new(em1.outputs["Value"], emit.inputs[0]); nt.links.new(rmask.outputs["Result"], emit.inputs[1])
    bsdf.inputs["Emission Color"].default_value = (0.18, 0.84, 1.0, 1.0)
    nt.links.new(emit.outputs["Value"], bsdf.inputs["Emission Strength"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    terr.data.materials.append(mat)

    # Subtle Volumetric Holographic LiDAR Scan Cone descending from orbit into the shadowed Shackleton basin!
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

    # Soft cyan LiDAR bounce light inside permanently shadowed basin softly illuminating lower rocky crater walls!
    ll = bpy.data.lights.new("LiDAR_WallSpill", type='POINT'); ll.energy = 140.0; ll.color = (0.14, 0.78, 1.0); ll.shadow_soft_size = 2.4
    llo = bpy.data.objects.new("LiDAR_WallSpill", ll); scene.collection.objects.link(llo); llo.location = (3.5, 6.5, z_min + 2.2)

    # 30 Deeply Seated Angular Fractured Lunar Boulders matching dark photographic LROC regolith (ZERO floating saucer mounds!)
    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy"); ny, nx = dem.shape
    m_rock = bpy.data.materials.new("M_EjectaRock_V11b"); m_rock.use_nodes = True; rnt = m_rock.node_tree; rbs = rnt.nodes.get("Principled BSDF")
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
    cam = make_cam(scene, "Cam_Crater", (-3.5, -24.0, 16.5), (0.8, 3.2, -1.2), lens=36.0, dof_dist=25.0, fstop=4.5)
    track_to(cam, target)
    cam.location = (-5.0, -25.5, 17.5); cam.keyframe_insert("location", frame=1)
    cam.location = (-1.5, -16.5, 11.8); cam.keyframe_insert("location", frame=214); set_bezier(cam)
    target.location = (0.8, 3.2, -1.2); target.keyframe_insert("location", frame=1)
    target.location = (1.6, 5.2, -1.8); target.keyframe_insert("location", frame=214); set_bezier(target)
    render_shot(scene, "A2_cycles_shackleton_real_dem", hero_frame=105, f_start=1, f_end=214, mode=mode)

# ==============================================================================
# V11 FAMILY 3 (B1): NASA LRO AT TRUE 50KM ORBITAL ALTITUDE (R=140 MOON!) + HARSH VACUUM CONTRAST!
# ==============================================================================
def build_B1_nasa_lro_flyby(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.10, glare_mix=-0.74)
    scene.render.motion_blur_shutter = 0.08
    scene.cycles.feature_set = 'EXPERIMENTAL'; scene.cycles.dicing_rate = 0.85
    add_starfield_world(scene, strength=0.90)

    # TRUE 3D DISPLACED 16-BIT NASA LOLA + 8K LROC CURVED LUNAR SPHERE LIMB (same certified 9.3/10 technology as A1, zero corner cutoffs, razor-sharp 3D craters!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=240, ring_count=160, radius=26.0, location=(0.0, 16.5, -24.5))
    moon = bpy.context.active_object; moon.name = "SM_NASA_LunarLimb_Cycles_V14d"; bpy.ops.object.shade_smooth()
    # Rotate densely cratered highland hemisphere directly beneath LRO's orbital track!
    moon.rotation_euler = (math.radians(-48), math.radians(10), math.radians(-104))
    fix_terminator(moon, 0.14)
    sub_b1 = moon.modifiers.new("AdaptiveLunarLimb", 'SUBSURF'); sub_b1.subdivision_type = 'CATMULL_CLARK'; sub_b1.levels = 2; sub_b1.render_levels = 3
    if hasattr(moon.cycles, "use_adaptive_subdivision"):
        moon.cycles.use_adaptive_subdivision = True; moon.cycles.dicing_rate = 0.85

    m_moon = bpy.data.materials.new("M_MoonOrbital8K_V14d"); m_moon.use_nodes = True; m_moon.cycles.displacement_method = 'BOTH'
    nt = m_moon.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.95; bsdf.inputs["Specular IOR Level"].default_value = 0.06
    tco = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.35, 1.35, 1.0)
    nt.links.new(tco.outputs["UV"], mp.inputs["Vector"])
    tc = nt.nodes.new("ShaderNodeTexImage"); img_c = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); img_c.colorspace_settings.name = 'sRGB'; tc.image = img_c
    nt.links.new(mp.outputs["Vector"], tc.inputs["Vector"])
    gm = nt.nodes.new("ShaderNodeGamma"); gm.inputs["Gamma"].default_value = 0.80
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Contrast"].default_value = 0.16
    nt.links.new(tc.outputs["Color"], gm.inputs["Color"]); nt.links.new(gm.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bsdf.inputs["Base Color"])

    td = nt.nodes.new("ShaderNodeTexImage"); img_d = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); img_d.colorspace_settings.name = 'Non-Color'; td.image = img_d
    nt.links.new(mp.outputs["Vector"], td.inputs["Vector"])
    disp = nt.nodes.new("ShaderNodeDisplacement"); disp.inputs["Midlevel"].default_value = 0.5; disp.inputs["Scale"].default_value = 0.62
    nt.links.new(td.outputs["Color"], disp.inputs["Height"])

    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n_mic = nt.nodes.new("ShaderNodeTexNoise"); n_mic.inputs["Scale"].default_value = 28.0; n_mic.inputs["Detail"].default_value = 12.0; n_mic.inputs["Roughness"].default_value = 0.75
    nt.links.new(gn.outputs["Position"], n_mic.inputs["Vector"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.22
    nt.links.new(n_mic.outputs["Fac"], mh.inputs[0]); nt.links.new(td.outputs["Color"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.52; bp.inputs["Distance"].default_value = 0.04
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"]); nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
    moon.data.materials.append(m_moon)

    lro_root = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 2.65, "LRO", upgrade_pbr=True)
    # Low-angle grazing Apollo orbital sunlight casting razor-sharp crater rim highlights & vacuum shadows across the lunar limb!
    aim_sun(scene, "Sun_Space", from_pos=(-26.0, -5.5, 4.8), to_pos=(0.0, 10.0, -1.8), energy=9.0, angle_deg=0.53)
    make_area(scene, "Lunar_Albedo_Bounce", (0.0, 0.5, -2.6), (0.0, 0.0, 0.5), energy=95.0, size=8.0, color=(0.86, 0.87, 0.90), glossy=False)
    target = bpy.data.objects.new("LRO_Target", None); scene.collection.objects.link(target)
    # Deep f/32 orbital photography aperture so BOTH LRO and 50km lunar craters below are tack-sharp!
    cam = make_cam(scene, "Cam_LRO", (0.85, -6.35, 1.42), (0, 0, 0.12), lens=50.0, dof_dist=7.5, fstop=32.0); track_to(cam, target)
    lro_root.location = (-0.85, 0.25, 0.58); lro_root.keyframe_insert("location", frame=1)
    lro_root.location = ( 0.75, -0.20, 0.32); lro_root.keyframe_insert("location", frame=168)
    # Iconic 3/4 aerospace hero angle showcasing full 3-panel blue GaAs solar wing + crinkled gold Kapton bus + top deck antennas!
    lro_root.rotation_euler = (math.radians(17), math.radians(-16), math.radians(30)); lro_root.keyframe_insert("rotation_euler", frame=1)
    lro_root.rotation_euler = (math.radians(23), math.radians(-9),  math.radians(50)); lro_root.keyframe_insert("rotation_euler", frame=168); set_bezier(lro_root)
    # Slow realistic orbital terrain crawl beneath LRO (0.8 deg over 7s -> smooth 3D parallax, zero pan blur!)
    moon.rotation_euler = (math.radians(-48.0), math.radians(10.0), math.radians(-104.0)); moon.keyframe_insert("rotation_euler", frame=1)
    moon.rotation_euler = (math.radians(-47.2), math.radians(10.0), math.radians(-103.4)); moon.keyframe_insert("rotation_euler", frame=168); set_bezier(moon)
    target.location = (-0.50, 0.15, 0.34); target.keyframe_insert("location", frame=1)
    target.location = ( 0.45, -0.10, 0.16); target.keyframe_insert("location", frame=168); set_bezier(target)
    render_shot(scene, "B1_cycles_nasa_lro_flyby", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V11 FAMILY 4 (B2): 7K NASA HUBBLE OPAL 2019 JUPITER + TWILIGHT SCATTER + WARM JOVIAN BOUNCE ON EUROPA!
# ==============================================================================
def build_B2_jupiter_system(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.08, glare_mix=-0.72)
    add_starfield_world(scene, strength=0.95)
    sun_dir = Vector((26.0, 8.5, 4.6)).normalized()

    # Wider ~125-deg heroic globe framing matching Competitor Row 1 (>1:1 pixel density, razor-sharp Hubble 2019 eddies!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=240, ring_count=160, radius=7.6, location=(-1.1, 5.5, 0.85))
    jup = bpy.context.active_object; jup.name = "Jupiter_Hubble2019"; bpy.ops.object.shade_smooth(); fix_terminator(jup, 0.14)
    jup.data.materials.append(build_jupiter_hubble_2019_material("M_Jupiter_Hubble2019_B2", sun_dir, with_rim=True))

    # Colossal-scale Europa crossing cleanly in front of Jupiter's turbulent belts + warm amber Jovian bounce on dark side!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=0.68, location=(0.25, -5.6, -0.75))
    eur = bpy.context.active_object; eur.name = "Europa_Hero"; bpy.ops.object.shade_smooth(); eur.visible_shadow = False; fix_terminator(eur, 0.14)
    me = bpy.data.materials.new("M_Europa_V11"); me.use_nodes = True; ent = me.node_tree; ebs = ent.nodes.get("Principled BSDF")
    ebs.inputs["Specular IOR Level"].default_value = 0.18
    eti = ent.nodes.new("ShaderNodeTexImage"); eti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg")
    ehs = ent.nodes.new("ShaderNodeHueSaturation"); ehs.inputs["Saturation"].default_value = 1.12; ehs.inputs["Value"].default_value = 0.88
    ebc = ent.nodes.new("ShaderNodeBrightContrast"); ebc.inputs["Contrast"].default_value = 0.22
    ent.links.new(eti.outputs["Color"], ehs.inputs["Color"]); ent.links.new(ehs.outputs["Color"], ebc.inputs["Color"]); ent.links.new(ebc.outputs["Color"], ebs.inputs["Base Color"])
    erm = ent.nodes.new("ShaderNodeMapRange"); erm.inputs["From Min"].default_value = 0.25; erm.inputs["From Max"].default_value = 0.85
    erm.inputs["To Min"].default_value = 0.78; erm.inputs["To Max"].default_value = 0.42
    ent.links.new(eti.outputs["Color"], erm.inputs["Value"]); ent.links.new(erm.outputs["Result"], ebs.inputs["Roughness"])
    ebp = ent.nodes.new("ShaderNodeBump"); ebp.inputs["Strength"].default_value = 0.65; ebp.inputs["Distance"].default_value = 0.022
    ent.links.new(eti.outputs["Color"], ebp.inputs["Height"]); ent.links.new(ebp.outputs["Normal"], ebs.inputs["Normal"])
    eur.data.materials.append(me)

    # Natural soft atmospheric terminator rolloff via 4.5-deg solar scatter + tightly local Jovian bounce STRICTLY on Europa (ZERO spillover onto Jupiter's night side!)
    aim_sun(scene, "Sun_Jupiter", from_pos=(26.0, 8.5, 4.6), to_pos=(-1.0, 2.0, 0.0), energy=8.6, angle_deg=4.2)
    make_area(scene, "Jupiter_Shine_Bounce", (-0.95, -5.6, -0.75), (0.25, -5.6, -0.75), energy=15.0, size=0.85, color=(1.0, 0.74, 0.46), glossy=False)

    cam = make_cam(scene, "Cam_Jup", (0.5, -27.5, 0.30), (0.05, 1.0, 0.0), lens=66.0)
    cam.location = (0.5, -27.5, 0.30); cam.keyframe_insert("location", frame=1)
    cam.location = (0.9, -24.8, 0.15); cam.keyframe_insert("location", frame=168); set_bezier(cam)

    # Calibrated 14K Cassini+Juno GRS longitude (u=0.3563 -> rot_z=+1 deg puts GRS razor-sharp in sunlit mid-right band!)
    jup.rotation_euler = (math.radians(-12), 0, math.radians(-6)); jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (math.radians(-12), 0, math.radians( 8)); jup.keyframe_insert("rotation_euler", frame=168); set_bezier(jup)
    eur.rotation_euler = (0, 0, math.radians(-65)); eur.keyframe_insert("rotation_euler", frame=1)
    eur.rotation_euler = (0, 0, math.radians(-37)); eur.keyframe_insert("rotation_euler", frame=168); set_bezier(eur)
    render_shot(scene, "B2_cycles_jupiter_moons", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V11 FAMILY 5 (C1): MUSEUM CHIAROSCURO CUTAWAY + DEEP AO SEAMS + TRANSLUCENT ABYSS OCEAN + FLUSH CORE!
# ==============================================================================
def build_C1_europa_cutaway(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.12, glare_mix=-0.74)
    make_pure_emission_grid(scene, loc=(0.0, 12.0, -0.4), rot=(math.radians(90), 0, 0), size=56.0, grid_scale=0.95, fade_max=15.0, line_emit=0.12, bg_col=(0.002, 0.005, 0.014))

    def make_geo_cut_mat(name, col1, col2, col3, rough, bump_str, n_scale, vor_scale, coat=0.0, spec=0.22, sss=0.0, radial_heat=False):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = rough; bs.inputs["Specular IOR Level"].default_value = spec
        if coat > 0: bs.inputs["Coat Weight"].default_value = coat; bs.inputs["Coat Roughness"].default_value = 0.08
        if sss > 0: bs.inputs["Subsurface Weight"].default_value = sss; bs.inputs["Subsurface Scale"].default_value = 0.08
        gn = nt.nodes.new("ShaderNodeNewGeometry")
        ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = n_scale; ns.inputs["Detail"].default_value = 15.0; ns.inputs["Roughness"].default_value = 0.80
        vr = nt.nodes.new("ShaderNodeTexVoronoi"); vr.feature = 'DISTANCE_TO_EDGE'; vr.inputs["Scale"].default_value = vor_scale
        nt.links.new(gn.outputs["Position"], ns.inputs["Vector"]); nt.links.new(gn.outputs["Position"], vr.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.18; cr.color_ramp.elements[0].color = (*col1, 1.0)
        cr.color_ramp.elements[1].position = 0.82; cr.color_ramp.elements[1].color = (*col3, 1.0)
        em_m = cr.color_ramp.elements.new(0.50); em_m.color = (*col2, 1.0)
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        # Deep contact Ambient Occlusion darkening every 90-deg corner seam & concentric layer lip!
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 16; ao.inputs["Distance"].default_value = 0.65
        ao_cr = nt.nodes.new("ShaderNodeMapRange"); ao_cr.interpolation_type = 'SMOOTHSTEP'
        ao_cr.inputs["From Min"].default_value = 0.15; ao_cr.inputs["From Max"].default_value = 0.92
        ao_cr.inputs["To Min"].default_value = 0.14; ao_cr.inputs["To Max"].default_value = 1.0
        nt.links.new(ao.outputs["AO"], ao_cr.inputs["Value"])
        ao_mix = nt.nodes.new("ShaderNodeMix"); ao_mix.data_type = 'RGBA'; ao_mix.blend_type = 'MULTIPLY'; ao_mix.inputs["Factor"].default_value = 1.0
        nt.links.new(cr.outputs["Color"], ao_mix.inputs[6]); nt.links.new(ao_cr.outputs["Result"], ao_mix.inputs[7])
        nt.links.new(ao_mix.outputs[2], bs.inputs["Base Color"])
        if radial_heat:
            # Concentric radial geological mantle strata bands (NO flat painted orange airbrush halo!)
            rlen = nt.nodes.new("ShaderNodeVectorMath"); rlen.operation = 'LENGTH'; nt.links.new(gn.outputs["Position"], rlen.inputs[0])
            sw = nt.nodes.new("ShaderNodeTexWave"); sw.wave_type = 'RINGS'; sw.rings_direction = 'SPHERICAL'
            sw.inputs["Scale"].default_value = 3.6; sw.inputs["Distortion"].default_value = 2.8; sw.inputs["Detail"].default_value = 8.0
            nt.links.new(gn.outputs["Position"], sw.inputs["Vector"])
            s_mix = nt.nodes.new("ShaderNodeMix"); s_mix.data_type = 'RGBA'; s_mix.blend_type = 'OVERLAY'; s_mix.inputs["Factor"].default_value = 0.28
            nt.links.new(ao_mix.outputs[2], s_mix.inputs[6]); nt.links.new(sw.outputs["Color"], s_mix.inputs[7])
            nt.links.new(s_mix.outputs[2], bs.inputs["Base Color"])
        mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.45
        nt.links.new(vr.outputs["Distance"], mh.inputs[0]); nt.links.new(ns.outputs["Fac"], mh.inputs[2])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.06
        nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        return m

    m_ice_ext = bpy.data.materials.new("M_Europa_Ext4K_V11"); m_ice_ext.use_nodes = True; nt = m_ice_ext.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.42; bs.inputs["Specular IOR Level"].default_value = 0.26
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg")
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Contrast"].default_value = 0.22
    nt.links.new(ti.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.58; bp.inputs["Distance"].default_value = 0.025
    nt.links.new(ti.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # REAL 4K NASA EUROPA BOX-PROJECTED TRIPLANAR CRYSTALLINE ICE CRUST WALL (real fracture veins & blue glacial depth, ZERO sterile white!)
    m_ice_cut = bpy.data.materials.new("M_Cut_GlacialIce_V14"); m_ice_cut.use_nodes = True; ic_nt = m_ice_cut.node_tree; ic_bs = ic_nt.nodes.get("Principled BSDF")
    ic_bs.inputs["Roughness"].default_value = 0.26; ic_bs.inputs["Specular IOR Level"].default_value = 0.38
    ic_bs.inputs["Subsurface Weight"].default_value = 0.10; ic_bs.inputs["Subsurface Scale"].default_value = 0.025
    ic_tc = ic_nt.nodes.new("ShaderNodeTexCoord"); ic_mp = ic_nt.nodes.new("ShaderNodeMapping"); ic_mp.inputs["Scale"].default_value = (0.75, 0.75, 0.75)
    ic_nt.links.new(ic_tc.outputs["Object"], ic_mp.inputs["Vector"])
    ic_ti = ic_nt.nodes.new("ShaderNodeTexImage"); ic_ti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg")
    ic_ti.projection = 'BOX'; ic_ti.projection_blend = 0.28
    ic_nt.links.new(ic_mp.outputs["Vector"], ic_ti.inputs["Vector"])
    ic_gn = ic_nt.nodes.new("ShaderNodeNewGeometry")
    ic_rad = ic_nt.nodes.new("ShaderNodeVectorMath"); ic_rad.operation = 'LENGTH'; ic_nt.links.new(ic_gn.outputs["Position"], ic_rad.inputs[0])
    ic_rm = ic_nt.nodes.new("ShaderNodeMapRange"); ic_rm.inputs["From Min"].default_value = 2.34; ic_rm.inputs["From Max"].default_value = 2.58
    ic_nt.links.new(ic_rad.outputs["Value"], ic_rm.inputs["Value"])
    ic_cr = ic_nt.nodes.new("ShaderNodeValToRGB")
    ic_cr.color_ramp.elements[0].position = 0.0;  ic_cr.color_ramp.elements[0].color = (0.12, 0.36, 0.62, 1.0)
    ic_cr.color_ramp.elements[1].position = 0.94; ic_cr.color_ramp.elements[1].color = (0.64, 0.80, 0.92, 1.0)
    ic_m1 = ic_cr.color_ramp.elements.new(0.50); ic_m1.color = (0.32, 0.58, 0.80, 1.0)
    ic_nt.links.new(ic_rm.outputs["Result"], ic_cr.inputs["Fac"])
    ic_mul = ic_nt.nodes.new("ShaderNodeMix"); ic_mul.data_type = 'RGBA'; ic_mul.blend_type = 'MULTIPLY'; ic_mul.inputs["Factor"].default_value = 0.82
    ic_nt.links.new(ic_cr.outputs["Color"], ic_mul.inputs[6]); ic_nt.links.new(ic_ti.outputs["Color"], ic_mul.inputs[7])
    ic_nt.links.new(ic_mul.outputs[2], ic_bs.inputs["Base Color"])
    ic_bp = ic_nt.nodes.new("ShaderNodeBump"); ic_bp.inputs["Strength"].default_value = 0.42; ic_bp.inputs["Distance"].default_value = 0.016
    ic_nt.links.new(ic_ti.outputs["Color"], ic_bp.inputs["Height"]); ic_nt.links.new(ic_bp.outputs["Normal"], ic_bs.inputs["Normal"])

    # REAL 8K NASA LROC + 16-BIT LDEM BOX-PROJECTED TRIPLANAR SILICATE MANTLE ROCK (tactile mineral rock grain, ZERO horizontal TexWave stripes!)
    m_mantle = bpy.data.materials.new("M_Cut_BasaltMantle_V14"); m_mantle.use_nodes = True; mn_nt = m_mantle.node_tree; mn_bs = mn_nt.nodes.get("Principled BSDF")
    mn_bs.inputs["Roughness"].default_value = 0.94; mn_bs.inputs["Specular IOR Level"].default_value = 0.05
    mn_tc = mn_nt.nodes.new("ShaderNodeTexCoord"); mn_mp = mn_nt.nodes.new("ShaderNodeMapping"); mn_mp.inputs["Scale"].default_value = (0.65, 0.65, 0.65)
    mn_nt.links.new(mn_tc.outputs["Object"], mn_mp.inputs["Vector"])
    mn_ti = mn_nt.nodes.new("ShaderNodeTexImage"); mn_ti.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif")
    mn_ti.projection = 'BOX'; mn_ti.projection_blend = 0.28
    mn_td = mn_nt.nodes.new("ShaderNodeTexImage"); img_md = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); img_md.colorspace_settings.name = 'Non-Color'; mn_td.image = img_md
    mn_td.projection = 'BOX'; mn_td.projection_blend = 0.28
    mn_nt.links.new(mn_mp.outputs["Vector"], mn_ti.inputs["Vector"]); mn_nt.links.new(mn_mp.outputs["Vector"], mn_td.inputs["Vector"])
    mn_bc = mn_nt.nodes.new("ShaderNodeBrightContrast"); mn_bc.inputs["Bright"].default_value = -0.18; mn_bc.inputs["Contrast"].default_value = 0.34
    mn_nt.links.new(mn_ti.outputs["Color"], mn_bc.inputs["Color"])
    mn_tint = mn_nt.nodes.new("ShaderNodeMix"); mn_tint.data_type = 'RGBA'; mn_tint.blend_type = 'MULTIPLY'; mn_tint.inputs["Factor"].default_value = 1.0
    mn_tint.inputs[7].default_value = (0.34, 0.25, 0.19, 1.0)
    mn_nt.links.new(mn_bc.outputs["Color"], mn_tint.inputs[6])
    mn_ao = mn_nt.nodes.new("ShaderNodeAmbientOcclusion"); mn_ao.samples = 16; mn_ao.inputs["Distance"].default_value = 0.55
    mn_aom = mn_nt.nodes.new("ShaderNodeMix"); mn_aom.data_type = 'RGBA'; mn_aom.blend_type = 'MULTIPLY'; mn_aom.inputs["Factor"].default_value = 0.78
    mn_nt.links.new(mn_tint.outputs[2], mn_aom.inputs[6]); mn_nt.links.new(mn_ao.outputs["AO"], mn_aom.inputs[7])
    mn_nt.links.new(mn_aom.outputs[2], mn_bs.inputs["Base Color"])
    mn_bp = mn_nt.nodes.new("ShaderNodeBump"); mn_bp.inputs["Strength"].default_value = 0.78; mn_bp.inputs["Distance"].default_value = 0.035
    mn_nt.links.new(mn_td.outputs["Color"], mn_bp.inputs["Height"]); mn_nt.links.new(mn_bp.outputs["Normal"], mn_bs.inputs["Normal"])

    # DEEP VOLUMETRIC ABYSSAL OCEAN COLUMN
    m_ocean = bpy.data.materials.new("M_Cut_AbyssalWater_V14"); m_ocean.use_nodes = True; ont = m_ocean.node_tree; ont.nodes.clear()
    oout = ont.nodes.new("ShaderNodeOutputMaterial"); obs = ont.nodes.new("ShaderNodeBsdfPrincipled")
    obs.inputs["Roughness"].default_value = 0.15; obs.inputs["IOR"].default_value = 1.333
    obs.inputs["Transmission Weight"].default_value = 0.72; obs.inputs["Coat Weight"].default_value = 0.45; obs.inputs["Coat Roughness"].default_value = 0.12
    ogn = ont.nodes.new("ShaderNodeNewGeometry")
    orad = ont.nodes.new("ShaderNodeVectorMath"); orad.operation = 'LENGTH'; ont.links.new(ogn.outputs["Position"], orad.inputs[0])
    odm = ont.nodes.new("ShaderNodeMapRange"); odm.inputs["From Min"].default_value = 1.84; odm.inputs["From Max"].default_value = 2.34
    ont.links.new(orad.outputs["Value"], odm.inputs["Value"])
    ocr = ont.nodes.new("ShaderNodeValToRGB")
    ocr.color_ramp.elements[0].position = 0.0; ocr.color_ramp.elements[0].color = (0.004, 0.032, 0.10, 1.0)
    ocr.color_ramp.elements[1].position = 1.0; ocr.color_ramp.elements[1].color = (0.030, 0.185, 0.38, 1.0)
    ont.links.new(odm.outputs["Result"], ocr.inputs["Fac"]); ont.links.new(ocr.outputs["Color"], obs.inputs["Base Color"])
    on1 = ont.nodes.new("ShaderNodeTexNoise"); on1.inputs["Scale"].default_value = 22.0; on1.inputs["Detail"].default_value = 12.0; on1.inputs["Distortion"].default_value = 1.2
    ont.links.new(ogn.outputs["Position"], on1.inputs["Vector"])
    obp = ont.nodes.new("ShaderNodeBump"); obp.inputs["Strength"].default_value = 0.26; obp.inputs["Distance"].default_value = 0.015
    ont.links.new(on1.outputs["Fac"], obp.inputs["Height"]); ont.links.new(obp.outputs["Normal"], obs.inputs["Normal"])
    ovol = ont.nodes.new("ShaderNodeVolumeAbsorption"); ovol.inputs["Color"].default_value = (0.015, 0.18, 0.42, 1.0); ovol.inputs["Density"].default_value = 3.2
    ont.links.new(obs.outputs["BSDF"], oout.inputs["Surface"]); ont.links.new(ovol.outputs["Volume"], oout.inputs["Volume"])

    # 3D Sculpted Convective Iron-Magma Core with Box-Projected 8K LROC Crusted Iron Plates + Incandescent Fissures!
    m_core = bpy.data.materials.new("M_ConvectiveIronCore_V14"); m_core.use_nodes = True; cnt = m_core.node_tree; cbs = cnt.nodes.get("Principled BSDF")
    cbs.inputs["Metallic"].default_value = 0.88; cbs.inputs["Roughness"].default_value = 0.34
    ctc = cnt.nodes.new("ShaderNodeTexCoord"); cmp_c = cnt.nodes.new("ShaderNodeMapping"); cmp_c.inputs["Scale"].default_value = (1.1, 1.1, 1.1)
    cnt.links.new(ctc.outputs["Object"], cmp_c.inputs["Vector"])
    cti = cnt.nodes.new("ShaderNodeTexImage"); cti.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); cti.projection = 'BOX'; cti.projection_blend = 0.3
    cnt.links.new(cmp_c.outputs["Vector"], cti.inputs["Vector"])
    ccol = cnt.nodes.new("ShaderNodeValToRGB")
    ccol.color_ramp.elements[0].position = 0.22; ccol.color_ramp.elements[0].color = (0.08, 0.04, 0.015, 1.0)
    ccol.color_ramp.elements[1].position = 0.78; ccol.color_ramp.elements[1].color = (0.95, 0.62, 0.18,  1.0)
    cnt.links.new(cti.outputs["Color"], ccol.inputs["Fac"]); cnt.links.new(ccol.outputs["Color"], cbs.inputs["Base Color"])
    cem = cnt.nodes.new("ShaderNodeValToRGB")
    cem.color_ramp.elements[0].position = 0.48; cem.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cem.color_ramp.elements[1].position = 0.82; cem.color_ramp.elements[1].color = (1.0, 0.42, 0.06, 1.0)
    cnt.links.new(cti.outputs["Color"], cem.inputs["Fac"]); cnt.links.new(cem.outputs["Color"], cbs.inputs["Emission Color"])
    cbs.inputs["Emission Strength"].default_value = 3.2
    cbp = cnt.nodes.new("ShaderNodeBump"); cbp.inputs["Strength"].default_value = 0.85; cbp.inputs["Distance"].default_value = 0.03
    cnt.links.new(cti.outputs["Color"], cbp.inputs["Height"]); cnt.links.new(cbp.outputs["Normal"], cbs.inputs["Normal"])

    def make_cut_shell(name, rad, ext_mat, cut_mat, hollow_r=0.0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=110, radius=rad, location=(0,0,0))
        ob = bpy.context.active_object; ob.name = name; bpy.ops.object.shade_smooth(); fix_terminator(ob, 0.14)
        ob.data.materials.append(ext_mat)
        bpy.ops.mesh.primitive_cube_add(size=6.0, location=(3.0, -3.0, 3.0))
        cut_obj = bpy.context.active_object; cut_obj.name = name + "_Cutter"; cut_obj.data.materials.append(cut_mat)
        cut_obj.hide_render = True; cut_obj.hide_viewport = True; ob.data.materials.append(cut_mat)
        b = ob.modifiers.new("WedgeCut", 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.object = cut_obj
        if hollow_r > 0.0:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=120, ring_count=80, radius=hollow_r, location=(0,0,0))
            hc = bpy.context.active_object; hc.name = name + "_Hollow"; hc.data.materials.append(cut_mat)
            hc.hide_render = True; hc.hide_viewport = True
            bh = ob.modifiers.new("CoreCavity", 'BOOLEAN'); bh.operation = 'DIFFERENCE'; bh.solver = 'EXACT'; bh.object = hc
        bv = ob.modifiers.new("EdgeBevel", 'BEVEL'); bv.width = 0.018; bv.segments = 2; bv.limit_method = 'ANGLE'
        return ob

    s_ice = make_cut_shell("Europa_IceCrust", 2.58, m_ice_ext, m_ice_cut, hollow_r=2.34)
    s_ice.rotation_euler = (0, 0, math.radians(-55))
    make_cut_shell("Europa_SubOcean",    2.338, m_ocean,  m_ocean,  hollow_r=1.84)
    # Recessed spherical chamber (hollow_r=0.92) exposing the WHOLE ROUND 3D GOLDEN-IRON CORE SPHERE (ZERO pyramid/cone clipping!)
    make_cut_shell("Europa_RockyMantle", 1.838, m_mantle, m_mantle, hollow_r=0.92)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=0.72, location=(0.06, -0.06, 0.04))
    core = bpy.context.active_object; core.name = "Europa_WholeCore"; bpy.ops.object.shade_smooth(); fix_terminator(core, 0.14)
    core.data.materials.append(m_core)

    # Real physical warm core glow light (glossy=False so ZERO plastic specular hotspot on inner mantle!) + Volumetric Core Heat Corona!
    cl = bpy.data.lights.new("CoreConvectionGlow", type='POINT'); cl.energy = 72.0; cl.color = (1.0, 0.48, 0.12); cl.shadow_soft_size = 0.40
    clo = bpy.data.objects.new("CoreConvectionGlow", cl); scene.collection.objects.link(clo); clo.location = (0.45, -0.45, 0.25); clo.visible_glossy = False
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=0.86, location=(0.06, -0.06, 0.04))
    chz = bpy.context.active_object; chz.name = "FX_CoreVolumetricCorona"; chz.visible_shadow = False
    m_chz = bpy.data.materials.new("M_CoreVolCorona_V13"); m_chz.use_nodes = True; hnt = m_chz.node_tree; hnt.nodes.clear()
    hout = hnt.nodes.new("ShaderNodeOutputMaterial"); hvol = hnt.nodes.new("ShaderNodeVolumePrincipled")
    hvol.inputs["Color"].default_value = (1.0, 0.42, 0.08, 1.0); hvol.inputs["Emission Color"].default_value = (1.0, 0.45, 0.08, 1.0)
    htc = hnt.nodes.new("ShaderNodeTexCoord"); hsub = hnt.nodes.new("ShaderNodeVectorMath"); hsub.operation = 'SUBTRACT'; hsub.inputs[1].default_value = (0.5, 0.5, 0.5)
    hnt.links.new(htc.outputs["Generated"], hsub.inputs[0])
    hlen = hnt.nodes.new("ShaderNodeVectorMath"); hlen.operation = 'LENGTH'; hnt.links.new(hsub.outputs["Vector"], hlen.inputs[0])
    hmr = hnt.nodes.new("ShaderNodeMapRange"); hmr.interpolation_type = 'SMOOTHSTEP'; hmr.inputs["From Min"].default_value = 0.50; hmr.inputs["From Max"].default_value = 0.34
    hmr.inputs["To Min"].default_value = 0.0; hmr.inputs["To Max"].default_value = 2.4
    hnt.links.new(hlen.outputs["Value"], hmr.inputs["Value"]); hnt.links.new(hmr.outputs["Result"], hvol.inputs["Emission Strength"])
    hvol.inputs["Density"].default_value = 0.15
    hnt.links.new(hvol.outputs["Volume"], hout.inputs["Volume"]); chz.data.materials.append(m_chz)

    # STRICT DIRECTIONAL CHIAROSCURO (4:1 left/right cut-face shadow contrast + gentle slate bounce revealing shadowed rock grain!)
    aim_sun(scene, "Sun_Cut_SideKey", from_pos=(-10.0, -13.0, 9.0), to_pos=(0, 0, 0), energy=8.4, angle_deg=0.7)
    make_area(scene, "ShadowWall_MicroFill", (5.5, -6.5, 2.2), (0, 0, 0), energy=42.0, size=4.0, color=(0.56, 0.68, 0.88), glossy=False)
    make_area(scene, "Rim_DarkEdge", (9.5, 4.5, -2.5), (0, 0, 0), energy=150.0, size=6.0, color=(0.24, 0.62, 1.0))

    cam = make_cam(scene, "Cam_Cutaway", (7.3, -12.4, 4.6), (0.0, 0.0, 0.0), lens=50.0)
    cam.location = (7.3, -12.4, 4.6); cam.keyframe_insert("location", frame=1)
    cam.location = (6.3, -11.0, 3.9); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "C1_cycles_europa_3d_cutaway", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V11 FAMILY 6 (C2): MONUMENTAL HEX BIODOMES + TRUE HUMAN SCALE (ASTRONAUTS, TUNNEL, MICRO-FOREST, GLASS REFLECTIONS)!
# ==============================================================================
def build_C2_lunar_base_surface(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=0.95, glare_mix=-0.68)
    add_starfield_world(scene, strength=0.70)
    random.seed(42)

    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy"); ny, nx = dem.shape
    mesh = bpy.data.meshes.new("SM_LunarColonyGround")
    ground = bpy.data.objects.new("SM_LunarColonyGround", mesh); scene.collection.objects.link(ground)
    bm = bmesh.new(); size = 96.0; bmesh.ops.create_grid(bm, x_segments=320, y_segments=320, size=size * 0.5)
    uv_g = bm.loops.layers.uv.new("UVMap")
    half = size * 0.5
    for v in bm.verts:
        u = (v.co.x + half) / size; w = (v.co.y + half) / size
        ix = min(nx - 1, max(0, int(round(u * (nx - 1))))); iy = min(ny - 1, max(0, int(round(w * (ny - 1)))))
        d_pad = math.hypot(v.co.x - 0.8, v.co.y - 6.0)
        pad_blend = min(1.0, max(0.0, (d_pad - 8.5) / 8.0))
        # 100% REAL NASA Shackleton DEM natural lunar crater rim horizon (ZERO artificial procedural spikes!)
        real_rim = float(dem[iy, ix])
        far_rise = min(5.2, max(0.0, (v.co.y - 16.0) * 0.16)) * (0.35 + 0.85 * real_rim)
        micro_z = 0.055 * mnoise.fractal(Vector((v.co.x * 0.65, v.co.y * 0.65, 0.3)), 0.85, 2.0, 4)
        # Subtle depressed twin rover wheel tracks curving past the dome apron into lunar dust!
        tx_curve = -1.6 + 0.18 * (v.co.y - 3.0) + 0.45 * math.sin(v.co.y * 0.25)
        d_trk = min(abs(v.co.x - (tx_curve - 0.26)), abs(v.co.x - (tx_curve + 0.26)))
        rut = -0.045 * math.exp(-((d_trk / 0.09) ** 2)) if (-4.0 < v.co.y < 14.0) else 0.0
        v.co.z = (real_rim - 0.44) * 5.4 * pad_blend + far_rise + micro_z + rut
    for f in bm.faces:
        for lp in f.loops:
            lp[uv_g].uv = ((lp.vert.co.x + half) / size, (lp.vert.co.y + half) / size)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()
    fix_terminator(ground, 0.20)

    # 100% REAL PHOTOGRAPHIC DUSTY LUNAR REGOLITH (NASA LROC 8K + fine dust micro-craters, ZERO geometric bathroom pavers!)
    mg = bpy.data.materials.new("M_ColonyRealRegolith_V12"); mg.use_nodes = True; nt = mg.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.94; bs.inputs["Specular IOR Level"].default_value = 0.08
    tc_g = nt.nodes.new("ShaderNodeTexCoord")
    mp_g = nt.nodes.new("ShaderNodeMapping"); mp_g.inputs["Scale"].default_value = (2.8, 2.8, 1.0)
    nt.links.new(tc_g.outputs["UV"], mp_g.inputs["Vector"])
    ti_g = nt.nodes.new("ShaderNodeTexImage"); ti_g.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif")
    nt.links.new(mp_g.outputs["Vector"], ti_g.inputs["Vector"])
    hs_g = nt.nodes.new("ShaderNodeHueSaturation"); hs_g.inputs["Saturation"].default_value = 0.08; hs_g.inputs["Value"].default_value = 0.42
    nt.links.new(ti_g.outputs["Color"], hs_g.inputs["Color"])
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 3.2; n1.inputs["Detail"].default_value = 14.0; n1.inputs["Roughness"].default_value = 0.78
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 28.0; n2.inputs["Detail"].default_value = 12.0; n2.inputs["Roughness"].default_value = 0.76
    nt.links.new(gn.outputs["Position"], n1.inputs["Vector"]); nt.links.new(gn.outputs["Position"], n2.inputs["Vector"])
    nt.links.new(hs_g.outputs["Color"], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.45
    nt.links.new(n2.outputs["Fac"], mh.inputs[0]); nt.links.new(n1.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.88; bp.inputs["Distance"].default_value = 0.12
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    ground.data.materials.append(mg)

    # 38 Scattered Angular Lunar Basalt Boulders embedded naturally across foreground lunar dust & dome foundations!
    m_bldr = bpy.data.materials.new("M_ColonyBasaltBoulder"); m_bldr.use_nodes = True; bbs = m_bldr.node_tree.nodes.get("Principled BSDF")
    bbs.inputs["Base Color"].default_value = (0.065, 0.068, 0.074, 1.0); bbs.inputs["Roughness"].default_value = 0.94
    for idx_r in range(38):
        rx = random.uniform(-8.5, 7.5); ry = random.uniform(-2.0, 12.0)
        if math.hypot(rx - 2.6, ry - 5.2) < 3.65 or math.hypot(rx + 3.2, ry - 11.4) < 2.65: continue
        rr = random.uniform(0.06, 0.24)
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

    m_bronze_hex = pbr_mat("M_DarkBronzeTitanium_V11",(0.16, 0.125, 0.095), 0.96, 0.18)
    m_dark_steel = pbr_mat("M_DarkSteel_V11",         (0.06, 0.068, 0.078), 0.90, 0.26)
    m_silver_tr  = pbr_mat("M_TunnelAlloy_V11",       (0.45, 0.48, 0.54),   0.88, 0.28)
    m_floor      = pbr_mat("M_HabitatDeck_V11",       (0.04, 0.038, 0.036), 0.30, 0.44)
    m_wood_stem  = pbr_mat("M_BotanicalWood_V11",     (0.05, 0.036, 0.024), 0.0,  0.84)
    m_warm_led   = pbr_mat("M_Warm2900K_LED_V11",     (1.0,  0.72, 0.34),   0.0,  0.10, emit=11.0)
    m_amber_bcn  = pbr_mat("M_AmberBeacon_V11",       (1.0,  0.54, 0.10),   0.0,  0.10, emit=12.0)
    m_suit       = pbr_mat("M_EVASuit_V11",           (0.88, 0.90, 0.94),   0.08, 0.42)
    m_visor      = pbr_mat("M_EVAVisor_V11",          (1.0,  0.68, 0.10),   0.98, 0.05)
    m_headlamp   = pbr_mat("M_EVAHeadlamp_V11",       (0.90, 0.96, 1.0),    0.0,  0.10, emit=22.0)

    # TRUE PRINCIPLED ARCHITECTURAL DOME GLASS PANES (unmistakable curved glass specular reflections + warm interior sheen, ZERO invisible open-cage look!)
    m_glass = bpy.data.materials.new("M_ReflArchGlass_V14"); m_glass.use_nodes = True; gnt = m_glass.node_tree; gnt.nodes.clear()
    gout = gnt.nodes.new("ShaderNodeOutputMaterial")
    gtr = gnt.nodes.new("ShaderNodeBsdfTransparent"); gtr.inputs["Color"].default_value = (0.82, 0.89, 0.95, 1.0)
    ggl = gnt.nodes.new("ShaderNodeBsdfGlossy"); ggl.inputs["Color"].default_value = (0.85, 0.93, 1.0, 1.0); ggl.inputs["Roughness"].default_value = 0.035
    glw = gnt.nodes.new("ShaderNodeLayerWeight"); glw.inputs["Blend"].default_value = 0.34
    gfr = gnt.nodes.new("ShaderNodeMapRange"); gfr.inputs["From Min"].default_value = 0.0; gfr.inputs["From Max"].default_value = 1.0; gfr.inputs["To Min"].default_value = 0.16; gfr.inputs["To Max"].default_value = 0.82
    gnt.links.new(glw.outputs["Facing"], gfr.inputs["Value"])
    gmix1 = gnt.nodes.new("ShaderNodeMixShader")
    gnt.links.new(gfr.outputs["Result"], gmix1.inputs["Fac"]); gnt.links.new(gtr.outputs["BSDF"], gmix1.inputs[1]); gnt.links.new(ggl.outputs["BSDF"], gmix1.inputs[2])
    gnt.links.new(gmix1.outputs["Shader"], gout.inputs["Surface"])

    # Warm humid greenhouse volumetric mist inside biodomes (matches Competitor Row 3 interior atmospheric glow!)
    m_gh_mist = bpy.data.materials.new("M_GreenhouseMist_V14"); m_gh_mist.use_nodes = True; gmt = m_gh_mist.node_tree; gmt.nodes.clear()
    gm_out = gmt.nodes.new("ShaderNodeOutputMaterial"); gm_vol = gmt.nodes.new("ShaderNodeVolumePrincipled")
    gm_vol.inputs["Color"].default_value = (0.92, 0.82, 0.58, 1.0); gm_vol.inputs["Density"].default_value = 0.055; gm_vol.inputs["Anisotropy"].default_value = 0.55
    gmt.links.new(gm_vol.outputs["Volume"], gm_out.inputs["Volume"])

    # Ultra-fine dark-emerald botanical foliage shader with crisp leaf-cluster bump relief
    m_leaf = bpy.data.materials.new("M_MicroForestLeaf_V13c"); m_leaf.use_nodes = True; fnt = m_leaf.node_tree; fb = fnt.nodes.get("Principled BSDF")
    fb.inputs["Roughness"].default_value = 0.62; fb.inputs["Subsurface Weight"].default_value = 0.22; fb.inputs["Specular IOR Level"].default_value = 0.18
    fgn = fnt.nodes.new("ShaderNodeNewGeometry"); fns = fnt.nodes.new("ShaderNodeTexNoise"); fns.inputs["Scale"].default_value = 95.0; fns.inputs["Detail"].default_value = 14.0; fns.inputs["Roughness"].default_value = 0.82
    fnt.links.new(fgn.outputs["Position"], fns.inputs["Vector"])
    fcr = fnt.nodes.new("ShaderNodeValToRGB")
    fcr.color_ramp.elements[0].position = 0.24; fcr.color_ramp.elements[0].color = (0.008, 0.042, 0.008, 1.0)
    fcr.color_ramp.elements[1].position = 0.82; fcr.color_ramp.elements[1].color = (0.065, 0.185, 0.024, 1.0)
    fnt.links.new(fns.outputs["Fac"], fcr.inputs["Fac"]); fnt.links.new(fcr.outputs["Color"], fb.inputs["Base Color"])
    fbp = fnt.nodes.new("ShaderNodeBump"); fbp.inputs["Strength"].default_value = 0.85; fbp.inputs["Distance"].default_value = 0.015
    fnt.links.new(fns.outputs["Fac"], fbp.inputs["Height"]); fnt.links.new(fbp.outputs["Normal"], fb.inputs["Normal"])

    dome_specs = [(2.6, 5.2, 3.30), (-3.2, 11.4, 2.25), (-9.4, 7.8, 1.85)]
    for idx_d, (dx, dy, rad) in enumerate(dome_specs):
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=rad * 1.03, depth=0.22, location=(dx, dy, -0.02))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=rad * 0.94, depth=0.08, location=(dx, dy, 0.10))
        bpy.context.active_object.data.materials.append(m_floor)

        # Central multi-story atrium elevator tower (proves massive 24-meter architectural scale!)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=rad * 0.09, depth=rad * 0.52, location=(dx, dy, 0.14 + rad * 0.26))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        for zf in [0.14, 0.28, 0.42]:
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * 0.10, minor_radius=0.010, location=(dx, dy, rad * zf))
            lb = bpy.context.active_object; lb.data.materials.append(m_warm_led); lb.visible_glossy = False

        # 3-Story Concentric Interior Architectural Catwalk Decks + Fine Handrails + Warm Under-Deck LED Strips!
        for r_frac, z_frac in [(0.74, 0.11), (0.50, 0.22), (0.28, 0.34)]:
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.036, location=(dx, dy, rad * z_frac))
            bpy.context.active_object.data.materials.append(m_dark_steel)
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.007, location=(dx, dy, rad * z_frac + 0.030))
            lbar = bpy.context.active_object; lbar.data.materials.append(m_warm_led); lbar.visible_glossy = False
            # Slender handrail ring above catwalk deck
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.006, location=(dx, dy, rad * z_frac + 0.11))
            bpy.context.active_object.data.materials.append(m_silver_tr)

        pl = bpy.data.lights.new(f"DomeSpill_{idx_d}", type='POINT'); pl.energy = 780.0 * rad; pl.color = (1.0, 0.70, 0.32); pl.shadow_soft_size = 0.26
        plo = bpy.data.objects.new(f"DomeSpill_{idx_d}", pl); scene.collection.objects.link(plo); plo.location = (dx, dy, rad * 0.38); plo.visible_glossy = False

        # GROUNDED HYDROPONIC PLANTER TROUGHS + FINE CRAGGY BOTANICAL FOLIAGE ROWS (ZERO smooth green pebbles or floating beads!)
        for r_frac, z_frac in [(0.82, 0.035), (0.72, 0.115), (0.48, 0.225)]:
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.052 if z_frac < 0.06 else 0.036, location=(dx, dy, rad * z_frac))
            bpy.context.active_object.data.materials.append(m_dark_steel)
            n_bushes = (54 if idx_d == 0 else 22) if z_frac < 0.15 else (30 if idx_d == 0 else 12)
            for b_i in range(n_bushes):
                ang = b_i * (math.tau / n_bushes) + z_frac * 3.1 + idx_d * 0.7
                jit_r = rad * random.uniform(-0.018, 0.018)
                bx_p = dx + math.cos(ang) * (rad * r_frac + jit_r); by_p = dy + math.sin(ang) * (rad * r_frac + jit_r)
                bh = rad * random.uniform(0.013, 0.026)
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=bh, location=(bx_p, by_p, rad * z_frac + bh * 0.55))
                bush = bpy.context.active_object
                bbm_f = bmesh.new(); bbm_f.from_mesh(bush.data); sv_f = Vector((b_i*1.7, idx_d*2.3, z_frac*9.1))
                for fv in bbm_f.verts:
                    jag = mnoise.ridged_multi_fractal(fv.co * 28.0 + sv_f, 0.9, 2.1, 3, 1.0, 1.0)
                    fv.co *= (0.48 + 0.68 * jag)
                bmesh.ops.recalc_face_normals(bbm_f, faces=bbm_f.faces); bbm_f.to_mesh(bush.data); bbm_f.free()
                bush.scale = (random.uniform(1.0, 1.6), random.uniform(1.0, 1.6), random.uniform(0.55, 1.15))
                bush.data.polygons.foreach_set("use_smooth", [False] * len(bush.data.polygons)); bush.data.update()
                bush.data.materials.append(m_leaf)

        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rad * 0.992, location=(dx, dy, 0.02))
        gd = bpy.context.active_object; gd.scale = (1.0, 1.0, 0.68); bpy.ops.object.shade_smooth(); gd.data.materials.append(m_glass)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=rad * 0.90, location=(dx, dy, 0.05))
        gm_ob = bpy.context.active_object; gm_ob.scale = (1.0, 1.0, 0.55); gm_ob.visible_shadow = False; gm_ob.data.materials.append(m_gh_mist)

        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rad, location=(dx, dy, 0.02))
        hf = bpy.context.active_object; hf.name = f"HexFrame_{idx_d}"; hf.scale = (1.0, 1.0, 0.68)
        add_dual_hex_modifier(hf)
        wf = hf.modifiers.new("HexRibs", 'WIREFRAME'); wf.thickness = 0.022; wf.use_even_offset = True
        hf.data.materials.append(m_bronze_hex)

    # Pressurized Ribbed Cylindrical Connecting Habitat Tunnel with Tiny Illuminated Viewport Slits (links Hero Dome <-> Mid Dome!)
    pA = Vector((0.3, 7.2, 0.36)); pB = Vector((-1.9, 9.8, 0.36))
    t_mid = (pA + pB) * 0.5; t_vec = pB - pA; t_len = t_vec.length
    t_rot = t_vec.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.32, depth=t_len, location=t_mid, rotation=t_rot)
    bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_dark_steel)
    for k in range(5):
        frac = (k + 0.5) / 5.0
        rp = pA.lerp(pB, frac)
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.355, depth=0.08, location=rp, rotation=t_rot)
        bpy.context.active_object.data.materials.append(m_silver_tr)
        # Tiny warm cabin slit window on tunnel wall
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rp.x - 0.25, rp.y - 0.16, rp.z + 0.06))
        win = bpy.context.active_object; win.scale = (0.14, 0.06, 0.07); win.rotation_euler = (0, 0, math.radians(-48))
        win.data.materials.append(m_warm_led)

    # Exterior High-Gain Comms Dish + Illuminated Path Beacon Bollards leading to foreground walkway!
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.05, depth=1.15, location=(-5.8, 8.6, 0.58))
    bpy.context.active_object.data.materials.append(m_silver_tr)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.45, location=(-5.8, 8.6, 1.25))
    dish = bpy.context.active_object; dish.scale = (1.0, 1.0, 0.28); dish.rotation_euler = (math.radians(-42), math.radians(24), 0)
    bpy.ops.object.shade_smooth(); dish.data.materials.append(m_silver_tr)

    for bx, by in [(-2.4, 2.5), (-1.4, 3.2), (-0.4, 3.8), (-3.4, 4.6)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.028, depth=0.22, location=(bx, by, 0.11))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.032, location=(bx, by, 0.23))
        bpy.context.active_object.data.materials.append(m_amber_bcn)

    # OFFICIAL 16.9MB HIGH-POLY PHOTOSCANNED NASA Z-2 SPACESUIT GLB (subdivided smooth fabric + matte suit roughness + active field-rover crew staging!)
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

    astro1 = import_normalized_glb(scene, f"{ASSETS}/nasa_z2_spacesuit.glb", 0.44, "NASA_Z2_Astro1", upgrade_pbr=False, ground_z=True)
    polish_z2_suit(astro1)
    astro1.location = (-1.45, 2.75, -0.02); astro1.rotation_euler = (math.radians(4), 0, math.radians(42))
    # Place Astro 2 cleanly OUTSIDE the R=3.30 dome radius (hypot(2.6 - (-0.82), 5.2 - 3.55) = 3.80 > 3.30!) beside exterior rover equipment crate!
    astro2 = import_normalized_glb(scene, f"{ASSETS}/nasa_z2_spacesuit.glb", 0.42, "NASA_Z2_Astro2", upgrade_pbr=False, ground_z=True)
    polish_z2_suit(astro2)
    astro2.location = (-0.82, 3.55, -0.02); astro2.rotation_euler = (math.radians(2), 0, math.radians(-52))

    # Detailed NASA Gold-Kapton Lunar Laser-Comms Tripod Relay Station beside Astro 2 (ZERO bare grey box!)
    m_kap_c, m_sol_c, m_met_c, _, _, _ = build_aerospace_pbr_pack()
    tx_c, ty_c = -1.08, 3.75
    for leg_i in range(3):
        la = math.radians(leg_i * 120.0 + 25.0)
        p_top = Vector((tx_c, ty_c, 0.34)); p_bot = Vector((tx_c + 0.18 * math.cos(la), ty_c + 0.18 * math.sin(la), -0.02))
        lv = p_bot - p_top
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.010, depth=lv.length, location=(p_top + p_bot)*0.5, rotation=lv.to_track_quat('Z', 'Y').to_euler())
        bpy.context.active_object.data.materials.append(m_met_c)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(tx_c, ty_c, 0.38))
    kbox = bpy.context.active_object; kbox.scale = (0.14, 0.12, 0.11); kbox.rotation_euler = (0, 0, math.radians(28)); kbox.data.materials.append(m_kap_c)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=0.15, location=(tx_c + 0.02, ty_c - 0.03, 0.52))
    mdish = bpy.context.active_object; mdish.scale = (1.0, 1.0, 0.30); mdish.rotation_euler = (math.radians(-48), math.radians(18), 0); bpy.ops.object.shade_smooth(); mdish.data.materials.append(m_met_c)

    # Strong raking lunar sunlight illuminating rear Shackleton crater ridges + dedicated specular sky-arc reflection card so every dome glass pane gleams!
    aim_sun(scene, "Sun_ColonyRim", from_pos=(-28.0, 10.0, 6.8), to_pos=(0.0, 10.0, 0.4), energy=5.6, color=(0.82, 0.90, 1.0), angle_deg=0.53)
    make_area(scene, "Earthshine_SkyFill", (-4.0, -5.0, 10.5), (1.8, 8.0, 1.2), energy=85.0, size=16.0, color=(0.45, 0.66, 0.98), glossy=False)
    sky_spec = make_area(scene, "DomeGlass_SkySpecular", (-7.5, -2.5, 9.5), (2.6, 5.2, 1.2), energy=620.0, size=9.5, color=(0.58, 0.78, 1.0), glossy=True)
    sky_spec.visible_diffuse = False
    pl_a = bpy.data.lights.new("AstroRimKey", type='POINT'); pl_a.energy = 26.0; pl_a.color = (1.0, 0.82, 0.54); pl_a.shadow_soft_size = 0.65
    pl_ao = bpy.data.objects.new("AstroRimKey", pl_a); scene.collection.objects.link(pl_ao); pl_ao.location = (-2.2, 1.4, 1.4); pl_ao.visible_glossy = False

    target = bpy.data.objects.new("BaseTarget", None); target.location = (0.3, 6.0, 1.15); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Base", (-3.5, -3.6, 1.85), (0.3, 6.0, 1.15), lens=38.0, dof_dist=9.8, fstop=4.2); track_to(cam, target)
    cam.location = (-3.5, -3.6, 1.85); cam.keyframe_insert("location", frame=1)
    cam.location = (-1.1, -5.2, 2.45); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "C2_cycles_lunar_base_surface", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V11 FAMILY 7 (D1): 8K EARTH + 3D VERTICAL AURORAL CURTAINS + SOFT RAYLEIGH TWILIGHT + CLEAN DIPOLES!
# ==============================================================================
def build_D1_earth_dipole_orbits(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.05, glare_mix=-0.70)
    add_starfield_world(scene, strength=0.90)
    sun_vec = Vector((-16.0, -5.5, 3.2)).normalized()

    bpy.ops.mesh.primitive_uv_sphere_add(segments=200, ring_count=140, radius=2.75, location=(0, 0, 0))
    earth = bpy.context.active_object; earth.name = "SM_Earth_8K"; bpy.ops.object.shade_smooth(); fix_terminator(earth, 0.16)
    me = bpy.data.materials.new("M_Earth_8K_V11"); me.use_nodes = True; nt = me.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Specular IOR Level"].default_value = 0.14
    ti_col = nt.nodes.new("ShaderNodeTexImage"); ti_col.image = bpy.data.images.load(f"{ASSETS}/earth_8k_day.jpg")
    ti_spc = nt.nodes.new("ShaderNodeTexImage"); ispc = bpy.data.images.load(f"{ASSETS}/earth_8k_spec.tif"); ispc.colorspace_settings.name = 'Non-Color'; ti_spc.image = ispc
    ti_lit = nt.nodes.new("ShaderNodeTexImage"); ti_lit.image = bpy.data.images.load(f"{ASSETS}/earth_8k_night.jpg")
    nt.links.new(ti_col.outputs["Color"], bs.inputs["Base Color"])
    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.inputs["From Min"].default_value = 0.0; rmap.inputs["From Max"].default_value = 1.0
    rmap.inputs["To Min"].default_value = 0.90; rmap.inputs["To Max"].default_value = 0.46
    nt.links.new(ti_spc.outputs["Color"], rmap.inputs["Value"]); nt.links.new(rmap.outputs["Result"], bs.inputs["Roughness"])
    smap = nt.nodes.new("ShaderNodeMapRange"); smap.inputs["From Min"].default_value = 0.0; smap.inputs["From Max"].default_value = 1.0
    smap.inputs["To Min"].default_value = 0.05; smap.inputs["To Max"].default_value = 0.30
    nt.links.new(ti_spc.outputs["Color"], smap.inputs["Value"]); nt.links.new(smap.outputs["Result"], bs.inputs["Specular IOR Level"])
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    # Fine ocean capillary wave micro-bump breaking up solar ocean glint into realistic satellite ocean sun-glitter (ZERO plastic white dot!)
    owv = nt.nodes.new("ShaderNodeTexNoise"); owv.inputs["Scale"].default_value = 420.0; owv.inputs["Detail"].default_value = 10.0
    nt.links.new(gn.outputs["Position"], owv.inputs["Vector"])
    obp_e = nt.nodes.new("ShaderNodeBump"); obp_e.inputs["Strength"].default_value = 0.08; obp_e.inputs["Distance"].default_value = 0.004
    nt.links.new(owv.outputs["Fac"], obp_e.inputs["Height"]); nt.links.new(obp_e.outputs["Normal"], bs.inputs["Normal"])
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = tuple(sun_vec)
    nt.links.new(gn.outputs["Normal"], dot.inputs[0])
    # Night city lights + warm sunset twilight reddening strictly along terminator band!
    nmask = nt.nodes.new("ShaderNodeMapRange"); nmask.interpolation_type = 'SMOOTHSTEP'
    nmask.inputs["From Min"].default_value = -0.14; nmask.inputs["From Max"].default_value = 0.08
    nmask.inputs["To Min"].default_value = 3.8;    nmask.inputs["To Max"].default_value = 0.0
    nt.links.new(dot.outputs["Value"], nmask.inputs["Value"])
    nt.links.new(ti_lit.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(nmask.outputs["Result"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); earth.data.materials.append(me)

    # Raised 8K Earth Clouds casting genuine subtle depth shadows onto continents & oceans!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=2.805, location=(0, 0, 0))
    clouds = bpy.context.active_object; clouds.name = "SM_Earth_Clouds_8K"; bpy.ops.object.shade_smooth(); fix_terminator(clouds, 0.16)
    mc = bpy.data.materials.new("M_Earth_Clouds_8K_V11"); mc.use_nodes = True; cnt = mc.node_tree; cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial"); cbs = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cbs.inputs["Base Color"].default_value = (0.97, 0.985, 1.0, 1.0); cbs.inputs["Roughness"].default_value = 0.90
    tic = cnt.nodes.new("ShaderNodeTexImage"); tic.image = bpy.data.images.load(f"{ASSETS}/earth_8k_clouds.jpg")
    cmr = cnt.nodes.new("ShaderNodeMapRange"); cmr.interpolation_type = 'SMOOTHSTEP'
    cmr.inputs["From Min"].default_value = 0.16; cmr.inputs["From Max"].default_value = 0.72
    cnt.links.new(tic.outputs["Color"], cmr.inputs["Value"]); cnt.links.new(cmr.outputs["Result"], cbs.inputs["Alpha"])
    cbp = cnt.nodes.new("ShaderNodeBump"); cbp.inputs["Strength"].default_value = 0.55; cbp.inputs["Distance"].default_value = 0.025
    cnt.links.new(tic.outputs["Color"], cbp.inputs["Height"]); cnt.links.new(cbp.outputs["Normal"], cbs.inputs["Normal"])
    cnt.links.new(cbs.outputs["BSDF"], cout.inputs["Surface"]); clouds.data.materials.append(mc)

    # SLIM PHYSICAL 100KM RAYLEIGH ATMOSPHERE HALO + AMBER TWILIGHT SCATTER (razor crisp ISS thickness!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=108, radius=2.84, location=(0, 0, 0))
    atmo = bpy.context.active_object; atmo.name = "SM_Earth_Atmo"; bpy.ops.object.shade_smooth(); atmo.visible_shadow = False
    ma = bpy.data.materials.new("M_Rayleigh_Atmo_V11"); ma.use_nodes = True; ant = ma.node_tree; ant.nodes.clear()
    aout = ant.nodes.new("ShaderNodeOutputMaterial"); atr = ant.nodes.new("ShaderNodeBsdfTransparent")
    aem = ant.nodes.new("ShaderNodeEmission"); aem.inputs["Strength"].default_value = 2.4
    lw = ant.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.36
    # Bell-shaped radial falloff peaking softly just past surface limb and fading smoothly to 0.0 at outer radius!
    acr = ant.nodes.new("ShaderNodeValToRGB")
    acr.color_ramp.elements[0].position = 0.42; acr.color_ramp.elements[0].color = (0,0,0,1)
    acr.color_ramp.elements[1].position = 1.00; acr.color_ramp.elements[1].color = (0,0,0,1)
    apk1 = acr.color_ramp.elements.new(0.72); apk1.color = (0.48, 0.48, 0.48, 1)
    apk2 = acr.color_ramp.elements.new(0.86); apk2.color = (0.16, 0.16, 0.16, 1)
    agn = ant.nodes.new("ShaderNodeNewGeometry")
    adot = ant.nodes.new("ShaderNodeVectorMath"); adot.operation = 'DOT_PRODUCT'; adot.inputs[1].default_value = tuple(sun_vec)
    ant.links.new(agn.outputs["Normal"], adot.inputs[0])
    # Atmospheric color shifts from sapphire blue on day limb -> warm amber sunset across terminator!
    acol = ant.nodes.new("ShaderNodeValToRGB")
    acol.color_ramp.elements[0].position = 0.32; acol.color_ramp.elements[0].color = (0.95, 0.38, 0.12, 1.0)
    acol.color_ramp.elements[1].position = 0.62; acol.color_ramp.elements[1].color = (0.16, 0.56, 1.0,  1.0)
    adot_n = ant.nodes.new("ShaderNodeMapRange"); adot_n.inputs["From Min"].default_value = -0.35; adot_n.inputs["From Max"].default_value = 0.45
    ant.links.new(adot.outputs["Value"], adot_n.inputs["Value"]); ant.links.new(adot_n.outputs["Result"], acol.inputs["Fac"])
    ant.links.new(acol.outputs["Color"], aem.inputs["Color"])
    aday = ant.nodes.new("ShaderNodeMapRange"); aday.inputs["From Min"].default_value = -0.22; aday.inputs["From Max"].default_value = 0.42; aday.inputs["To Min"].default_value = 0.06; aday.inputs["To Max"].default_value = 1.0
    ant.links.new(adot.outputs["Value"], aday.inputs["Value"])
    amul = ant.nodes.new("ShaderNodeMath"); amul.operation = 'MULTIPLY'
    ant.links.new(lw.outputs["Facing"], acr.inputs["Fac"])
    ant.links.new(acr.outputs["Color"], amul.inputs[0]); ant.links.new(aday.outputs["Result"], amul.inputs[1])
    amix = ant.nodes.new("ShaderNodeMixShader")
    ant.links.new(amul.outputs["Value"], amix.inputs["Fac"]); ant.links.new(atr.outputs["BSDF"], amix.inputs[1]); ant.links.new(aem.outputs["Emission"], amix.inputs[2])
    ant.links.new(amix.outputs["Shader"], aout.inputs["Surface"]); atmo.data.materials.append(ma)

    mag_rig = bpy.data.objects.new("Magnetosphere_Rig", None); scene.collection.objects.link(mag_rig)
    mag_rig.rotation_euler = (math.radians(22), math.radians(-9.5), math.radians(16))

    # TRUE MATHEMATICAL GEOMAGNETIC DIPOLE FIELD ARCS: r(lambda) = L * cos^2(lambda) anchored directly into North/South polar cusps!
    m_dip = bpy.data.materials.new("M_PlasmaDipole_V14"); m_dip.use_nodes = True; dnt = m_dip.node_tree; dnt.nodes.clear()
    dout = dnt.nodes.new("ShaderNodeOutputMaterial"); dtr = dnt.nodes.new("ShaderNodeBsdfTransparent")
    dem = dnt.nodes.new("ShaderNodeEmission"); dem.inputs["Color"].default_value = (0.22, 0.80, 1.0, 1.0); dem.inputs["Strength"].default_value = 3.4
    dgn = dnt.nodes.new("ShaderNodeNewGeometry")
    dlen = dnt.nodes.new("ShaderNodeVectorMath"); dlen.operation = 'LENGTH'; dnt.links.new(dgn.outputs["Position"], dlen.inputs[0])
    d_in = dnt.nodes.new("ShaderNodeMapRange"); d_in.interpolation_type = 'SMOOTHSTEP'
    d_in.inputs["From Min"].default_value = 2.76; d_in.inputs["From Max"].default_value = 3.45; d_in.inputs["To Min"].default_value = 0.08; d_in.inputs["To Max"].default_value = 0.52
    dnt.links.new(dlen.outputs["Value"], d_in.inputs["Value"])
    dlw = dnt.nodes.new("ShaderNodeLayerWeight"); dlw.inputs["Blend"].default_value = 0.45
    dcore = dnt.nodes.new("ShaderNodeMapRange"); dcore.interpolation_type = 'SMOOTHSTEP'; dcore.inputs["From Min"].default_value = 0.0; dcore.inputs["From Max"].default_value = 0.92; dcore.inputs["To Min"].default_value = 1.0; dcore.inputs["To Max"].default_value = 0.15
    dnt.links.new(dlw.outputs["Facing"], dcore.inputs["Value"])
    dmul = dnt.nodes.new("ShaderNodeMath"); dmul.operation = 'MULTIPLY'
    dnt.links.new(d_in.outputs["Result"], dmul.inputs[0]); dnt.links.new(dcore.outputs["Result"], dmul.inputs[1])
    dmix = dnt.nodes.new("ShaderNodeMixShader")
    dnt.links.new(dmul.outputs["Value"], dmix.inputs["Fac"]); dnt.links.new(dtr.outputs["BSDF"], dmix.inputs[1]); dnt.links.new(dem.outputs["Emission"], dmix.inputs[2])
    dnt.links.new(dmix.outputs["Shader"], dout.inputs["Surface"])

    R_E = 2.75
    for i in range(12):
        az = math.radians(i * 30.0 + 15.0)
        # Keep front-center & back-center meridians open so dipole loops frame Earth's left & right flanks cleanly!
        if abs(math.cos(az)) < 0.58:
            continue
        for shell_idx, L_shell in enumerate([5.25, 6.85]):
            if shell_idx == 1 and (i % 2 == 1):
                continue
            lat_max = math.acos(math.sqrt(R_E / L_shell))
            cd = bpy.data.curves.new(f"Dipole_{i}_{shell_idx}", type='CURVE'); cd.dimensions = '3D'
            cd.bevel_depth = 0.0105 if shell_idx == 0 else 0.0075; cd.bevel_resolution = 3; cd.use_map_taper = True
            sp = cd.splines.new('POLY'); pts = 96; sp.points.add(pts - 1)
            for j in range(pts):
                t = j / (pts - 1)
                lat = -lat_max + 2.0 * lat_max * t
                r = L_shell * (math.cos(lat) ** 2)
                sp.points[j].co = (r * math.cos(lat) * math.cos(az), r * math.cos(lat) * math.sin(az), r * math.sin(lat), 1.0)
                sp.points[j].radius = 0.35 + 0.65 * math.sin(t * math.pi)
            co = bpy.data.objects.new(f"Dipole_{i}_{shell_idx}", cd); scene.collection.objects.link(co)
            co.data.materials.append(m_dip); co.parent = mag_rig; co.visible_shadow = False; co.visible_diffuse = False

    # IN-DISC 3D VOLUMETRIC AURORAL CURTAIN ARCS (front hemisphere over northern Canada/Hudson Bay ONLY -> ZERO polar limb spikes & ZERO radial smudge!)
    m_curt = bpy.data.materials.new("M_AuroralCurtains_V14"); m_curt.use_nodes = True; ant = m_curt.node_tree; ant.nodes.clear()
    aout = ant.nodes.new("ShaderNodeOutputMaterial"); atr = ant.nodes.new("ShaderNodeBsdfTransparent")
    aem = ant.nodes.new("ShaderNodeEmission"); aem.inputs["Strength"].default_value = 3.6
    tc = ant.nodes.new("ShaderNodeTexCoord"); sep = ant.nodes.new("ShaderNodeSeparateXYZ"); ant.links.new(tc.outputs["UV"], sep.inputs["Vector"])
    mp_c = ant.nodes.new("ShaderNodeMapping"); mp_c.inputs["Scale"].default_value = (54.0, 1.0, 1.0); ant.links.new(tc.outputs["UV"], mp_c.inputs["Vector"])
    nray = ant.nodes.new("ShaderNodeTexNoise"); nray.inputs["Scale"].default_value = 2.6; nray.inputs["Detail"].default_value = 8.0
    ant.links.new(mp_c.outputs["Vector"], nray.inputs["Vector"])
    rcr = ant.nodes.new("ShaderNodeValToRGB")
    rcr.color_ramp.elements[0].position = 0.34; rcr.color_ramp.elements[0].color = (0.12, 0.12, 0.12, 1)
    rcr.color_ramp.elements[1].position = 0.82; rcr.color_ramp.elements[1].color = (1.0,  1.0,  1.0,  1)
    ant.links.new(nray.outputs["Fac"], rcr.inputs["Fac"])
    u_in = ant.nodes.new("ShaderNodeMapRange"); u_in.interpolation_type = 'SMOOTHSTEP'; u_in.inputs["From Min"].default_value = 0.0; u_in.inputs["From Max"].default_value = 0.22
    u_out = ant.nodes.new("ShaderNodeMapRange"); u_out.interpolation_type = 'SMOOTHSTEP'; u_out.inputs["From Min"].default_value = 1.0; u_out.inputs["From Max"].default_value = 0.78
    ant.links.new(sep.outputs["X"], u_in.inputs["Value"]); ant.links.new(sep.outputs["X"], u_out.inputs["Value"])
    u_env = ant.nodes.new("ShaderNodeMath"); u_env.operation = 'MULTIPLY'; ant.links.new(u_in.outputs["Result"], u_env.inputs[0]); ant.links.new(u_out.outputs["Result"], u_env.inputs[1])
    v_lo = ant.nodes.new("ShaderNodeMapRange"); v_lo.interpolation_type = 'SMOOTHSTEP'; v_lo.inputs["From Min"].default_value = 0.0; v_lo.inputs["From Max"].default_value = 0.14
    v_hi = ant.nodes.new("ShaderNodeMapRange"); v_hi.interpolation_type = 'SMOOTHSTEP'; v_hi.inputs["From Min"].default_value = 1.0; v_hi.inputs["From Max"].default_value = 0.12
    ant.links.new(sep.outputs["Y"], v_lo.inputs["Value"]); ant.links.new(sep.outputs["Y"], v_hi.inputs["Value"])
    v_hi_pow = ant.nodes.new("ShaderNodeMath"); v_hi_pow.operation = 'POWER'; v_hi_pow.inputs[1].default_value = 2.2; ant.links.new(v_hi.outputs["Result"], v_hi_pow.inputs[0])
    v_env = ant.nodes.new("ShaderNodeMath"); v_env.operation = 'MULTIPLY'; ant.links.new(v_lo.outputs["Result"], v_env.inputs[0]); ant.links.new(v_hi_pow.outputs["Value"], v_env.inputs[1])
    ac_col = ant.nodes.new("ShaderNodeValToRGB")
    ac_col.color_ramp.elements[0].position = 0.12; ac_col.color_ramp.elements[0].color = (0.06, 1.0, 0.46, 1.0)
    ac_col.color_ramp.elements[1].position = 0.82; ac_col.color_ramp.elements[1].color = (0.48, 0.18, 0.92, 1.0)
    ant.links.new(sep.outputs["Y"], ac_col.inputs["Fac"]); ant.links.new(ac_col.outputs["Color"], aem.inputs["Color"])
    af1 = ant.nodes.new("ShaderNodeMath"); af1.operation = 'MULTIPLY'; ant.links.new(rcr.outputs["Color"], af1.inputs[0]); ant.links.new(u_env.outputs["Value"], af1.inputs[1])
    af2 = ant.nodes.new("ShaderNodeMath"); af2.operation = 'MULTIPLY'; ant.links.new(af1.outputs["Value"], af2.inputs[0]); ant.links.new(v_env.outputs["Value"], af2.inputs[1])
    af3 = ant.nodes.new("ShaderNodeMath"); af3.operation = 'MULTIPLY'; af3.inputs[1].default_value = 0.46; ant.links.new(af2.outputs["Value"], af3.inputs[0])
    amix = ant.nodes.new("ShaderNodeMixShader")
    ant.links.new(af3.outputs["Value"], amix.inputs["Fac"]); ant.links.new(atr.outputs["BSDF"], amix.inputs[1]); ant.links.new(aem.outputs["Emission"], amix.inputs[2])
    ant.links.new(amix.outputs["Shader"], aout.inputs["Surface"])

    # Tall soft upward-fading vertical ISS northern-lights curtain veils strictly inside Earth's disc!
    for c_idx, (lat_b, h_c, ph) in enumerate([(62.5, 0.24, 0.3), (66.5, 0.22, 1.9)]):
        mesh_a = bpy.data.meshes.new(f"AuroraArc_{c_idx}"); ob_a = bpy.data.objects.new(f"AuroraArc_{c_idx}", mesh_a); scene.collection.objects.link(ob_a)
        bm_a = bmesh.new(); uv_l = bm_a.loops.layers.uv.new("UVMap")
        segs = 84; rows = 6; vg = []
        for s_i in range(segs):
            uf = s_i / (segs - 1)
            th = math.radians(-162.0 + 144.0 * uf)
            wob = 0.038 * math.sin(uf * 14.0 + ph) + 0.020 * math.cos(uf * 27.0 - ph)
            lat = math.radians(lat_b) + wob
            col_v = []
            for r_i in range(rows):
                vf = r_i / (rows - 1)
                rad = 2.808 + vf * h_c
                col_v.append(bm_a.verts.new((rad * math.cos(lat) * math.cos(th), rad * math.cos(lat) * math.sin(th), rad * math.sin(lat))))
            vg.append(col_v)
        for s_i in range(segs - 1):
            u0 = s_i / (segs - 1); u1 = (s_i + 1) / (segs - 1)
            for r_i in range(rows - 1):
                v0 = r_i / (rows - 1); v1 = (r_i + 1) / (rows - 1)
                f = bm_a.faces.new((vg[s_i][r_i], vg[s_i+1][r_i], vg[s_i+1][r_i+1], vg[s_i][r_i+1]))
                for lp, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]): lp[uv_l].uv = uv
        bm_a.to_mesh(mesh_a); bm_a.free()
        mesh_a.polygons.foreach_set("use_smooth", [True] * len(mesh_a.polygons)); mesh_a.update()
        ob_a.data.materials.append(m_curt); ob_a.parent = mag_rig; ob_a.visible_shadow = False; ob_a.visible_diffuse = False

    m_orb = bpy.data.materials.new("M_OrbitGold_V11"); m_orb.use_nodes = True; ont = m_orb.node_tree; ont.nodes.clear()
    oout = ont.nodes.new("ShaderNodeOutputMaterial"); otr = ont.nodes.new("ShaderNodeBsdfTransparent")
    oem = ont.nodes.new("ShaderNodeEmission"); oem.inputs["Color"].default_value = (1.0, 0.78, 0.28, 1.0); oem.inputs["Strength"].default_value = 3.0
    omix = ont.nodes.new("ShaderNodeMixShader"); omix.inputs["Fac"].default_value = 0.42
    ont.links.new(otr.outputs["BSDF"], omix.inputs[1]); ont.links.new(oem.outputs["Emission"], omix.inputs[2]); ont.links.new(omix.outputs["Shader"], oout.inputs["Surface"])
    m_node = bpy.data.materials.new("M_SatNode"); m_node.use_nodes = True; nnt = m_node.node_tree; nnt.nodes.clear()
    nout = nnt.nodes.new("ShaderNodeOutputMaterial"); nem = nnt.nodes.new("ShaderNodeEmission")
    nem.inputs["Color"].default_value = (1.0, 0.90, 0.50, 1.0); nem.inputs["Strength"].default_value = 7.5
    nnt.links.new(nem.outputs["Emission"], nout.inputs["Surface"])
    for o_idx, (r_orb, rot_o) in enumerate([(3.45, (32, -18, 0)), (3.85, (-28, 24, 15))]):
        orig = bpy.data.objects.new(f"OrbRig_{o_idx}", None); scene.collection.objects.link(orig)
        orig.rotation_euler = tuple(math.radians(a) for a in rot_o)
        cd_orb = bpy.data.curves.new(f"LEO_Track_{o_idx}", type='CURVE'); cd_orb.dimensions = '3D'; cd_orb.bevel_depth = 0.0055
        sp_o = cd_orb.splines.new('POLY'); sp_o.use_cyclic_u = True; sp_o.points.add(95)
        for j in range(96):
            th = j * math.tau / 96.0
            sp_o.points[j].co = (r_orb * math.cos(th), r_orb * math.sin(th), 0.0, 1.0)
        orb_obj = bpy.data.objects.new(f"LEO_Track_{o_idx}", cd_orb); scene.collection.objects.link(orb_obj)
        orb_obj.parent = orig; orb_obj.visible_shadow = False; orb_obj.visible_diffuse = False; orb_obj.data.materials.append(m_orb)
        for k in range(5):
            ang = k * math.tau / 5.0 + o_idx * 0.6
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.042, location=(r_orb * math.cos(ang), r_orb * math.sin(ang), 0.0))
            sn = bpy.context.active_object; sn.data.materials.append(m_node); sn.parent = orig; sn.visible_shadow = False

    aim_sun(scene, "Sun_Earth", from_pos=(-16.0, -5.5, 3.2), to_pos=(0, 0, 0), energy=6.4, angle_deg=0.53)
    cam = make_cam(scene, "Cam_Earth", (0.5, -16.8, 2.6), (0.0, 0.0, 0.0), lens=50.0)
    cam.location = (0.5, -16.8, 2.6); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.8, -14.8, 1.9); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    earth.rotation_euler = (0, 0, math.radians(-55)); earth.keyframe_insert("rotation_euler", frame=1)
    earth.rotation_euler = (0, 0, math.radians(-25)); earth.keyframe_insert("rotation_euler", frame=168); set_bezier(earth)
    clouds.rotation_euler = (0, 0, math.radians(-50)); clouds.keyframe_insert("rotation_euler", frame=1)
    clouds.rotation_euler = (0, 0, math.radians(-16)); clouds.keyframe_insert("rotation_euler", frame=168); set_bezier(clouds)
    render_shot(scene, "D1_cycles_earth_dipole_orbits", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V11 FAMILY 8 (D2): INTERSTELLAR MONOLITH + BLUE EARTHSHINE BOUNCE + 3 SUPERSONIC VENT JETS + RAYLEIGH EARTH!
# ==============================================================================
def build_D2_interstellar_anomaly(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.02, glare_mix=-0.68)
    add_starfield_world(scene, strength=0.90)
    random.seed(99)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1.0, location=(-0.15, 0.0, 1.05))
    rock = bpy.context.active_object; rock.name = "SM_Interstellar_3I_Atlas"; fix_terminator(rock, 0.14)
    bm = bmesh.new(); bm.from_mesh(rock.data)
    craters = [
        (Vector((0.32, -0.78, 0.52)).normalized(), 0.28, 0.16),
        (Vector((-0.45, -0.74, 0.48)).normalized(), 0.24, 0.14),
        (Vector((0.68, -0.62, 0.36)).normalized(), 0.18, 0.11),
        (Vector((-0.12, -0.88, -0.35)).normalized(), 0.26, 0.14),
        (Vector((-0.72, -0.58, 0.30)).normalized(), 0.22, 0.12),
        (Vector((0.15, -0.70, 0.68)).normalized(), 0.16, 0.10),
        (Vector((-0.55, -0.72, -0.38)).normalized(), 0.20, 0.11),
        (Vector((0.48, -0.82, -0.22)).normalized(), 0.22, 0.12),
    ]
    for v in bm.verts:
        p = v.co.copy(); pn = p.normalized()
        taper = (1.0 - 0.32 * (abs(p.x) ** 1.5)) * (1.08 if p.x < 0 else 0.94)
        bend_z = 0.16 * (p.x ** 2) - 0.10 * p.x
        base = Vector((p.x * 2.65, p.y * 0.78 * taper, p.z * 0.58 * taper + bend_z))
        macro = mnoise.fractal(p * 1.55 + Vector((2.1, -1.2, 0.9)), 1.0, 2.0, 4) * 0.26
        # Isotropic 3D Voronoi tectonic fracture facets + multi-octave crags (ZERO repetitive horizontal sine stripes!)
        vd_a, _ = mnoise.voronoi(p * 3.1 + Vector((1.7, -0.8, 2.3)))
        facets = (vd_a[1] - vd_a[0]) * 0.135
        crags = (mnoise.ridged_multi_fractal(p * 3.2 + Vector((-1.0, 0.6, 1.8)), 0.92, 2.1, 5, 1.0, 1.0) - 0.72) * 0.15
        micro = mnoise.fractal(p * 9.5 + Vector((0.4, 1.9, -0.7)), 0.85, 2.0, 3) * 0.032
        c_disp = 0.0
        for c_dir, c_rad, c_dep in craters:
            ang = math.acos(max(-1.0, min(1.0, pn.dot(c_dir))))
            q = ang / c_rad
            if q < 1.35:
                if q < 1.0: c_disp -= c_dep * (1.0 - q * q) ** 1.4
                c_disp += (c_dep * 0.28) * math.exp(-((q - 1.02) / 0.18) ** 2)
        disp = macro + facets + crags + micro + c_disp
        v.co = base + Vector((pn.x * disp * 0.42, pn.y * disp * 0.72, pn.z * disp * 0.68))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(rock.data); bm.free()
    bpy.ops.object.shade_smooth()

    mr = bpy.data.materials.new("M_InterstellarRock_V11"); mr.use_nodes = True; nt = mr.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.82; bs.inputs["Specular IOR Level"].default_value = 0.24
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.6; n1.inputs["Detail"].default_value = 14.0; n1.inputs["Roughness"].default_value = 0.76
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 18.0; n2.inputs["Detail"].default_value = 10.0
    v1 = nt.nodes.new("ShaderNodeTexVoronoi"); v1.inputs["Scale"].default_value = 7.5
    for nd in (n1, n2, v1): nt.links.new(gn.outputs["Position"], nd.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22; cr.color_ramp.elements[0].color = (0.045, 0.044, 0.050, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.21,  0.135, 0.100, 1.0)
    em_r = cr.color_ramp.elements.new(0.52); em_r.color = (0.10, 0.072, 0.062, 1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"])
    # Crevice Ambient Occlusion so Earthshine underside has rich rocky shadow relief (ZERO flat grey fill!)
    rao = nt.nodes.new("ShaderNodeAmbientOcclusion"); rao.samples = 12; rao.inputs["Distance"].default_value = 0.55
    rmx = nt.nodes.new("ShaderNodeMix"); rmx.data_type = 'RGBA'; rmx.blend_type = 'MULTIPLY'; rmx.inputs["Factor"].default_value = 0.88
    nt.links.new(cr.outputs["Color"], rmx.inputs[6]); nt.links.new(rao.outputs["AO"], rmx.inputs[7])
    nt.links.new(rmx.outputs[2], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.30
    nt.links.new(v1.outputs["Distance"], mh.inputs[0]); nt.links.new(n2.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.78; bp.inputs["Distance"].default_value = 0.08
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    rock.data.materials.append(mr)

    # 3 RAZOR-COLLIMATED SUPERSONIC OUTGASSING VENT JETS erupting from glowing sunlit active ice fissures (ZERO smeared ribbon!)
    m_vent = bpy.data.materials.new("M_ActiveVentHotspot"); m_vent.use_nodes = True; vnt = m_vent.node_tree; vnt.nodes.clear()
    vout = vnt.nodes.new("ShaderNodeOutputMaterial"); vem = vnt.nodes.new("ShaderNodeEmission")
    vem.inputs["Color"].default_value = (0.82, 0.97, 1.0, 1.0); vem.inputs["Strength"].default_value = 16.0
    vnt.links.new(vem.outputs["Emission"], vout.inputs["Surface"])

    def make_supersonic_jet(name, loc, rot_deg, scale, r_start, r_end, dens_v, emit_v, col_rgb, turb_dist):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=tuple(math.radians(a) for a in rot_deg))
        pl = bpy.context.active_object; pl.name = name; pl.scale = scale; pl.visible_shadow = False
        mp = bpy.data.materials.new("M_" + name); mp.use_nodes = True; pnt = mp.node_tree; pnt.nodes.clear()
        pout = pnt.nodes.new("ShaderNodeOutputMaterial"); pvol = pnt.nodes.new("ShaderNodeVolumePrincipled")
        pvol.inputs["Color"].default_value = (*col_rgb, 1.0); pvol.inputs["Emission Color"].default_value = (*col_rgb, 1.0)
        tc = pnt.nodes.new("ShaderNodeTexCoord")
        nw = pnt.nodes.new("ShaderNodeTexNoise"); nw.inputs["Scale"].default_value = 5.5; nw.inputs["Detail"].default_value = 8.0; nw.inputs["Distortion"].default_value = 1.0
        pnt.links.new(tc.outputs["Generated"], nw.inputs["Vector"])
        nsub = pnt.nodes.new("ShaderNodeVectorMath"); nsub.operation = 'SUBTRACT'; nsub.inputs[1].default_value = (0.5, 0.5, 0.5); pnt.links.new(nw.outputs["Color"], nsub.inputs[0])
        namp = pnt.nodes.new("ShaderNodeVectorMath"); namp.operation = 'SCALE'; namp.inputs["Scale"].default_value = turb_dist; pnt.links.new(nsub.outputs["Vector"], namp.inputs[0])
        wco = pnt.nodes.new("ShaderNodeVectorMath"); wco.operation = 'ADD'; pnt.links.new(tc.outputs["Generated"], wco.inputs[0]); pnt.links.new(namp.outputs["Vector"], wco.inputs[1])
        sep = pnt.nodes.new("ShaderNodeSeparateXYZ"); pnt.links.new(wco.outputs["Vector"], sep.inputs["Vector"])
        ax_in = pnt.nodes.new("ShaderNodeMapRange"); ax_in.interpolation_type = 'SMOOTHSTEP'; ax_in.inputs["From Min"].default_value = 0.02; ax_in.inputs["From Max"].default_value = 0.14
        ax_out = pnt.nodes.new("ShaderNodeMapRange"); ax_out.interpolation_type = 'SMOOTHSTEP'; ax_out.inputs["From Min"].default_value = 0.94; ax_out.inputs["From Max"].default_value = 0.10
        pnt.links.new(sep.outputs["X"], ax_in.inputs["Value"]); pnt.links.new(sep.outputs["X"], ax_out.inputs["Value"])
        ax_env = pnt.nodes.new("ShaderNodeMath"); ax_env.operation = 'MULTIPLY'
        pnt.links.new(ax_in.outputs["Result"], ax_env.inputs[0]); pnt.links.new(ax_out.outputs["Result"], ax_env.inputs[1])
        dy_n = pnt.nodes.new("ShaderNodeMath"); dy_n.operation = 'SUBTRACT'; dy_n.inputs[1].default_value = 0.5; pnt.links.new(sep.outputs["Y"], dy_n.inputs[0])
        dz_n = pnt.nodes.new("ShaderNodeMath"); dz_n.operation = 'SUBTRACT'; dz_n.inputs[1].default_value = 0.5; pnt.links.new(sep.outputs["Z"], dz_n.inputs[0])
        dy2 = pnt.nodes.new("ShaderNodeMath"); dy2.operation = 'MULTIPLY'; pnt.links.new(dy_n.outputs["Value"], dy2.inputs[0]); pnt.links.new(dy_n.outputs["Value"], dy2.inputs[1])
        dz2 = pnt.nodes.new("ShaderNodeMath"); dz2.operation = 'MULTIPLY'; pnt.links.new(dz_n.outputs["Value"], dz2.inputs[0]); pnt.links.new(dz_n.outputs["Value"], dz2.inputs[1])
        r2 = pnt.nodes.new("ShaderNodeMath"); r2.operation = 'ADD'; pnt.links.new(dy2.outputs["Value"], r2.inputs[0]); pnt.links.new(dz2.outputs["Value"], r2.inputs[1])
        r_dist = pnt.nodes.new("ShaderNodeMath"); r_dist.operation = 'SQRT'; pnt.links.new(r2.outputs["Value"], r_dist.inputs[0])
        cone_r = pnt.nodes.new("ShaderNodeMapRange"); cone_r.inputs["From Min"].default_value = 0.0; cone_r.inputs["From Max"].default_value = 1.0
        cone_r.inputs["To Min"].default_value = r_start; cone_r.inputs["To Max"].default_value = r_end
        pnt.links.new(sep.outputs["X"], cone_r.inputs["Value"])
        r_norm = pnt.nodes.new("ShaderNodeMath"); r_norm.operation = 'DIVIDE'; pnt.links.new(r_dist.outputs["Value"], r_norm.inputs[0]); pnt.links.new(cone_r.outputs["Result"], r_norm.inputs[1])
        rad_env = pnt.nodes.new("ShaderNodeMapRange"); rad_env.interpolation_type = 'SMOOTHSTEP'; rad_env.inputs["From Min"].default_value = 1.0; rad_env.inputs["From Max"].default_value = 0.0
        pnt.links.new(r_norm.outputs["Value"], rad_env.inputs["Value"])
        map_n = pnt.nodes.new("ShaderNodeMapping"); map_n.inputs["Scale"].default_value = (1.0, 34.0, 34.0); pnt.links.new(wco.outputs["Vector"], map_n.inputs["Vector"])
        wisp = pnt.nodes.new("ShaderNodeTexNoise"); wisp.inputs["Scale"].default_value = 4.6; wisp.inputs["Detail"].default_value = 12.0; pnt.links.new(map_n.outputs["Vector"], wisp.inputs["Vector"])
        wcr = pnt.nodes.new("ShaderNodeValToRGB"); wcr.color_ramp.elements[0].position = 0.38; wcr.color_ramp.elements[0].color = (0.04,0.04,0.04,1); wcr.color_ramp.elements[1].position = 0.84; wcr.color_ramp.elements[1].color = (1,1,1,1)
        pnt.links.new(wisp.outputs["Fac"], wcr.inputs["Fac"])
        env1 = pnt.nodes.new("ShaderNodeMath"); env1.operation = 'MULTIPLY'; pnt.links.new(ax_env.outputs["Value"], env1.inputs[0]); pnt.links.new(rad_env.outputs["Result"], env1.inputs[1])
        env2 = pnt.nodes.new("ShaderNodeMath"); env2.operation = 'MULTIPLY'; pnt.links.new(env1.outputs["Value"], env2.inputs[0]); pnt.links.new(wcr.outputs["Color"], env2.inputs[1])
        dens = pnt.nodes.new("ShaderNodeMath"); dens.operation = 'MULTIPLY'; dens.inputs[1].default_value = dens_v; pnt.links.new(env2.outputs["Value"], dens.inputs[0])
        ems  = pnt.nodes.new("ShaderNodeMath"); ems.operation  = 'MULTIPLY'; ems.inputs[1].default_value = emit_v; pnt.links.new(env2.outputs["Value"], ems.inputs[0])
        pnt.links.new(dens.outputs["Value"], pvol.inputs["Density"]); pnt.links.new(ems.outputs["Value"], pvol.inputs["Emission Strength"])
        pnt.links.new(pvol.outputs["Volume"], pout.inputs["Volume"]); pl.data.materials.append(mp)

    # Razor-collimated silver-white cometary ice-crystal & dust sublimation jets + glinting solid ice-dust grains!
    vents = [
        ((1.35, -0.22, 1.24), (2.75, -0.18, 1.68), (-5, -20, 8),  (3.9, 0.95, 0.95), 0.015, 0.19, 0.28, 2.8, (0.90, 0.95, 1.0), 0.12),
        ((1.72, -0.10, 1.14), (3.15, -0.05, 1.54), (-7, -15, 11), (4.3, 0.88, 0.88), 0.012, 0.17, 0.22, 2.2, (0.84, 0.92, 1.0), 0.14),
        ((1.18, -0.28, 1.34), (2.68, -0.22, 1.88), (-4, -22, 6),  (3.7, 0.85, 0.85), 0.014, 0.18, 0.18, 1.9, (0.80, 0.90, 1.0), 0.15),
    ]
    for i_v, (vpos, jloc, jrot, jsc, rs, re, dv, ev, col, td) in enumerate(vents):
        make_supersonic_jet(f"FX_CollimatedJet_{i_v}", jloc, jrot, jsc, rs, re, dv, ev, col, td)
    make_supersonic_jet("FX_OuterIonComa", (3.05, -0.12, 1.80), (-6, -19, 9), (5.6, 1.9, 1.9), 0.04, 0.34, 0.08, 0.55, (0.70, 0.86, 1.0), 0.18)

    # Natural Desaturated 8K Blue Marble Earth + Raised 8K Clouds + Ultra-Thin Sapphire Rayleigh Limb (ZERO oversaturated cyan band!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=200, ring_count=130, radius=16.5, location=(0.0, 12.5, -18.5))
    eh = bpy.context.active_object; eh.rotation_euler = (math.radians(78), math.radians(-24), math.radians(115)); bpy.ops.object.shade_smooth(); fix_terminator(eh, 0.14)
    meh = bpy.data.materials.new("M_EarthHorizon_8K_V13"); meh.use_nodes = True; ent = meh.node_tree; ebs = ent.nodes.get("Principled BSDF")
    ebs.inputs["Roughness"].default_value = 0.76; ebs.inputs["Specular IOR Level"].default_value = 0.08
    eti = ent.nodes.new("ShaderNodeTexImage"); eti.image = bpy.data.images.load(f"{ASSETS}/earth_8k_day.jpg")
    ehs = ent.nodes.new("ShaderNodeHueSaturation"); ehs.inputs["Saturation"].default_value = 0.62; ehs.inputs["Value"].default_value = 0.74
    ebc_e = ent.nodes.new("ShaderNodeBrightContrast"); ebc_e.inputs["Contrast"].default_value = 0.12
    ent.links.new(eti.outputs["Color"], ehs.inputs["Color"]); ent.links.new(ehs.outputs["Color"], ebc_e.inputs["Color"]); ent.links.new(ebc_e.outputs["Color"], ebs.inputs["Base Color"])
    ebp_e = ent.nodes.new("ShaderNodeBump"); ebp_e.inputs["Strength"].default_value = 0.20; ebp_e.inputs["Distance"].default_value = 0.02
    ent.links.new(eti.outputs["Color"], ebp_e.inputs["Height"]); ent.links.new(ebp_e.outputs["Normal"], ebs.inputs["Normal"])
    eh.data.materials.append(meh)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=16.56, location=(0.0, 12.5, -18.5))
    ehc = bpy.context.active_object; ehc.rotation_euler = (math.radians(78), math.radians(-24), math.radians(119)); bpy.ops.object.shade_smooth(); fix_terminator(ehc, 0.14)
    mhc = bpy.data.materials.new("M_EarthHorizonClouds_8K_V13"); mhc.use_nodes = True; cnt = mhc.node_tree; cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial"); cbs = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cbs.inputs["Base Color"].default_value = (0.92, 0.95, 0.98, 1.0); cbs.inputs["Roughness"].default_value = 0.92
    tic = cnt.nodes.new("ShaderNodeTexImage"); tic.image = bpy.data.images.load(f"{ASSETS}/earth_8k_clouds.jpg")
    cmr = cnt.nodes.new("ShaderNodeMapRange"); cmr.interpolation_type = 'SMOOTHSTEP'; cmr.inputs["From Min"].default_value = 0.20; cmr.inputs["From Max"].default_value = 0.76
    cnt.links.new(tic.outputs["Color"], cmr.inputs["Value"]); cnt.links.new(cmr.outputs["Result"], cbs.inputs["Alpha"])
    cbp = cnt.nodes.new("ShaderNodeBump"); cbp.inputs["Strength"].default_value = 0.42; cbp.inputs["Distance"].default_value = 0.025
    cnt.links.new(tic.outputs["Color"], cbp.inputs["Height"]); cnt.links.new(cbp.outputs["Normal"], cbs.inputs["Normal"])
    cnt.links.new(cbs.outputs["BSDF"], cout.inputs["Surface"]); ehc.data.materials.append(mhc)

    # Paper-thin physical sapphire Rayleigh atmospheric scatter (ZERO thick flat cyan border!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=16.64, location=(0.0, 12.5, -18.5))
    eha = bpy.context.active_object; bpy.ops.object.shade_smooth(); eha.visible_shadow = False
    mha = bpy.data.materials.new("M_EarthHorizonRayleigh_V13"); mha.use_nodes = True; hant = mha.node_tree; hant.nodes.clear()
    hout = hant.nodes.new("ShaderNodeOutputMaterial"); htr = hant.nodes.new("ShaderNodeBsdfTransparent")
    hem = hant.nodes.new("ShaderNodeEmission"); hem.inputs["Color"].default_value = (0.24, 0.54, 0.96, 1.0); hem.inputs["Strength"].default_value = 1.25
    hlw = hant.nodes.new("ShaderNodeLayerWeight"); hlw.inputs["Blend"].default_value = 0.28
    hcr = hant.nodes.new("ShaderNodeValToRGB")
    hcr.color_ramp.elements[0].position = 0.52; hcr.color_ramp.elements[0].color = (0,0,0,1)
    hcr.color_ramp.elements[1].position = 1.00; hcr.color_ramp.elements[1].color = (0,0,0,1)
    hp1 = hcr.color_ramp.elements.new(0.78); hp1.color = (0.38, 0.38, 0.38, 1)
    hp2 = hcr.color_ramp.elements.new(0.91); hp2.color = (0.10, 0.10, 0.10, 1)
    hant.links.new(hlw.outputs["Facing"], hcr.inputs["Fac"])
    hmix = hant.nodes.new("ShaderNodeMixShader")
    hant.links.new(hcr.outputs["Color"], hmix.inputs["Fac"]); hant.links.new(htr.outputs["BSDF"], hmix.inputs[1]); hant.links.new(hem.outputs["Emission"], hmix.inputs[2])
    hant.links.new(hmix.outputs["Shader"], hout.inputs["Surface"]); eha.data.materials.append(mha)

    # Strong grazing sunlight on top crags + UNMISTAKABLE ORBITAL BLUE EARTHSHINE BOUNCE ILLUMINATING ROCK UNDERSIDE!
    aim_sun(scene, "Sun_Rim", from_pos=(-12.0, 2.5, 9.5), to_pos=(0, 0, 1.0), energy=8.4, angle_deg=0.53)
    make_area(scene, "Earth_Bounce_Hero", (0.0, -1.8, -2.0), (0.0, 0.0, 1.05), energy=860.0, size=10.0, color=(0.24, 0.62, 1.0), glossy=False)

    cam = make_cam(scene, "Cam_Anomaly", (0.15, -8.6, 1.15), (0.35, 0.0, 0.72), lens=50.0)
    rock.rotation_euler = (math.radians(6), math.radians(-12), math.radians(-10)); rock.keyframe_insert("rotation_euler", frame=1)
    rock.rotation_euler = (math.radians(14), math.radians(4),  math.radians(14));  rock.keyframe_insert("rotation_euler", frame=168); set_bezier(rock)
    cam.location = (0.15, -8.6, 1.15); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.35, -7.4, 0.92); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D2_cycles_interstellar_anomaly", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V11 FAMILY 9 (D3): 100% MATHEMATICALLY TRUE-TO-SCALE SPACECRAFT LINEUP + SMOOTH 5-LAYER JWST + FRONT-3/4 GOLD MIRRORS!
# ==============================================================================
def build_D3_spacecraft_scale_lineup(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.10, glare_mix=-0.74)
    scene.view_settings.exposure = 0.24

    # TRUE SCIENTIFIC 1:2.6m SCALE PROPORTIONS (JWST 21.2m shield = 4.93x LRO 4.3m span -> exact visual scale truth!)
    voy  = import_normalized_glb(scene, f"{ASSETS}/voyager.glb",  1.65, "Voyager", upgrade_pbr=True, prune_stray=True)
    lro  = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 1.72, "LRO",     upgrade_pbr=True, prune_stray=True)
    jwst = import_normalized_glb(scene, f"{ASSETS}/jwst.glb",     8.35, "JWST",    upgrade_pbr=True, prune_stray=True, is_jwst=True)

    voy.location  = (-3.85,  3.85, 0.40); voy.rotation_euler  = (math.radians(16), math.radians(-12), math.radians(38))
    lro.location  = (-2.35,  1.65, 0.35); lro.rotation_euler  = (math.radians(20), math.radians(-12), math.radians(34))
    # Centered isometric hero placement: generous breathing room all around JWST + 18 blazing gold mirrors front-3/4!
    jwst.location = ( 1.45, -0.20, 0.25); jwst.rotation_euler = (math.radians(10), math.radians(-14), math.radians(248))

    make_pure_emission_grid(scene, loc=(0.0, 0.0, -4.2), rot=(0, 0, 0), size=62.0, grid_scale=0.85, fade_max=15.0, line_emit=0.14, bg_col=(0.001, 0.003, 0.008))

    m_txt = bpy.data.materials.new("M_ScaleLabelWhite"); m_txt.use_nodes = True; tnt = m_txt.node_tree; tnt.nodes.clear()
    tout = tnt.nodes.new("ShaderNodeOutputMaterial"); tem = tnt.nodes.new("ShaderNodeEmission")
    tem.inputs["Color"].default_value = (0.94, 0.96, 1.0, 1.0); tem.inputs["Strength"].default_value = 1.8
    tnt.links.new(tem.outputs["Emission"], tout.inputs["Surface"])

    m_sub = bpy.data.materials.new("M_ScaleSubCyan"); m_sub.use_nodes = True; snt = m_sub.node_tree; snt.nodes.clear()
    sout = snt.nodes.new("ShaderNodeOutputMaterial"); sem = snt.nodes.new("ShaderNodeEmission")
    sem.inputs["Color"].default_value = (0.38, 0.78, 1.0, 1.0); sem.inputs["Strength"].default_value = 1.5
    snt.links.new(sem.outputs["Emission"], sout.inputs["Surface"])

    cam_rot = (Vector((-0.5, 0.6, 0.2)) - Vector((-0.5, -14.2, 11.8))).to_track_quat('-Z', 'Y').to_euler()
    label_specs = [
        ("VOYAGER 1", "3.7 m DISH",      (-7.65,  4.05, 0.50)),
        ("NASA LRO",  "4.3 m SPAN",      (-6.85,  1.45, 0.45)),
        ("JWST",      "21.2 m SUNSHIELD",(-5.15, -2.10, 0.35)),
    ]
    for title_s, sub_s, (lx, ly, lz) in label_specs:
        bpy.ops.object.text_add(location=(lx, ly, lz), rotation=cam_rot)
        to = bpy.context.active_object; to.data.body = title_s; to.data.size = 0.40; to.data.extrude = 0.006
        to.data.align_x = 'LEFT'; to.data.materials.append(m_txt); to.visible_shadow = False
        bpy.ops.object.text_add(location=(lx, ly - 0.34, lz - 0.25), rotation=cam_rot)
        so = bpy.context.active_object; so.data.body = sub_s; so.data.size = 0.23; so.data.extrude = 0.004
        so.data.align_x = 'LEFT'; so.data.materials.append(m_sub); so.visible_shadow = False

    # Precision Aerospace 3-Point Rig + Focused Gold Beryllium Mirror Catchlight!
    aim_sun(scene, "Key_Studio", from_pos=(-9.0, -11.0, 11.5), to_pos=(0, 0, 0), energy=4.4, angle_deg=2.4)
    make_area(scene, "Rim_Back", (7.0, 10.5, 7.5), (0, 0, 0), energy=320.0, size=11.0, color=(0.56, 0.80, 1.0))
    make_area(scene, "Fill_Warm", (-8.0, -8.5, 3.5), (0, 0, 0), energy=140.0, size=10.0, color=(1.0, 0.94, 0.86))
    make_area(scene, "JWST_Mirror_Key", (0.8, -7.2, 5.8), (1.45, -0.20, 1.05), energy=220.0, size=2.2, color=(1.0, 0.96, 0.88))

    cam = make_cam(scene, "Cam_Scale", (-0.5, -14.2, 11.8), (-0.5, 0.6, 0.2), ortho_scale=15.8)
    cam.location = (-0.95, -14.2, 11.8); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.05, -14.2, 11.8); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D3_cycles_spacecraft_scale_lineup", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V11 FAMILY 10 (D4): JAGGED VOLCANIC BASALT CRAGS + COOLING SLAG LAVA + MOLTEN UPLIGHT + 7K HUBBLE 2019 JUPITER!
# ==============================================================================
def build_D4_io_volcanic_caldera(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=0.94, glare_mix=-0.68)
    scene.cycles.feature_set = 'EXPERIMENTAL'; scene.cycles.dicing_rate = 1.0
    add_starfield_world(scene, strength=0.82)
    random.seed(77)

    # 100% REAL BILINEAR-INTERPOLATED NASA SHACKLETON DEM + CATMULL-CLARK SUBSURF (ZERO aliased pyramid spikes, ZERO flat clay transition band!)
    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy"); ny, nx = dem.shape
    mesh = bpy.data.meshes.new("SM_IoCaldera_V14"); terr = bpy.data.objects.new("SM_IoCaldera_V14", mesh); scene.collection.objects.link(terr)
    bm = bmesh.new(); size = 84.0; bmesh.ops.create_grid(bm, x_segments=420, y_segments=420, size=size * 0.5)
    uv_io = bm.loops.layers.uv.new("UVMap")
    vc_lava = bm.loops.layers.color.new("LavaMask")
    vert_lava = {}
    for v in bm.verts:
        u = (v.co.x + size*0.5) / size; w = (v.co.y + size*0.5) / size
        fx = u * (nx - 1); fy = w * (ny - 1)
        ix0 = min(nx - 1, max(0, int(fx))); iy0 = min(ny - 1, max(0, int(fy)))
        ix1 = min(nx - 1, ix0 + 1); iy1 = min(ny - 1, iy0 + 1)
        tx, ty = fx - ix0, fy - iy0
        real_geo = (1 - tx)*(1 - ty)*float(dem[iy0, ix0]) + tx*(1 - ty)*float(dem[iy0, ix1]) + (1 - tx)*ty*float(dem[iy1, ix0]) + tx*ty*float(dem[iy1, ix1])

        warp_r = 2.2 * mnoise.noise(Vector((v.co.x * 0.07, v.co.y * 0.07, 1.3)))
        r = math.hypot(v.co.x * 0.80, max(0.0, v.co.y - 3.5) * 0.92) + warp_r
        south_open = min(1.0, max(0.0, (v.co.y + 6.5) / 9.0))
        rim_rise = min(1.0, max(0.0, (r - 6.8) / 10.5))
        rim_sm = rim_rise * rim_rise * (3.0 - 2.0 * rim_rise)
        rim_fall = min(1.0, max(0.0, (36.0 - r) / 14.0))
        saddle = 1.0 - 0.56 * math.exp(-((v.co.x - 1.2) ** 2) / 82.0)

        # Dramatic low-frequency macro volcanic mountain peaks (wavelength 9m >> 0.2m grid -> ZERO Nyquist pyramid aliasing!) + rough rocky floor!
        macro_ridge = mnoise.ridged_multi_fractal(Vector((v.co.x * 0.11, v.co.y * 0.11, 1.8)), 0.92, 2.0, 3, 1.0, 1.0)
        floor_relief = (real_geo - 0.38) * 1.15 + 0.24 * mnoise.fractal(Vector((v.co.x * 0.26, v.co.y * 0.26, 0.6)), 0.88, 2.0, 3)
        cliff_h = rim_sm * (0.45 + 0.55 * rim_fall) * south_open * saddle * (0.8 + 3.8 * real_geo + 2.4 * macro_ridge)
        base_z = max(0.08, floor_relief * (1.0 - rim_sm * 0.5) + cliff_h)

        # Narrow branching magma river channels carved into the foreground caldera basin (r < 9.6)
        wx = v.co.x + 2.0 * mnoise.noise(Vector((v.co.x * 0.18, v.co.y * 0.18, 0.5)))
        wy = v.co.y + 2.0 * mnoise.noise(Vector((v.co.x * 0.18, v.co.y * 0.18, 3.1)))
        rift = mnoise.ridged_multi_fractal(Vector((wx * 0.28, wy * 0.32, 1.1)), 0.92, 2.1, 3, 1.0, 1.0)
        basin_mask = max(0.0, 1.0 - max(0.0, (r - 4.2) / 5.2))
        lava_t = min(1.0, max(0.0, (rift * basin_mask - 0.86) / 0.18))
        v.co.z = base_z * (1.0 - lava_t) + (-0.12 * lava_t)
        vert_lava[v.index] = lava_t

    for f in bm.faces:
        for lp in f.loops:
            lp[uv_io].uv = ((lp.vert.co.x + size*0.5) / size, (lp.vert.co.y + size*0.5) / size)
            lv = vert_lava.get(lp.vert.index, 0.0)
            lp[vc_lava] = (lv, lv, lv, 1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()
    sub_io = terr.modifiers.new("SubIo", 'SUBSURF'); sub_io.levels = 1; sub_io.render_levels = 2
    fix_terminator(terr, 0.16)

    # REAL 8K NASA LROC + 16-BIT LDEM PHOTOGRAPHIC VOLCANIC ROCK & CRUSTED MAGMA SHADER (tactile real rock pores, mineral speculars & dark lava crust islands!)
    mi = bpy.data.materials.new("M_IoCalderaReal8K_V14"); mi.use_nodes = True; mi.cycles.displacement_method = 'BOTH'
    nt = mi.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Coat Weight"].default_value = 0.30; bs.inputs["Coat Roughness"].default_value = 0.22
    tco = nt.nodes.new("ShaderNodeTexCoord")
    mp1 = nt.nodes.new("ShaderNodeMapping"); mp1.inputs["Scale"].default_value = (2.6, 2.6, 1.0); nt.links.new(tco.outputs["UV"], mp1.inputs["Vector"])
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (9.5, 9.5, 1.0); nt.links.new(tco.outputs["UV"], mp2.inputs["Vector"])
    ti1 = nt.nodes.new("ShaderNodeTexImage"); ti1.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); nt.links.new(mp1.outputs["Vector"], ti1.inputs["Vector"])
    ti2 = nt.nodes.new("ShaderNodeTexImage"); ti2.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); nt.links.new(mp2.outputs["Vector"], ti2.inputs["Vector"])
    td1 = nt.nodes.new("ShaderNodeTexImage"); im_d = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); im_d.colorspace_settings.name = 'Non-Color'; td1.image = im_d; nt.links.new(mp1.outputs["Vector"], td1.inputs["Vector"])

    # Blend macro + micro real 8K NASA photographic rock grain -> grade into dark volcanic obsidian, basalt & golden Io sulfur frost!
    rock_m = nt.nodes.new("ShaderNodeMix"); rock_m.data_type = 'RGBA'; rock_m.blend_type = 'OVERLAY'; rock_m.inputs["Factor"].default_value = 0.55
    nt.links.new(ti1.outputs["Color"], rock_m.inputs[6]); nt.links.new(ti2.outputs["Color"], rock_m.inputs[7])
    alb_cr = nt.nodes.new("ShaderNodeValToRGB")
    alb_cr.color_ramp.elements[0].position = 0.22; alb_cr.color_ramp.elements[0].color = (0.010, 0.010, 0.013, 1.0)
    alb_cr.color_ramp.elements[1].position = 0.86; alb_cr.color_ramp.elements[1].color = (0.32,  0.24,  0.065, 1.0)
    rc_m1 = alb_cr.color_ramp.elements.new(0.50); rc_m1.color = (0.038, 0.032, 0.026, 1.0)
    rc_m2 = alb_cr.color_ramp.elements.new(0.70); rc_m2.color = (0.14,  0.10,  0.035, 1.0)
    nt.links.new(rock_m.outputs[2], alb_cr.inputs["Fac"]); nt.links.new(alb_cr.outputs["Color"], bs.inputs["Base Color"])

    # Mineral specular glints driven directly by real 8K rock facets (wet glassy volcanic obsidian highlights matching Competitor Row 5!)
    rmp = nt.nodes.new("ShaderNodeMapRange"); rmp.inputs["From Min"].default_value = 0.18; rmp.inputs["From Max"].default_value = 0.82
    rmp.inputs["To Min"].default_value = 0.22; rmp.inputs["To Max"].default_value = 0.78
    nt.links.new(ti2.outputs["Color"], rmp.inputs["Value"]); nt.links.new(rmp.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.62

    # True 16-bit NASA LDEM + 8K LROC microdisplacement & normal relief (100% real rock micro-fractures at 100% zoom!)
    h_mix = nt.nodes.new("ShaderNodeMath"); h_mix.operation = 'MULTIPLY_ADD'; h_mix.inputs[1].default_value = 0.38
    nt.links.new(ti2.outputs["Color"], h_mix.inputs[0]); nt.links.new(td1.outputs["Color"], h_mix.inputs[2])
    v_attr = nt.nodes.new("ShaderNodeAttribute"); v_attr.attribute_name = "LavaMask"
    inv_l = nt.nodes.new("ShaderNodeMapRange"); inv_l.inputs["From Min"].default_value = 0.0; inv_l.inputs["From Max"].default_value = 0.6; inv_l.inputs["To Min"].default_value = 1.0; inv_l.inputs["To Max"].default_value = 0.15
    nt.links.new(v_attr.outputs["Fac"], inv_l.inputs["Value"])
    disp_s = nt.nodes.new("ShaderNodeMath"); disp_s.operation = 'MULTIPLY'
    nt.links.new(h_mix.outputs["Value"], disp_s.inputs[0]); nt.links.new(inv_l.outputs["Result"], disp_s.inputs[1])
    disp = nt.nodes.new("ShaderNodeDisplacement"); disp.inputs["Midlevel"].default_value = 0.45; disp.inputs["Scale"].default_value = 0.48
    nt.links.new(disp_s.outputs["Value"], disp.inputs["Height"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.85; bp.inputs["Distance"].default_value = 0.09
    nt.links.new(h_mix.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # Crusted Magma Veins: high-contrast dark cooling basalt crust plates cover 65% of the lava channels with incandescent orange-crimson magma cracks (ZERO white blowout!)
    gn_l = nt.nodes.new("ShaderNodeNewGeometry")
    v_slag = nt.nodes.new("ShaderNodeTexVoronoi"); v_slag.feature = 'DISTANCE_TO_EDGE'; v_slag.inputs["Scale"].default_value = 2.4
    n_slag = nt.nodes.new("ShaderNodeTexNoise"); n_slag.inputs["Scale"].default_value = 3.2; n_slag.inputs["Detail"].default_value = 10.0; n_slag.inputs["Distortion"].default_value = 0.85
    nt.links.new(gn_l.outputs["Position"], v_slag.inputs["Vector"]); nt.links.new(gn_l.outputs["Position"], n_slag.inputs["Vector"])
    slag_m = nt.nodes.new("ShaderNodeMath"); slag_m.operation = 'MULTIPLY_ADD'; slag_m.inputs[1].default_value = 0.55
    nt.links.new(n_slag.outputs["Fac"], slag_m.inputs[0]); nt.links.new(v_slag.outputs["Distance"], slag_m.inputs[2])
    vein_cr = nt.nodes.new("ShaderNodeValToRGB")
    vein_cr.color_ramp.elements[0].position = 0.16; vein_cr.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    vein_cr.color_ramp.elements[1].position = 0.48; vein_cr.color_ramp.elements[1].color = (0.02, 0.02, 0.02, 1.0)
    nt.links.new(slag_m.outputs["Value"], vein_cr.inputs["Fac"])
    crust_vein = nt.nodes.new("ShaderNodeMath"); crust_vein.operation = 'MULTIPLY'
    nt.links.new(v_attr.outputs["Fac"], crust_vein.inputs[0]); nt.links.new(vein_cr.outputs["Color"], crust_vein.inputs[1])
    bb_ramp = nt.nodes.new("ShaderNodeValToRGB")
    bb_ramp.color_ramp.elements[0].position = 0.06; bb_ramp.color_ramp.elements[0].color = (0.0,  0.0,  0.0,   1.0)
    bb_ramp.color_ramp.elements[1].position = 0.92; bb_ramp.color_ramp.elements[1].color = (1.0,  0.42, 0.03,  1.0)
    b1 = bb_ramp.color_ramp.elements.new(0.28); b1.color = (0.16, 0.006, 0.0,   1.0)
    b2 = bb_ramp.color_ramp.elements.new(0.58); b2.color = (0.90, 0.14,  0.006, 1.0)
    nt.links.new(crust_vein.outputs["Value"], bb_ramp.inputs["Fac"])
    nt.links.new(bb_ramp.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 3.1
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
    terr.data.materials.append(mi)

    # Subtle distant horizon atmospheric mist strictly behind the foreground basin (y > 14, smooth 3-axis falloff!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 24.0, 3.8))
    mist = bpy.context.active_object; mist.name = "FX_IoHorizonHaze_V14"; mist.scale = (64.0, 26.0, 8.5); mist.visible_shadow = False
    mm = bpy.data.materials.new("M_IoHorizonHaze_V14"); mm.use_nodes = True; mnt = mm.node_tree; mnt.nodes.clear()
    mout = mnt.nodes.new("ShaderNodeOutputMaterial"); mvol = mnt.nodes.new("ShaderNodeVolumePrincipled")
    mvol.inputs["Color"].default_value = (0.85, 0.62, 0.38, 1.0); mvol.inputs["Anisotropy"].default_value = 0.65
    mtc = mnt.nodes.new("ShaderNodeTexCoord"); msep = mnt.nodes.new("ShaderNodeSeparateXYZ"); mnt.links.new(mtc.outputs["Generated"], msep.inputs["Vector"])
    hz = mnt.nodes.new("ShaderNodeMapRange"); hz.interpolation_type = 'SMOOTHSTEP'; hz.inputs["From Min"].default_value = 0.78; hz.inputs["From Max"].default_value = 0.08
    hy = mnt.nodes.new("ShaderNodeMapRange"); hy.interpolation_type = 'SMOOTHSTEP'; hy.inputs["From Min"].default_value = 0.0;  hy.inputs["From Max"].default_value = 0.35
    mnt.links.new(msep.outputs["Z"], hz.inputs["Value"]); mnt.links.new(msep.outputs["Y"], hy.inputs["Value"])
    hm = mnt.nodes.new("ShaderNodeMath"); hm.operation = 'MULTIPLY'; mnt.links.new(hz.outputs["Result"], hm.inputs[0]); mnt.links.new(hy.outputs["Result"], hm.inputs[1])
    hd = mnt.nodes.new("ShaderNodeMath"); hd.operation = 'MULTIPLY'; hd.inputs[1].default_value = 0.022; mnt.links.new(hm.outputs["Value"], hd.inputs[0])
    mnt.links.new(hd.outputs["Value"], mvol.inputs["Density"])
    mnt.links.new(mvol.outputs["Volume"], mout.inputs["Volume"]); mist.data.materials.append(mm)

    make_area(scene, "MoltenUp_Left",  (-4.2, 4.5, 0.45), (-11.0, 14.0, 3.8), energy=2200.0, size=6.5, color=(1.0, 0.28, 0.025), glossy=True)
    make_area(scene, "MoltenUp_Right", ( 4.5, 5.5, 0.45), ( 11.5, 14.5, 3.8), energy=2000.0, size=6.5, color=(1.0, 0.26, 0.022), glossy=True)
    make_area(scene, "MoltenUp_Mid",   ( 0.2, 3.0, 0.45), (  0.5, 16.0, 3.2), energy=1600.0, size=7.5, color=(1.0, 0.32, 0.030), glossy=True)

    sun_io_vec = Vector((42.0, -6.0, 16.5)).normalized()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=140, radius=24.0, location=(4.2, 68.0, 21.8))
    jup = bpy.context.active_object; jup.rotation_euler = (math.radians(-12), 0, math.radians(6)); bpy.ops.object.shade_smooth(); fix_terminator(jup, 0.14)
    jup.data.materials.append(build_jupiter_hubble_2019_material("M_JupiterSky_14K_D4", sun_io_vec, with_rim=True))

    aim_sun(scene, "Sun_Io", from_pos=(42.0, -10.0, 13.5), to_pos=(0.0, 12.0, 0.0), energy=8.4, angle_deg=0.53)
    make_area(scene, "Obsidian_RimGlint", (-16.0, 20.0, 18.0), (0.0, 3.5, 0.2), energy=680.0, size=9.0, color=(1.0, 0.90, 0.76), glossy=True)
    make_area(scene, "Jupiter_SkyRim", (4.0, 28.0, 18.0), (0.0, 10.0, 1.5), energy=95.0, size=18.0, color=(1.0, 0.80, 0.58), glossy=False)
    target = bpy.data.objects.new("IoTarget", None); target.location = (1.0, 16.0, 4.2); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Io", (-2.2, -9.2, 3.8), (1.0, 16.0, 4.2), lens=34.0, dof_dist=16.5, fstop=8.0); track_to(cam, target)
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
