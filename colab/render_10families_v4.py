import os, sys, subprocess, re, json
import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
MODE = sys.argv[1] if len(sys.argv) > 1 else "stills_all"
WORK = "/content/blender_work"
ASSETS = f"{WORK}/assets"
BLENDER_BIN = "/content/blender-4.3.2-linux-x64/blender"
OUT_ROOT = os.environ.get("DC_OUT_ROOT", "/content/v10_local_out")
OUT_STILLS = f"{OUT_ROOT}/stills"
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(OUT_STILLS, exist_ok=True)

# 1. Pull ALL verified HTTP-200 official NASA GLBs + UNCOMPRESSED NASA Hubble WFC3 Jupiter + TRUE 8K Earth maps!
downloads = [
    ("lroc_color_8k.tif",       "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_8k.tif"),
    ("ldem_16_uint.tif",        "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/ldem_16_uint.tif"),
    ("ldem_85s_20m.jp2",        "https://pds-geosciences.wustl.edu/lro/lro-l-lola-3-rdr-v1/lrolol_1xxx/data/lola_gdr/polar/jp2/ldem_85s_20m.jp2"),
    ("nasa_lro.glb",            "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Lunar%20Reconnaissance%20Orbiter%20(A)/Lunar%20Reconnaissance%20Orbiter%20(A).glb"),
    ("voyager.glb",             "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Voyager%20Probe%20(A)/Voyager%20Probe%20(A).glb"),
    ("jwst.glb",                "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/James%20Webb%20Space%20Telescope%20(A)/James%20Webb%20Space%20Telescope%20(A).glb"),
    ("europa_color_4k.jpg",     "https://raw.githubusercontent.com/goldisgold1/yt-animation-factory/niche/dizzy-cosmos/studio/public/spacerace_assets/textures/europa_color_4k.jpg"),
    ("hubble_jupiter_2015a.tif","https://svs.gsfc.nasa.gov/vis/a010000/a012000/a012021/Hubble_Jupiter_color_global_map_2015a.tif"),
    ("earth_8k_day.jpg",        "https://www.solarsystemscope.com/textures/download/8k_earth_daymap.jpg"),
    ("earth_8k_clouds.jpg",     "https://www.solarsystemscope.com/textures/download/8k_earth_clouds.jpg"),
    ("earth_8k_night.jpg",      "https://www.solarsystemscope.com/textures/download/8k_earth_nightmap.jpg"),
    ("earth_8k_spec.tif",       "https://www.solarsystemscope.com/textures/download/8k_earth_specular_map.tif"),
]
for fn, url in downloads:
    dst = f"{ASSETS}/{fn}"
    if not os.path.exists(dst) or os.path.getsize(dst) < 80000:
        print(f">>> Pulling verified NASA/8K asset {fn} ...")
        subprocess.run(["curl", "-s", "-L", "-A", "Mozilla/5.0", "-o", dst, url], check=True)
        print(f"    Saved {fn}: {os.path.getsize(dst):,} bytes")

# 2. Clean & sharpen UNCOMPRESSED NASA Hubble WFC3 Jupiter map (edge-fill 5% polar black padding bars + optical unsharp mask!)
jup_clean = f"{ASSETS}/hubble_jupiter_clean.png"
if not os.path.exists(jup_clean):
    print(">>> Preparing razor-sharp NASA Hubble WFC3 Jupiter cylindrical map ...")
    im_j = Image.open(f"{ASSETS}/hubble_jupiter_2015a.tif").convert("RGB")
    arr = np.array(im_j)
    row_mean = arr.mean(axis=(1, 2))
    valid_rows = np.where(row_mean > 8.0)[0]
    if len(valid_rows) > 10:
        top_r, bot_r = int(valid_rows[0]) + 2, int(valid_rows[-1]) - 2
        arr[:top_r, :, :] = arr[top_r:top_r+1, :, :]
        arr[bot_r:, :, :] = arr[bot_r-1:bot_r, :, :]
    im_clean = Image.fromarray(arr).filter(ImageFilter.UnsharpMask(radius=1.6, percent=140, threshold=2))
    im_clean.save(jup_clean)
    print(f"    Saved {jup_clean}: {im_clean.size}")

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

bpy_path = f"{WORK}/blender_10families_v10.py"
bpy_src = r'''
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, noise as mnoise

ASSETS = "/content/blender_work/assets"
OUT_ROOT = os.environ.get("DC_OUT_ROOT", "/content/v10_local_out")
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

def add_cinema_compositor(scene, glare_thresh=1.15, glare_mix=-0.76, glare_size=7, dispersion=0.0018):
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

def setup_cycles_gpu(samples=128, res_x=1920, res_y=1080, motion_blur=True, glare_thresh=1.15, glare_mix=-0.76):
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
    scene.cycles.max_bounces = 8
    scene.cycles.transparent_max_bounces = 14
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

def add_starfield_world(scene, density=520.0, strength=0.65):
    wn = scene.world.node_tree
    bg = wn.nodes.get("Background")
    tc = wn.nodes.new("ShaderNodeTexCoord")
    # Physically-calibrated 1-2px pinpoint multi-magnitude starfield (visible at 1080p, ZERO blurry blobs!)
    s_main = max(95.0, min(160.0, density * 0.25))
    v1 = wn.nodes.new("ShaderNodeTexVoronoi"); v1.inputs["Scale"].default_value = s_main
    v2 = wn.nodes.new("ShaderNodeTexVoronoi"); v2.inputs["Scale"].default_value = s_main * 1.9
    wn.links.new(tc.outputs["Generated"], v1.inputs["Vector"])
    wn.links.new(tc.outputs["Generated"], v2.inputs["Vector"])
    c1 = wn.nodes.new("ShaderNodeValToRGB")
    c1.color_ramp.elements[0].position = 0.0;   c1.color_ramp.elements[0].color = (1.0, 0.98, 0.94, 1)
    c1.color_ramp.elements[1].position = 0.048; c1.color_ramp.elements[1].color = (0, 0, 0, 1)
    c2 = wn.nodes.new("ShaderNodeValToRGB")
    c2.color_ramp.elements[0].position = 0.0;   c2.color_ramp.elements[0].color = (0.48, 0.62, 0.84, 1)
    c2.color_ramp.elements[1].position = 0.040; c2.color_ramp.elements[1].color = (0, 0, 0, 1)
    wn.links.new(v1.outputs["Distance"], c1.inputs["Fac"])
    wn.links.new(v2.outputs["Distance"], c2.inputs["Fac"])
    mx = wn.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.inputs["Factor"].default_value = 1.0
    wn.links.new(c1.outputs["Color"], mx.inputs[6]); wn.links.new(c2.outputs["Color"], mx.inputs[7])
    wn.links.new(mx.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength * 2.8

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
    cd.clip_start = 0.05; cd.clip_end = 2400.0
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
    # 1. HIGH-FREQUENCY MULTI-SCALE CRINKLED GOLD KAPTON MLI (replaces hammered brass!)
    m_kapton = bpy.data.materials.new("M_NASA_GoldKapton_MLI_V10")
    m_kapton.use_nodes = True
    kt = m_kapton.node_tree; kb = kt.nodes.get("Principled BSDF")
    kb.inputs["Base Color"].default_value = (0.88, 0.60, 0.11, 1.0)
    kb.inputs["Metallic"].default_value = 0.96; kb.inputs["Roughness"].default_value = 0.19
    kg = kt.nodes.new("ShaderNodeNewGeometry")
    kv1 = kt.nodes.new("ShaderNodeTexVoronoi"); kv1.feature = 'DISTANCE_TO_EDGE'; kv1.inputs["Scale"].default_value = 65.0
    kv2 = kt.nodes.new("ShaderNodeTexVoronoi"); kv2.inputs["Scale"].default_value = 155.0
    kn  = kt.nodes.new("ShaderNodeTexNoise");   kn.inputs["Scale"].default_value = 85.0; kn.inputs["Detail"].default_value = 12.0; kn.inputs["Roughness"].default_value = 0.72
    for nd in (kv1, kv2, kn): kt.links.new(kg.outputs["Position"], nd.inputs["Vector"])
    km1 = kt.nodes.new("ShaderNodeMath"); km1.operation = 'MULTIPLY_ADD'; km1.inputs[1].default_value = 0.45
    kt.links.new(kv1.outputs["Distance"], km1.inputs[0]); kt.links.new(kv2.outputs["Distance"], km1.inputs[2])
    km2 = kt.nodes.new("ShaderNodeMath"); km2.operation = 'MULTIPLY_ADD'; km2.inputs[1].default_value = 0.35
    kt.links.new(kn.outputs["Fac"], km2.inputs[0]); kt.links.new(km1.outputs["Value"], km2.inputs[2])
    kbp = kt.nodes.new("ShaderNodeBump"); kbp.inputs["Strength"].default_value = 0.32; kbp.inputs["Distance"].default_value = 0.008
    kt.links.new(km2.outputs["Value"], kbp.inputs["Height"]); kt.links.new(kbp.outputs["Normal"], kb.inputs["Normal"])

    # 2. SLEEK DARK-SILICON PHOTOVOLTAIC CELL MATRIX (refined brushed silver busbars, NOT harsh white lines!)
    m_solar = bpy.data.materials.new("M_NASA_SolarCellArray_V10")
    m_solar.use_nodes = True
    st = m_solar.node_tree; sb = st.nodes.get("Principled BSDF")
    sb.inputs["Metallic"].default_value = 0.56; sb.inputs["Roughness"].default_value = 0.14
    sb.inputs["Coat Weight"].default_value = 0.92; sb.inputs["Coat Roughness"].default_value = 0.05
    sg = st.nodes.new("ShaderNodeTexCoord")
    sep = st.nodes.new("ShaderNodeSeparateXYZ"); st.links.new(sg.outputs["Generated"], sep.inputs["Vector"])
    b_xy = st.nodes.new("ShaderNodeTexBrick"); b_xy.offset = 0.0
    b_xy.inputs["Color1"].default_value = (0.005, 0.018, 0.068, 1.0)
    b_xy.inputs["Color2"].default_value = (0.010, 0.032, 0.115, 1.0)
    b_xy.inputs["Mortar"].default_value = (0.32,  0.40,  0.54,  1.0)  # sleek subdued titanium-silver gridlines!
    b_xy.inputs["Scale"].default_value = 18.0; b_xy.inputs["Mortar Size"].default_value = 0.018
    b_xy.inputs["Brick Width"].default_value = 0.55; b_xy.inputs["Row Height"].default_value = 0.25
    st.links.new(sg.outputs["Generated"], b_xy.inputs["Vector"])
    xz_v = st.nodes.new("ShaderNodeCombineXYZ")
    st.links.new(sep.outputs["X"], xz_v.inputs["X"]); st.links.new(sep.outputs["Z"], xz_v.inputs["Y"])
    b_xz = st.nodes.new("ShaderNodeTexBrick"); b_xz.offset = 0.0
    b_xz.inputs["Color1"].default_value = (0.005, 0.018, 0.068, 1.0)
    b_xz.inputs["Color2"].default_value = (0.010, 0.032, 0.115, 1.0)
    b_xz.inputs["Mortar"].default_value = (0.32,  0.40,  0.54,  1.0)
    b_xz.inputs["Scale"].default_value = 10.0; b_xz.inputs["Mortar Size"].default_value = 0.018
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
    sbp = st.nodes.new("ShaderNodeBump"); sbp.inputs["Strength"].default_value = 0.16; sbp.inputs["Distance"].default_value = 0.004
    st.links.new(fmix.outputs[0], sbp.inputs["Height"]); st.links.new(sbp.outputs["Normal"], sb.inputs["Normal"])

    # 3. Brushed Aerospace Titanium Alloy
    m_metal = bpy.data.materials.new("M_NASA_TitaniumAlloy_V10")
    m_metal.use_nodes = True
    mb = m_metal.node_tree.nodes.get("Principled BSDF")
    mb.inputs["Base Color"].default_value = (0.72, 0.75, 0.80, 1.0)
    mb.inputs["Metallic"].default_value = 0.88; mb.inputs["Roughness"].default_value = 0.22

    # 4. METALLIC SILVER-ROSE 5-LAYER KAPTON JWST SUNSHIELD (rich metallic contrast, NEVER blown-out white!)
    m_sunshield = bpy.data.materials.new("M_JWST_TautKapton_V10c")
    m_sunshield.use_nodes = True
    sht = m_sunshield.node_tree; shb = sht.nodes.get("Principled BSDF")
    shb.inputs["Base Color"].default_value = (0.36, 0.30, 0.40, 1.0)  # deep silicon-doped silver-violet Kapton!
    shb.inputs["Metallic"].default_value = 0.94; shb.inputs["Roughness"].default_value = 0.24
    shb.inputs["Anisotropic"].default_value = 0.55
    shg = sht.nodes.new("ShaderNodeNewGeometry")
    shw = sht.nodes.new("ShaderNodeTexWave"); shw.wave_type = 'BANDS'; shw.bands_direction = 'DIAGONAL'
    shw.inputs["Scale"].default_value = 16.0; shw.inputs["Distortion"].default_value = 1.1; shw.inputs["Detail"].default_value = 6.0
    sht.links.new(shg.outputs["Position"], shw.inputs["Vector"])
    shn = sht.nodes.new("ShaderNodeTexNoise"); shn.inputs["Scale"].default_value = 34.0; shn.inputs["Detail"].default_value = 10.0; shn.inputs["Roughness"].default_value = 0.65
    sht.links.new(shg.outputs["Position"], shn.inputs["Vector"])
    shm = sht.nodes.new("ShaderNodeMath"); shm.operation = 'MULTIPLY_ADD'; shm.inputs[1].default_value = 0.35
    sht.links.new(shw.outputs["Fac"], shm.inputs[0]); sht.links.new(shn.outputs["Fac"], shm.inputs[2])
    shbp = sht.nodes.new("ShaderNodeBump"); shbp.inputs["Strength"].default_value = 0.22; shbp.inputs["Distance"].default_value = 0.006
    sht.links.new(shm.outputs["Value"], shbp.inputs["Height"]); sht.links.new(shbp.outputs["Normal"], shb.inputs["Normal"])

    # 5. Blazing Polished Gold-Coated Beryllium JWST 18-Segment Primary Mirror
    m_mirror = bpy.data.materials.new("M_JWST_GoldMirror_V10")
    m_mirror.use_nodes = True
    mrb = m_mirror.node_tree.nodes.get("Principled BSDF")
    mrb.inputs["Base Color"].default_value = (1.0, 0.76, 0.14, 1.0)
    mrb.inputs["Metallic"].default_value = 1.0; mrb.inputs["Roughness"].default_value = 0.05
    return m_kapton, m_solar, m_metal, m_sunshield, m_mirror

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
        m_kapton, m_solar, m_metal, m_sunshield, m_mirror = build_aerospace_pbr_pack()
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
            if is_jwst:
                # Flatten smooth-shading pillow artifacts ONLY on huge flat tensioned shield membranes!
                if m_sz > max_mesh_sz * 0.45:
                    m.data.polygons.foreach_set("use_smooth", [False] * len(m.data.polygons))
                    m.data.update()
            for idx, slot in enumerate(m.material_slots):
                orig = slot.material
                cname = (orig.name.lower() if orig else "") + " " + m.name.lower()
                r, g, b = 0.5, 0.5, 0.5
                has_img_tex = False
                if orig and orig.use_nodes:
                    bs = orig.node_tree.nodes.get("Principled BSDF")
                    for nd in orig.node_tree.nodes:
                        if nd.type == 'TEX_IMAGE' and nd.image is not None:
                            has_img_tex = True
                    if bs:
                        c = bs.inputs["Base Color"].default_value
                        r, g, b = c[0], c[1], c[2]
                if is_jwst:
                    print(f"  [JWST_MAT] mesh={m.name} mat={orig.name if orig else None} sz={m_sz:.3f}/{max_mesh_sz:.3f} tex={has_img_tex} rgb=({r:.2f},{g:.2f},{b:.2f})")
                    if m_sz > max_mesh_sz * 0.45 or "shield" in cname or "kapton" in cname or "membrane" in cname or "layer" in cname:
                        m.data.materials[idx] = m_sunshield
                    elif ("mirror" in cname or "primary" in cname or "hex" in cname or "ote" in cname or "beryllium" in cname or "gold" in cname or "reflect" in cname or (r > b + 0.08 and g > b + 0.03)):
                        m.data.materials[idx] = m_mirror
                    elif has_img_tex and orig and orig.use_nodes:
                        # Preserve official NASA JWST baked gold-mirror / telemetry textures, boost Cycles metallic sheen!
                        bs = orig.node_tree.nodes.get("Principled BSDF")
                        if bs:
                            bs.inputs["Metallic"].default_value = max(0.85, bs.inputs["Metallic"].default_value)
                            bs.inputs["Roughness"].default_value = min(0.18, max(0.06, bs.inputs["Roughness"].default_value))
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
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()
    fix_terminator(obj, 0.16)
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

# PURE-EMISSION UNLIT NAVY TECHNICAL BLUEPRINT GRID (100% IMPOSSIBLE FOR OBJECTS TO CAST DROP SHADOWS ONTO IT!)
def make_pure_emission_grid(scene, loc=(0, 12.0, 0), rot=(math.radians(90), 0, 0), size=56.0, grid_scale=1.0, fade_max=13.5, line_emit=0.18, bg_col=(0.002, 0.005, 0.012)):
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
# V10 FAMILY 1 (A1): 16-BIT LOLA MOON TERMINATOR - ANGLED HORIZON + MULTI-SCALE EJECTA + BLOOM + STARS!
# ==============================================================================
def build_A1_moon_terminator(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 64, glare_thresh=1.05, glare_mix=-0.74)
    add_starfield_world(scene, density=580.0, strength=0.72)
    scene.cycles.feature_set = 'EXPERIMENTAL'; scene.cycles.dicing_rate = 1.0
    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=140, radius=2.6, location=(0,0,0))
    moon = bpy.context.active_object; moon.name = "SM_NASA_Moon_Cycles"; bpy.ops.object.shade_smooth()
    fix_terminator(moon, 0.12)
    sub = moon.modifiers.new("AdaptiveSub", 'SUBSURF'); sub.subdivision_type = 'CATMULL_CLARK'; sub.levels = 2; sub.render_levels = 3
    if hasattr(moon.cycles, "use_adaptive_subdivision"):
        moon.cycles.use_adaptive_subdivision = True; moon.cycles.dicing_rate = 1.0
    mat = bpy.data.materials.new("M_NASA_LRO_LOLA_Moon_V10"); mat.use_nodes = True; mat.cycles.displacement_method = 'BOTH'
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.95; bsdf.inputs["Specular IOR Level"].default_value = 0.08
    tex_col = nt.nodes.new("ShaderNodeTexImage"); img_col = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); img_col.colorspace_settings.name = 'sRGB'; tex_col.image = img_col
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Contrast"].default_value = 0.14
    nt.links.new(tex_col.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bsdf.inputs["Base Color"])
    tex_dem = nt.nodes.new("ShaderNodeTexImage"); img_dem = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); img_dem.colorspace_settings.name = 'Non-Color'; tex_dem.image = img_dem
    disp = nt.nodes.new("ShaderNodeDisplacement"); disp.inputs["Midlevel"].default_value = 0.5; disp.inputs["Scale"].default_value = 0.092
    nt.links.new(tex_dem.outputs["Color"], disp.inputs["Height"])
    # Multi-scale crater ejecta & regolith micro-relief modulated by macro noise (ZERO uniform procedural grit!)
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
    make_area(scene, "Earthshine_Rim", (8.5, -3.5, 2.5), (0, 0, 0), energy=6.5, size=8.0, color=(0.45, 0.72, 1.0), glossy=False)
    target = bpy.data.objects.new("CamTarget", None); scene.collection.objects.link(target)
    # Angled orbital curvature framing showing curved lunar limb arcing dramatically against deep pinpoint starfield!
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
# V10 FAMILY 2 (A2): 20M/PX SHACKLETON DEM - ZERO FACETED SHADOWS + 55 3D EJECTA BOULDERS + GLOWING LIDAR!
# ==============================================================================
def build_A2_shackleton_real_dem(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 64, glare_thresh=0.95, glare_mix=-0.70)
    scene.view_settings.exposure = 0.06
    random.seed(19)
    terr, z_min, z_max = build_real_dem_mesh(scene, "SM_Real_NASA_Shackleton_DEM", f"{ASSETS}/shackleton_real_dem_400.npy", size=54.0, height_scale=7.4)
    sub = terr.modifiers.new("SmoothDEM", 'SUBSURF'); sub.subdivision_type = 'CATMULL_CLARK'; sub.levels = 2; sub.render_levels = 2
    fix_terminator(terr, 0.22)  # eliminates 100% of upper-left blocky shadow-terminator facets!

    mat = bpy.data.materials.new("M_RealDEM_Shackleton_V10"); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.95; bsdf.inputs["Specular IOR Level"].default_value = 0.06
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    n_macro = nt.nodes.new("ShaderNodeTexNoise"); n_macro.inputs["Scale"].default_value = 0.65; n_macro.inputs["Detail"].default_value = 12.0; n_macro.inputs["Roughness"].default_value = 0.68
    n_micro = nt.nodes.new("ShaderNodeTexNoise"); n_micro.inputs["Scale"].default_value = 11.5; n_micro.inputs["Detail"].default_value = 14.0; n_micro.inputs["Roughness"].default_value = 0.76
    n_dust  = nt.nodes.new("ShaderNodeTexNoise"); n_dust.inputs["Scale"].default_value  = 46.0; n_dust.inputs["Detail"].default_value  = 8.0;  n_dust.inputs["Roughness"].default_value  = 0.72
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 3.2
    for nd in (n_macro, n_micro, n_dust, vor): nt.links.new(geom.outputs["Position"], nd.inputs["Vector"])
    albedo = nt.nodes.new("ShaderNodeValToRGB")
    albedo.color_ramp.elements[0].position = 0.20; albedo.color_ramp.elements[0].color = (0.075, 0.078, 0.085, 1.0)
    albedo.color_ramp.elements[1].position = 0.80; albedo.color_ramp.elements[1].color = (0.24,  0.245, 0.255, 1.0)
    nt.links.new(n_macro.outputs["Fac"], albedo.inputs["Fac"]); nt.links.new(albedo.outputs["Color"], bsdf.inputs["Base Color"])
    mh1 = nt.nodes.new("ShaderNodeMath"); mh1.operation = 'MULTIPLY_ADD'; mh1.inputs[1].default_value = 0.28
    nt.links.new(vor.outputs["Distance"], mh1.inputs[0]); nt.links.new(n_micro.outputs["Fac"], mh1.inputs[2])
    mh2 = nt.nodes.new("ShaderNodeMath"); mh2.operation = 'MULTIPLY_ADD'; mh2.inputs[1].default_value = 0.22
    nt.links.new(n_dust.outputs["Fac"], mh2.inputs[0]); nt.links.new(mh1.outputs["Value"], mh2.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.84; bump.inputs["Distance"].default_value = 0.14
    nt.links.new(mh2.outputs["Value"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # High-luminance glowing holographic LiDAR contours (blazing 2.6 emission -> catches Fog Glow + pops cleanly in B&W!)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
    mult = nt.nodes.new("ShaderNodeMath"); mult.operation = 'MULTIPLY'; mult.inputs[1].default_value = 2.6; nt.links.new(sep.outputs["Z"], mult.inputs[0])
    frac = nt.nodes.new("ShaderNodeMath"); frac.operation = 'FRACT'; nt.links.new(mult.outputs["Value"], frac.inputs[0])
    subh = nt.nodes.new("ShaderNodeMath"); subh.operation = 'SUBTRACT'; subh.inputs[1].default_value = 0.5; nt.links.new(frac.outputs["Value"], subh.inputs[0])
    absd = nt.nodes.new("ShaderNodeMath"); absd.operation = 'ABSOLUTE'; nt.links.new(subh.outputs["Value"], absd.inputs[0])
    lmask = nt.nodes.new("ShaderNodeMapRange"); lmask.interpolation_type = 'SMOOTHSTEP'; lmask.inputs["From Min"].default_value = 0.474; lmask.inputs["From Max"].default_value = 0.496
    nt.links.new(absd.outputs["Value"], lmask.inputs["Value"])
    pit_mask = nt.nodes.new("ShaderNodeMapRange"); pit_mask.interpolation_type = 'SMOOTHSTEP'
    pit_mask.inputs["From Min"].default_value = z_min + (z_max - z_min) * 0.48
    pit_mask.inputs["From Max"].default_value = z_min + (z_max - z_min) * 0.08
    nt.links.new(sep.outputs["Z"], pit_mask.inputs["Value"])
    xy_pos = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], xy_pos.inputs["X"]); nt.links.new(sep.outputs["Y"], xy_pos.inputs["Y"])
    rdist = nt.nodes.new("ShaderNodeVectorMath"); rdist.operation = 'DISTANCE'; rdist.inputs[1].default_value = (3.5, 6.5, 0.0)
    nt.links.new(xy_pos.outputs["Vector"], rdist.inputs[0])
    rmask = nt.nodes.new("ShaderNodeMapRange"); rmask.interpolation_type = 'SMOOTHSTEP'
    rmask.inputs["From Min"].default_value = 11.2; rmask.inputs["From Max"].default_value = 7.2
    nt.links.new(rdist.outputs["Value"], rmask.inputs["Value"])
    l_plus = nt.nodes.new("ShaderNodeMath"); l_plus.operation = 'MULTIPLY_ADD'; l_plus.inputs[1].default_value = 2.8; l_plus.inputs[2].default_value = 0.14
    nt.links.new(lmask.outputs["Result"], l_plus.inputs[0])
    em1 = nt.nodes.new("ShaderNodeMath"); em1.operation = 'MULTIPLY'
    nt.links.new(l_plus.outputs["Value"], em1.inputs[0]); nt.links.new(pit_mask.outputs["Result"], em1.inputs[1])
    emit = nt.nodes.new("ShaderNodeMath"); emit.operation = 'MULTIPLY'
    nt.links.new(em1.outputs["Value"], emit.inputs[0]); nt.links.new(rmask.outputs["Result"], emit.inputs[1])
    bsdf.inputs["Emission Color"].default_value = (0.24, 0.84, 1.0, 1.0)
    nt.links.new(emit.outputs["Value"], bsdf.inputs["Emission Strength"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    terr.data.materials.append(mat)

    # 45 Sharp Angular Fractured Lunar Ejecta Boulders with matching granular regolith shader (ZERO smooth play-doh pebbles!)
    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy"); ny, nx = dem.shape
    m_rock = bpy.data.materials.new("M_EjectaRock_V10b"); m_rock.use_nodes = True; rnt = m_rock.node_tree; rbs = rnt.nodes.get("Principled BSDF")
    rbs.inputs["Roughness"].default_value = 0.96; rbs.inputs["Specular IOR Level"].default_value = 0.06
    rgn = rnt.nodes.new("ShaderNodeNewGeometry")
    rn1 = rnt.nodes.new("ShaderNodeTexNoise"); rn1.inputs["Scale"].default_value = 9.5; rn1.inputs["Detail"].default_value = 14.0; rn1.inputs["Roughness"].default_value = 0.80
    rn2 = rnt.nodes.new("ShaderNodeTexVoronoi"); rn2.feature = 'DISTANCE_TO_EDGE'; rn2.inputs["Scale"].default_value = 7.0
    rnt.links.new(rgn.outputs["Position"], rn1.inputs["Vector"]); rnt.links.new(rgn.outputs["Position"], rn2.inputs["Vector"])
    rcr = rnt.nodes.new("ShaderNodeValToRGB")
    rcr.color_ramp.elements[0].position = 0.22; rcr.color_ramp.elements[0].color = (0.055, 0.058, 0.064, 1.0)
    rcr.color_ramp.elements[1].position = 0.80; rcr.color_ramp.elements[1].color = (0.19,  0.195, 0.205, 1.0)
    rnt.links.new(rn1.outputs["Fac"], rcr.inputs["Fac"]); rnt.links.new(rcr.outputs["Color"], rbs.inputs["Base Color"])
    rmh = rnt.nodes.new("ShaderNodeMath"); rmh.operation = 'MULTIPLY_ADD'; rmh.inputs[1].default_value = 0.45
    rnt.links.new(rn2.outputs["Distance"], rmh.inputs[0]); rnt.links.new(rn1.outputs["Fac"], rmh.inputs[2])
    rbp = rnt.nodes.new("ShaderNodeBump"); rbp.inputs["Strength"].default_value = 0.92; rbp.inputs["Distance"].default_value = 0.08
    rnt.links.new(rmh.outputs["Value"], rbp.inputs["Height"]); rnt.links.new(rbp.outputs["Normal"], rbs.inputs["Normal"])
    for idx_b in range(45):
        bx = random.uniform(-14.5, 14.5); by = random.uniform(-16.0, -1.5)
        if math.hypot(bx - 3.5, by - 6.5) < 9.5: continue
        u = (bx + 27.0) / 54.0; w = (by + 27.0) / 54.0
        ix = min(nx-1, max(0, int(round(u*(nx-1))))); iy = min(ny-1, max(0, int(round(w*(ny-1)))))
        bz = (float(dem[iy, ix]) - 0.5) * 7.4
        rr = random.uniform(0.10, 0.36)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rr, location=(bx, by, bz + rr * 0.14))
        rk = bpy.context.active_object
        rbm = bmesh.new(); rbm.from_mesh(rk.data); sv = Vector((idx_b*2.1, idx_b*1.3, idx_b*3.7))
        for rv in rbm.verts:
            f_ang = 0.62 + 0.55 * abs(mnoise.noise(rv.co * 4.5 + sv))
            rv.co.x *= f_ang; rv.co.y *= (0.75 + 0.45 * abs(mnoise.noise(rv.co * 3.8 + sv + Vector((3,1,2)))))
            rv.co.z *= (0.45 + 0.50 * mnoise.ridged_multi_fractal(rv.co * 3.2 + sv, 0.9, 2.0, 3, 1.0, 1.0))
        bmesh.ops.recalc_face_normals(rbm, faces=rbm.faces); rbm.to_mesh(rk.data); rbm.free()
        rk.data.polygons.foreach_set("use_smooth", [False] * len(rk.data.polygons)); rk.data.update()
        bv_r = rk.modifiers.new("RockBevel", 'BEVEL'); bv_r.width = rr * 0.06; bv_r.segments = 1
        rk.scale = (random.uniform(0.85, 1.55), random.uniform(0.85, 1.55), random.uniform(0.38, 0.72))
        rk.rotation_euler = (random.uniform(0, 0.4), random.uniform(0, 0.4), random.uniform(0, 6.28))
        rk.data.materials.append(m_rock)

    aim_sun(scene, "Sun_SouthPole_Graze", from_pos=(-34.0, -10.0, 8.2), to_pos=(1.0, 3.0, -1.0), energy=8.6, angle_deg=0.53)
    target = bpy.data.objects.new("CraterTarget", None); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Crater", (-3.5, -24.0, 16.5), (0.8, 3.2, -1.2), lens=36.0, dof_dist=25.0, fstop=4.5)
    track_to(cam, target)
    cam.location = (-5.0, -25.5, 17.5); cam.keyframe_insert("location", frame=1)
    cam.location = (-1.5, -16.5, 11.8); cam.keyframe_insert("location", frame=214); set_bezier(cam)
    target.location = (0.8, 3.2, -1.2); target.keyframe_insert("location", frame=1)
    target.location = (1.6, 5.2, -1.8); target.keyframe_insert("location", frame=214); set_bezier(target)
    render_shot(scene, "A2_cycles_shackleton_real_dem", hero_frame=105, f_start=1, f_end=214, mode=mode)

# ==============================================================================
# V10 FAMILY 3 (B1): NASA LRO .GLB - FINE CRINKLED KAPTON + SLEEK CELLS + SHALLOW DOF + BLOOM + STARS!
# ==============================================================================
def build_B1_nasa_lro_flyby(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.10, glare_mix=-0.72)
    add_starfield_world(scene, density=560.0, strength=0.72)
    scene.cycles.feature_set = 'EXPERIMENTAL'; scene.cycles.dicing_rate = 1.0
    bpy.ops.mesh.primitive_uv_sphere_add(segments=200, ring_count=128, radius=18.0, location=(0, 7.5, -19.8))
    moon = bpy.context.active_object; moon.name = "SM_LunarLimb_8K"; bpy.ops.object.shade_smooth(); fix_terminator(moon, 0.12)
    sub = moon.modifiers.new("SubMoon", 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    m_moon = bpy.data.materials.new("M_MoonLimb_V10"); m_moon.use_nodes = True; m_moon.cycles.displacement_method = 'BOTH'
    nt = m_moon.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.96; bsdf.inputs["Specular IOR Level"].default_value = 0.05
    tc = nt.nodes.new("ShaderNodeTexImage"); tc.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif")
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.12; hs.inputs["Value"].default_value = 0.84
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Bright"].default_value = -0.02; bc.inputs["Contrast"].default_value = 0.22
    nt.links.new(tc.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bsdf.inputs["Base Color"])
    td = nt.nodes.new("ShaderNodeTexImage"); img_d = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); img_d.colorspace_settings.name = 'Non-Color'; td.image = img_d
    disp = nt.nodes.new("ShaderNodeDisplacement"); disp.inputs["Midlevel"].default_value = 0.5; disp.inputs["Scale"].default_value = 0.34
    nt.links.new(td.outputs["Color"], disp.inputs["Height"])
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    nm = nt.nodes.new("ShaderNodeTexNoise"); nm.inputs["Scale"].default_value = 48.0; nm.inputs["Detail"].default_value = 14.0; nm.inputs["Roughness"].default_value = 0.76
    nt.links.new(gn.outputs["Position"], nm.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.65; bp.inputs["Distance"].default_value = 0.08
    nt.links.new(nm.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"]); nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
    moon.data.materials.append(m_moon)

    lro_root = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 2.6, "LRO", upgrade_pbr=True)
    aim_sun(scene, "Sun_Space", from_pos=(-18.0, -5.5, 4.2), to_pos=(0, 0, -2.0), energy=8.0, angle_deg=0.53)
    make_area(scene, "Earthshine_Rim", (5.5, 2.8, 2.8), (0, 0, 0.4), energy=48.0, size=4.5, color=(0.56, 0.78, 1.0))
    make_area(scene, "Lunar_Albedo_Bounce", (0.5, -1.5, -2.2), (0, 0, 0.5), energy=62.0, size=6.0, color=(0.82, 0.84, 0.88))
    target = bpy.data.objects.new("LRO_Target", None); scene.collection.objects.link(target)
    # Shallow optical cinema DoF (f/2.8 focused tightly on LRO) with clean full-wing unclipped framing over lunar limb!
    cam = make_cam(scene, "Cam_LRO", (0.85, -6.35, 1.35), (0, 0, 0.15), lens=50.0, dof_dist=6.45, fstop=2.8); track_to(cam, target)
    lro_root.location = (-1.4, 0.4, 0.72); lro_root.keyframe_insert("location", frame=1)
    lro_root.location = (1.1, -0.3, 0.28); lro_root.keyframe_insert("location", frame=168)
    lro_root.rotation_euler = (math.radians(16), math.radians(-18), math.radians(28)); lro_root.keyframe_insert("rotation_euler", frame=1)
    lro_root.rotation_euler = (math.radians(24), math.radians(-8),  math.radians(52)); lro_root.keyframe_insert("rotation_euler", frame=168); set_bezier(lro_root)
    target.location = (-0.8, 0.2, 0.40); target.keyframe_insert("location", frame=1)
    target.location = (0.6, -0.1, 0.12); target.keyframe_insert("location", frame=168); set_bezier(target)
    render_shot(scene, "B1_cycles_nasa_lro_flyby", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V10 FAMILY 4 (B2): UNCOMPRESSED NASA HUBBLE WFC3 JUPITER GRS + COLOSSAL-SCALE EUROPA + RAYLEIGH LIMB + BLOOM!
# ==============================================================================
def build_B2_jupiter_system(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.05, glare_mix=-0.70)
    add_starfield_world(scene, density=560.0, strength=0.80)
    sun_dir = Vector((26.0, 9.5, 4.2)).normalized()

    # REAL UNCOMPRESSED NASA HUBBLE WFC3 JUPITER MAP (razor-sharp storm eddies + unclipped fiery crimson GRS + Rayleigh blue limb!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=150, radius=7.6, location=(-2.0, 5.5, 2.25))
    jup = bpy.context.active_object; jup.name = "Jupiter_HubbleWFC3"; bpy.ops.object.shade_smooth(); fix_terminator(jup, 0.14)
    mj = bpy.data.materials.new("M_Jupiter_Hubble_V10"); mj.use_nodes = True; nt = mj.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.82; bs.inputs["Specular IOR Level"].default_value = 0.06
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(f"{ASSETS}/hubble_jupiter_clean.png")
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.38; hs.inputs["Value"].default_value = 0.88
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Bright"].default_value = -0.04; bc.inputs["Contrast"].default_value = 0.26
    nt.links.new(ti.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bs.inputs["Base Color"])
    # Subtle 3D cloud-top elevation relief catching raking solar terminator light!
    bpj = nt.nodes.new("ShaderNodeBump"); bpj.inputs["Strength"].default_value = 0.24; bpj.inputs["Distance"].default_value = 0.025
    nt.links.new(ti.outputs["Color"], bpj.inputs["Height"]); nt.links.new(bpj.outputs["Normal"], bs.inputs["Normal"])
    # Crisp sunlit Rayleigh sapphire-white atmospheric limb glow (blooms optically via Compositor Fog Glow!)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.28
    lcr = nt.nodes.new("ShaderNodeValToRGB")
    lcr.color_ramp.elements[0].position = 0.50; lcr.color_ramp.elements[0].color = (0,0,0,1)
    lcr.color_ramp.elements[1].position = 0.99; lcr.color_ramp.elements[1].color = (0.45, 0.72, 1.0, 1)
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    dt = nt.nodes.new("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = tuple(sun_dir)
    nt.links.new(gn.outputs["Normal"], dt.inputs[0])
    dm = nt.nodes.new("ShaderNodeMapRange"); dm.inputs["From Min"].default_value = 0.0; dm.inputs["From Max"].default_value = 0.52; dm.inputs["To Min"].default_value = 0.0; dm.inputs["To Max"].default_value = 2.4
    nt.links.new(dt.outputs["Value"], dm.inputs["Value"])
    nt.links.new(lw.outputs["Facing"], lcr.inputs["Fac"])
    nt.links.new(lcr.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(dm.outputs["Result"], bs.inputs["Emission Strength"])
    jup.data.materials.append(mj)

    # SMALLER COLOSSAL-SCALE EUROPA (radius=0.68 matching Row 1 monumentality!) + sharp ice lineae + warm Jupiter-shine!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=0.68, location=(0.25, -5.8, -1.05))
    eur = bpy.context.active_object; eur.name = "Europa_Hero"; bpy.ops.object.shade_smooth(); eur.visible_shadow = False; fix_terminator(eur, 0.14)
    me = bpy.data.materials.new("M_Europa_V10"); me.use_nodes = True; ent = me.node_tree; ebs = ent.nodes.get("Principled BSDF")
    ebs.inputs["Specular IOR Level"].default_value = 0.18
    eti = ent.nodes.new("ShaderNodeTexImage"); eti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg")
    ehs = ent.nodes.new("ShaderNodeHueSaturation"); ehs.inputs["Saturation"].default_value = 1.15; ehs.inputs["Value"].default_value = 0.88
    ebc = ent.nodes.new("ShaderNodeBrightContrast"); ebc.inputs["Contrast"].default_value = 0.24
    ent.links.new(eti.outputs["Color"], ehs.inputs["Color"]); ent.links.new(ehs.outputs["Color"], ebc.inputs["Color"]); ent.links.new(ebc.outputs["Color"], ebs.inputs["Base Color"])
    erm = ent.nodes.new("ShaderNodeMapRange"); erm.inputs["From Min"].default_value = 0.25; erm.inputs["From Max"].default_value = 0.85
    erm.inputs["To Min"].default_value = 0.78; erm.inputs["To Max"].default_value = 0.42
    ent.links.new(eti.outputs["Color"], erm.inputs["Value"]); ent.links.new(erm.outputs["Result"], ebs.inputs["Roughness"])
    egn = ent.nodes.new("ShaderNodeNewGeometry"); ens = ent.nodes.new("ShaderNodeTexNoise"); ens.inputs["Scale"].default_value = 38.0; ens.inputs["Detail"].default_value = 10.0
    ent.links.new(egn.outputs["Position"], ens.inputs["Vector"])
    eh = ent.nodes.new("ShaderNodeMath"); eh.operation = 'MULTIPLY_ADD'; eh.inputs[1].default_value = 0.22
    ent.links.new(ens.outputs["Fac"], eh.inputs[0]); ent.links.new(eti.outputs["Color"], eh.inputs[2])
    ebp = ent.nodes.new("ShaderNodeBump"); ebp.inputs["Strength"].default_value = 0.68; ebp.inputs["Distance"].default_value = 0.024
    ent.links.new(eh.outputs["Value"], ebp.inputs["Height"]); ent.links.new(ebp.outputs["Normal"], ebs.inputs["Normal"])
    eur.data.materials.append(me)

    aim_sun(scene, "Sun_Jupiter", from_pos=(26.0, 9.5, 4.2), to_pos=(-1.0, 2.0, 0.0), energy=8.6, angle_deg=0.5)
    # Warm rich orange-amber Jupiter-shine illuminating Europa's dark hemisphere!
    make_area(scene, "Jupiter_Shine_Bounce", (-2.2, 0.2, 0.6), (0.25, -5.8, -1.05), energy=130.0, size=7.5, color=(1.0, 0.72, 0.44), glossy=False)

    cam = make_cam(scene, "Cam_Jup", (0.4, -26.5, 0.25), (0.15, 1.0, -0.05), lens=85.0)
    cam.location = (0.4, -26.5, 0.25); cam.keyframe_insert("location", frame=1)
    cam.location = (0.9, -23.8, 0.10); cam.keyframe_insert("location", frame=168); set_bezier(cam)

    # Exact pixel-calibrated Hubble 2015a GRS angle (u=0.65 -> rot_z=-96 deg at hero frame 84!) dead-center above Europa!
    jup.rotation_euler = (math.radians(-16), 0, math.radians(-103)); jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (math.radians(-16), 0, math.radians(-89));  jup.keyframe_insert("rotation_euler", frame=168); set_bezier(jup)
    eur.rotation_euler = (0, 0, math.radians(-65)); eur.keyframe_insert("rotation_euler", frame=1)
    eur.rotation_euler = (0, 0, math.radians(-37)); eur.keyframe_insert("rotation_euler", frame=168); set_bezier(eur)
    render_shot(scene, "B2_cycles_jupiter_moons", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V10 FAMILY 5 (C1): SOLID BEVELED GEOLOGICAL EUROPA CUTAWAY + CONVECTIVE METALLIC CORE ON UNLIT NAVY GRID!
# Directly matches & beats competitor 02_3D_cutaway_on_navy_grid_04.png (Row 2!)
# ==============================================================================
def build_C1_europa_cutaway(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.15, glare_mix=-0.76)
    make_pure_emission_grid(scene, loc=(0.0, 12.0, -0.4), rot=(math.radians(90), 0, 0), size=56.0, grid_scale=0.95, fade_max=15.0, line_emit=0.14, bg_col=(0.002, 0.006, 0.015))

    def make_geo_cut_mat(name, col1, col2, col3, rough, bump_str, n_scale, vor_scale, coat=0.0, spec=0.22):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = rough; bs.inputs["Specular IOR Level"].default_value = spec
        if coat > 0: bs.inputs["Coat Weight"].default_value = coat; bs.inputs["Coat Roughness"].default_value = 0.08
        gn = nt.nodes.new("ShaderNodeNewGeometry")
        ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = n_scale; ns.inputs["Detail"].default_value = 15.0; ns.inputs["Roughness"].default_value = 0.80
        vr = nt.nodes.new("ShaderNodeTexVoronoi"); vr.feature = 'DISTANCE_TO_EDGE'; vr.inputs["Scale"].default_value = vor_scale
        nt.links.new(gn.outputs["Position"], ns.inputs["Vector"]); nt.links.new(gn.outputs["Position"], vr.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.18; cr.color_ramp.elements[0].color = (*col1, 1.0)
        cr.color_ramp.elements[1].position = 0.82; cr.color_ramp.elements[1].color = (*col3, 1.0)
        em_m = cr.color_ramp.elements.new(0.50); em_m.color = (*col2, 1.0)
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
        mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.45
        nt.links.new(vr.outputs["Distance"], mh.inputs[0]); nt.links.new(ns.outputs["Fac"], mh.inputs[2])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.06
        nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        return m

    m_ice_ext = bpy.data.materials.new("M_Europa_Ext4K_V10"); m_ice_ext.use_nodes = True; nt = m_ice_ext.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.44; bs.inputs["Specular IOR Level"].default_value = 0.24
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg")
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Contrast"].default_value = 0.20
    nt.links.new(ti.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.55; bp.inputs["Distance"].default_value = 0.025
    nt.links.new(ti.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # Frosted crystalline ice crust (translucent glint, NOT Styrofoam), DEEP ABYSSAL NAVY ocean (#031228, NOT cyan cardboard!), granular volcanic basalt mantle!
    m_ice_cut = make_geo_cut_mat("M_Cut_IceCrust_V10", (0.46, 0.58, 0.72), (0.72, 0.80, 0.88), (0.90, 0.94, 0.98), 0.24, 0.82, 22.0, 16.0, coat=0.75, spec=0.45)
    m_ocean   = make_geo_cut_mat("M_Cut_AbyssOcean_V10",(0.004, 0.022, 0.075),(0.012, 0.068, 0.19),(0.032, 0.16, 0.38), 0.10, 0.36, 12.0, 8.0, coat=0.95, spec=0.65)
    m_mantle  = make_geo_cut_mat("M_Cut_BasaltMantle_V10",(0.022, 0.020, 0.024),(0.065, 0.056, 0.048),(0.16, 0.11, 0.075), 0.86, 0.98, 18.0, 14.0)

    # HIGH-SUBDIV SHADED METALLIC GOLD-IRON CONVECTIVE CORE ORB (gleaming sunlit specular + warm convective veins!)
    m_core = bpy.data.materials.new("M_ConvectiveIronCore_V10"); m_core.use_nodes = True; cnt = m_core.node_tree; cbs = cnt.nodes.get("Principled BSDF")
    cbs.inputs["Metallic"].default_value = 0.88; cbs.inputs["Roughness"].default_value = 0.24
    cgn = cnt.nodes.new("ShaderNodeNewGeometry")
    cn1 = cnt.nodes.new("ShaderNodeTexNoise"); cn1.inputs["Scale"].default_value = 7.5; cn1.inputs["Detail"].default_value = 14.0; cn1.inputs["Roughness"].default_value = 0.72
    cn2 = cnt.nodes.new("ShaderNodeTexNoise"); cn2.inputs["Scale"].default_value = 24.0; cn2.inputs["Detail"].default_value = 10.0
    cnt.links.new(cgn.outputs["Position"], cn1.inputs["Vector"]); cnt.links.new(cgn.outputs["Position"], cn2.inputs["Vector"])
    ccol = cnt.nodes.new("ShaderNodeValToRGB")
    ccol.color_ramp.elements[0].position = 0.24; ccol.color_ramp.elements[0].color = (0.16, 0.08, 0.025, 1.0)
    ccol.color_ramp.elements[1].position = 0.78; ccol.color_ramp.elements[1].color = (1.0,  0.76, 0.32,  1.0)
    cnt.links.new(cn1.outputs["Fac"], ccol.inputs["Fac"]); cnt.links.new(ccol.outputs["Color"], cbs.inputs["Base Color"])
    # Fine convective warm thermal seams glowing subtly from inside iron-nickel core
    cem = cnt.nodes.new("ShaderNodeValToRGB")
    cem.color_ramp.elements[0].position = 0.56; cem.color_ramp.elements[0].color = (0,0,0,1)
    cem.color_ramp.elements[1].position = 0.84; cem.color_ramp.elements[1].color = (1.0, 0.55, 0.14, 1.0)
    cnt.links.new(cn1.outputs["Fac"], cem.inputs["Fac"]); cnt.links.new(cem.outputs["Color"], cbs.inputs["Emission Color"])
    cbs.inputs["Emission Strength"].default_value = 1.65
    cbp = cnt.nodes.new("ShaderNodeBump"); cbp.inputs["Strength"].default_value = 0.75; cbp.inputs["Distance"].default_value = 0.025
    cnt.links.new(cn2.outputs["Fac"], cbp.inputs["Height"]); cnt.links.new(cbp.outputs["Normal"], cbs.inputs["Normal"])

    # Clean flush 90-deg cutaway (ZERO protruding shelf lip!) + Bevel edges for crisp specular catchlights!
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
        bv = ob.modifiers.new("EdgeBevel", 'BEVEL'); bv.width = 0.016; bv.segments = 2; bv.limit_method = 'ANGLE'
        return ob

    s_ice = make_cut_shell("Europa_IceCrust", 2.58, m_ice_ext, m_ice_cut, hollow_r=2.34)
    s_ice.rotation_euler = (0, 0, math.radians(-55))
    make_cut_shell("Europa_SubOcean",    2.34, m_ocean,  m_ocean,  hollow_r=1.84)
    make_cut_shell("Europa_RockyMantle", 1.84, m_mantle, m_mantle, hollow_r=0.92)

    # Smooth High-Subdiv (subdiv=6 -> 40K verts!) Metallic Convective Spherical Core Orb sitting cleanly in center!
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=0.72, location=(0, 0, 0))
    core = bpy.context.active_object; core.name = "Europa_WholeCore"; bpy.ops.object.shade_smooth(); fix_terminator(core, 0.14)
    core.data.materials.append(m_core)

    # Sculpted 3-point museum cutaway lighting: key directly grazing cutaway lips & illuminating round core orb + crisp blue rim!
    aim_sun(scene, "Sun_Cut", from_pos=(10.0, -14.0, 9.5), to_pos=(0, 0, 0), energy=6.8, angle_deg=0.8)
    make_area(scene, "Core_HeroKey", (3.8, -5.2, 2.8), (0, 0, 0), energy=110.0, size=2.4, color=(1.0, 0.90, 0.76))
    make_area(scene, "Rim_DarkEdge", (-6.5, 4.5, -2.5), (0, 0, 0), energy=220.0, size=7.0, color=(0.30, 0.68, 1.0))

    cam = make_cam(scene, "Cam_Cutaway", (7.3, -12.4, 4.6), (0.0, 0.0, 0.0), lens=50.0)
    cam.location = (7.3, -12.4, 4.6); cam.keyframe_insert("location", frame=1)
    cam.location = (6.3, -11.0, 3.9); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "C1_cycles_europa_3d_cutaway", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V10 FAMILY 6 (C2): TOTAL ROW 3 REBOOT - PURE LUXURY NIGHT-GLOW HEX BIODOMES + HUMAN SCALE + WARM SPILL!
# Deleted Mars rover, deleted Apollo LM, deleted billboards, deleted pasted Earth, deleted cabbage spheres!
# Directly matches & beats competitor 08_3D_night_glow_domes_08.png (Row 3!)
# ==============================================================================
def build_C2_lunar_base_surface(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=0.95, glare_mix=-0.68)
    add_starfield_world(scene, density=560.0, strength=0.42)
    random.seed(42)

    # Richly displaced lunar regolith terrain + subtle hex sintered landing pavement apron (cool-gray #14161a shadows, NEVER crushed #050505!)
    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy"); ny, nx = dem.shape
    mesh = bpy.data.meshes.new("SM_LunarColonyGround")
    ground = bpy.data.objects.new("SM_LunarColonyGround", mesh); scene.collection.objects.link(ground)
    bm = bmesh.new(); size = 90.0; bmesh.ops.create_grid(bm, x_segments=280, y_segments=280, size=size * 0.5)
    half = size * 0.5
    for v in bm.verts:
        u = (v.co.x + half) / size; w = (v.co.y + half) / size
        ix = min(nx - 1, max(0, int(round(u * (nx - 1))))); iy = min(ny - 1, max(0, int(round(w * (ny - 1)))))
        d_pad = math.hypot(v.co.x - 1.2, v.co.y - 6.0)
        pad_blend = min(1.0, max(0.0, (d_pad - 9.5) / 8.5))
        ridge_h = max(0.0, (v.co.y - 16.0) * 0.14)
        # Subtle micro-relief across the dark lunar basin so warm dome light rakes across real texture!
        micro_z = 0.045 * mnoise.fractal(Vector((v.co.x * 0.65, v.co.y * 0.65, 0.3)), 0.85, 2.0, 4)
        v.co.z = (float(dem[iy, ix]) - 0.44) * 5.6 * pad_blend + ridge_h * (0.5 + 0.5 * float(dem[iy, ix])) + micro_z * (0.3 + 0.7 * pad_blend)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()
    fix_terminator(ground, 0.16)

    # Sintered Basalt Hex-Paver Apron STRICTLY around colony floor (radial mask < 10.5) fading into natural cratered lunar regolith hills!
    mg = bpy.data.materials.new("M_ColonyBasaltHex_V10c"); mg.use_nodes = True; nt = mg.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.68; bs.inputs["Specular IOR Level"].default_value = 0.28
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.2; n1.inputs["Detail"].default_value = 14.0; n1.inputs["Roughness"].default_value = 0.78
    n2 = nt.nodes.new("ShaderNodeTexVoronoi"); n2.feature = 'DISTANCE_TO_EDGE'; n2.inputs["Scale"].default_value = 0.72
    nt.links.new(gn.outputs["Position"], n1.inputs["Vector"]); nt.links.new(gn.outputs["Position"], n2.inputs["Vector"])
    # Radial apron mask centered on colony so ONLY the flat foreground plaza has hex basalt tiles (ZERO turtle-shell background hills!)
    ap_dist = nt.nodes.new("ShaderNodeVectorMath"); ap_dist.operation = 'DISTANCE'; ap_dist.inputs[1].default_value = (0.5, 5.5, 0.0)
    nt.links.new(gn.outputs["Position"], ap_dist.inputs[0])
    ap_mask = nt.nodes.new("ShaderNodeMapRange"); ap_mask.interpolation_type = 'SMOOTHSTEP'
    ap_mask.inputs["From Min"].default_value = 11.5; ap_mask.inputs["From Max"].default_value = 7.5
    nt.links.new(ap_dist.outputs["Value"], ap_mask.inputs["Value"])
    paver_raw = nt.nodes.new("ShaderNodeMapRange"); paver_raw.interpolation_type = 'SMOOTHSTEP'
    paver_raw.inputs["From Min"].default_value = 0.022; paver_raw.inputs["From Max"].default_value = 0.055
    nt.links.new(n2.outputs["Distance"], paver_raw.inputs["Value"])
    # Blend paver grooves smoothly to 1.0 (pure natural regolith) outside the colony plaza!
    paver = nt.nodes.new("ShaderNodeMix"); paver.data_type = 'FLOAT'; paver.inputs[2].default_value = 1.0
    nt.links.new(ap_mask.outputs["Result"], paver.inputs["Factor"]); nt.links.new(paver_raw.outputs["Result"], paver.inputs[3])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22; cr.color_ramp.elements[0].color = (0.022, 0.024, 0.028, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.078, 0.082, 0.090, 1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"])
    mix_p = nt.nodes.new("ShaderNodeMix"); mix_p.data_type = 'RGBA'
    mix_p.inputs[6].default_value = (0.004, 0.005, 0.006, 1.0)  # deep architectural tile grout seams
    nt.links.new(paver.outputs[0], mix_p.inputs["Factor"]); nt.links.new(cr.outputs["Color"], mix_p.inputs[7])
    nt.links.new(mix_p.outputs[2], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.55
    nt.links.new(paver.outputs[0], mh.inputs[0]); nt.links.new(n1.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.88; bp.inputs["Distance"].default_value = 0.12
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    ground.data.materials.append(mg)

    def pbr_mat(name, col, met, rough, emit=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1.0); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rough
        if emit > 0: b.inputs["Emission Color"].default_value = (*col, 1.0); b.inputs["Emission Strength"].default_value = emit
        return m

    m_bronze_hex = pbr_mat("M_DarkBronzeTitanium_V10c",(0.14, 0.11, 0.085), 0.96, 0.18)
    m_dark_steel = pbr_mat("M_DarkSteel_V10c",         (0.04, 0.045, 0.055), 0.90, 0.26)
    m_floor      = pbr_mat("M_HabitatDeck_V10c",       (0.035, 0.032, 0.030), 0.30, 0.44)
    m_wood_stem  = pbr_mat("M_BotanicalWood",          (0.06, 0.042, 0.028), 0.0,  0.84)
    m_warm_led   = pbr_mat("M_Warm2900K_LED",          (1.0,  0.70, 0.32), 0.0,  0.10, emit=10.0)

    # Architectural ultra-thin curved glass (ZERO solid-glass white caustic blobs!)
    m_glass = bpy.data.materials.new("M_ThinArchGlass_V10c"); m_glass.use_nodes = True; gnt = m_glass.node_tree; gnt.nodes.clear()
    gout = gnt.nodes.new("ShaderNodeOutputMaterial")
    gtr = gnt.nodes.new("ShaderNodeBsdfTransparent"); gtr.inputs["Color"].default_value = (0.86, 0.90, 0.94, 1.0)
    ggl = gnt.nodes.new("ShaderNodeBsdfGlossy"); ggl.inputs["Color"].default_value = (0.72, 0.78, 0.88, 1.0); ggl.inputs["Roughness"].default_value = 0.05
    glw = gnt.nodes.new("ShaderNodeLayerWeight"); glw.inputs["Blend"].default_value = 0.14
    gmix = gnt.nodes.new("ShaderNodeMixShader")
    gnt.links.new(glw.outputs["Fresnel"], gmix.inputs["Fac"]); gnt.links.new(gtr.outputs["BSDF"], gmix.inputs[1]); gnt.links.new(ggl.outputs["BSDF"], gmix.inputs[2])
    gnt.links.new(gmix.outputs["Shader"], gout.inputs["Surface"])

    # Deep natural forest-emerald botanical leaf shader (rich dark greens catching warm 2900K backlighting, ZERO bright lime coins!)
    m_leaf = bpy.data.materials.new("M_MicroBotanicalLeaf_V10c"); m_leaf.use_nodes = True; fnt = m_leaf.node_tree; fb = fnt.nodes.get("Principled BSDF")
    fb.inputs["Roughness"].default_value = 0.48; fb.inputs["Subsurface Weight"].default_value = 0.35
    fgn = fnt.nodes.new("ShaderNodeNewGeometry"); fns = fnt.nodes.new("ShaderNodeTexNoise"); fns.inputs["Scale"].default_value = 28.0; fns.inputs["Detail"].default_value = 10.0
    fnt.links.new(fgn.outputs["Position"], fns.inputs["Vector"])
    fcr = fnt.nodes.new("ShaderNodeValToRGB")
    fcr.color_ramp.elements[0].position = 0.22; fcr.color_ramp.elements[0].color = (0.015, 0.075, 0.012, 1.0)
    fcr.color_ramp.elements[1].position = 0.80; fcr.color_ramp.elements[1].color = (0.12,  0.30,  0.038, 1.0)
    fnt.links.new(fns.outputs["Fac"], fcr.inputs["Fac"]); fnt.links.new(fcr.outputs["Color"], fb.inputs["Base Color"])

    # 3 Pure Monumental Dark-Bronze Hexagonal Geodesic Biodomes matching Row 3 elegance (ZERO black boxes, ZERO blocky toy figures!)
    dome_specs = [(2.6, 5.2, 3.25), (-3.1, 11.4, 2.20), (-9.2, 7.6, 1.85)]
    for idx_d, (dx, dy, rad) in enumerate(dome_specs):
        # Armored recessed base ring + perimeter illuminated floor gutter
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=rad * 1.03, depth=0.24, location=(dx, dy, -0.02))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=rad * 0.94, depth=0.08, location=(dx, dy, 0.10))
        bpy.context.active_object.data.materials.append(m_floor)

        # Tiered concentric steel hydroponic planters + subtle recessed warm 2900K under-lighting
        for r_frac, z_frac in [(0.72, 0.11), (0.48, 0.22), (0.24, 0.33)]:
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.042, location=(dx, dy, rad * z_frac))
            bpy.context.active_object.data.materials.append(m_dark_steel)
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.008, location=(dx, dy, rad * z_frac + 0.035))
            lbar = bpy.context.active_object; lbar.data.materials.append(m_warm_led); lbar.visible_glossy = False

        # Moody focused 2900K practical interior lighting casting dramatic warm hex-frame shadows onto dark basalt pavers!
        pl = bpy.data.lights.new(f"DomeSpill_{idx_d}", type='POINT'); pl.energy = 480.0 * rad; pl.color = (1.0, 0.68, 0.30); pl.shadow_soft_size = 0.28
        plo = bpy.data.objects.new(f"DomeSpill_{idx_d}", pl); scene.collection.objects.link(plo); plo.location = (dx, dy, rad * 0.36); plo.visible_glossy = False

        # Real multi-branching miniature trees & dense micro-leaf canopy clusters (slender dark trunks + 420 fine micro-fronds!)
        n_trees = 18 if idx_d == 0 else 10
        leaves_per_tree = 22 if idx_d == 0 else 12
        for t_i in range(n_trees):
            ang = t_i * 2.39996 + idx_d * 1.3
            ring_r = rad * (0.14 + 0.58 * math.sqrt((t_i + 0.5) / n_trees))
            tx = dx + math.cos(ang) * ring_r; ty = dy + math.sin(ang) * ring_r
            max_h = rad * (0.50 * max(0.18, 1.0 - (ring_r / (rad * 0.88)) ** 1.6))
            th = max_h * random.uniform(0.55, 0.92)
            bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=rad * 0.008, depth=th, location=(tx, ty, 0.14 + th * 0.5))
            tr = bpy.context.active_object; tr.rotation_euler = (random.uniform(-0.14, 0.14), random.uniform(-0.14, 0.14), 0)
            tr.data.materials.append(m_wood_stem)
            for _ in range(leaves_per_tree):
                lx = tx + random.gauss(0, rad * 0.085); ly = ty + random.gauss(0, rad * 0.085)
                lz = 0.14 + th * random.uniform(0.45, 1.08)
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rad * random.uniform(0.011, 0.022), location=(lx, ly, lz))
                lf = bpy.context.active_object
                lf.scale = (random.uniform(0.6, 1.5), random.uniform(0.6, 1.5), random.uniform(0.25, 0.65))
                lf.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
                lf.data.materials.append(m_leaf)

        # Ultra-clean thin Fresnel geodesic dome glass
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rad * 0.990, location=(dx, dy, 0.02))
        gd = bpy.context.active_object; gd.scale = (1.0, 1.0, 0.68); bpy.ops.object.shade_smooth(); gd.data.materials.append(m_glass)

        # Luxury Dark-Bronze Dense Hexagonal Exoskeleton (subdivisions=4 DualMesh -> museum-grade honeycomb!)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rad, location=(dx, dy, 0.02))
        hf = bpy.context.active_object; hf.name = f"HexFrame_{idx_d}"; hf.scale = (1.0, 1.0, 0.68)
        add_dual_hex_modifier(hf)
        wf = hf.modifiers.new("HexRibs", 'WIREFRAME'); wf.thickness = 0.022; wf.use_even_offset = True
        hf.data.materials.append(m_bronze_hex)

    # Subtle low-altitude dark horizon scatter catching warm dome glow (keeps dramatic Row 3 deep night sky!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 14.0, 2.2))
    haze = bpy.context.active_object; haze.scale = (46.0, 32.0, 5.0); haze.visible_shadow = False
    mh = bpy.data.materials.new("M_LunarHorizonDust"); mh.use_nodes = True; hnt = mh.node_tree; hnt.nodes.clear()
    hout = hnt.nodes.new("ShaderNodeOutputMaterial"); hvol = hnt.nodes.new("ShaderNodeVolumePrincipled")
    hvol.inputs["Color"].default_value = (0.48, 0.56, 0.68, 1.0); hvol.inputs["Density"].default_value = 0.0022; hvol.inputs["Anisotropy"].default_value = 0.58
    hnt.links.new(hvol.outputs["Volume"], hout.inputs["Volume"]); haze.data.materials.append(mh)

    # Moody dark lunar night contrast: crisp low earthshine rim + dramatic warm 2900K hex-lattice shadows across basalt pavers!
    aim_sun(scene, "Sun_ColonyGraze", from_pos=(-28.0, 12.0, 3.6), to_pos=(1.0, 6.0, 0.4), energy=1.15, color=(0.76, 0.86, 1.0), angle_deg=0.53)
    make_area(scene, "Cool_EarthshineSky", (-6.0, -4.0, 12.0), (1.0, 6.0, 0.0), energy=22.0, size=18.0, color=(0.35, 0.50, 0.78), glossy=False)

    target = bpy.data.objects.new("BaseTarget", None); target.location = (0.4, 6.2, 1.25); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Base", (-3.8, -4.4, 2.15), (0.4, 6.2, 1.25), lens=36.0, dof_dist=10.5, fstop=4.0); track_to(cam, target)
    cam.location = (-3.8, -4.4, 2.15); cam.keyframe_insert("location", frame=1)
    cam.location = (-1.2, -5.8, 2.75); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "C2_cycles_lunar_base_surface", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V10 FAMILY 7 (D1): 8K BLUE MARBLE + ZERO TERMINATOR SEAM + SOFT VOLUMETRIC AURORA + REALISTIC CONSTELLATION!
# ==============================================================================
def build_D1_earth_dipole_orbits(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.05, glare_mix=-0.70)
    add_starfield_world(scene, density=560.0, strength=0.72)
    sun_vec = Vector((-16.0, -5.5, 3.2)).normalized()

    bpy.ops.mesh.primitive_uv_sphere_add(segments=200, ring_count=140, radius=2.75, location=(0, 0, 0))
    earth = bpy.context.active_object; earth.name = "SM_Earth_8K"; bpy.ops.object.shade_smooth(); fix_terminator(earth, 0.16)
    me = bpy.data.materials.new("M_Earth_8K_V10"); me.use_nodes = True; nt = me.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Specular IOR Level"].default_value = 0.14
    ti_col = nt.nodes.new("ShaderNodeTexImage"); ti_col.image = bpy.data.images.load(f"{ASSETS}/earth_8k_day.jpg")
    ti_spc = nt.nodes.new("ShaderNodeTexImage"); ispc = bpy.data.images.load(f"{ASSETS}/earth_8k_spec.tif"); ispc.colorspace_settings.name = 'Non-Color'; ti_spc.image = ispc
    ti_lit = nt.nodes.new("ShaderNodeTexImage"); ti_lit.image = bpy.data.images.load(f"{ASSETS}/earth_8k_night.jpg")
    nt.links.new(ti_col.outputs["Color"], bs.inputs["Base Color"])
    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.inputs["From Min"].default_value = 0.0; rmap.inputs["From Max"].default_value = 1.0
    rmap.inputs["To Min"].default_value = 0.90; rmap.inputs["To Max"].default_value = 0.48
    nt.links.new(ti_spc.outputs["Color"], rmap.inputs["Value"]); nt.links.new(rmap.outputs["Result"], bs.inputs["Roughness"])
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = tuple(sun_vec)
    nt.links.new(gn.outputs["Normal"], dot.inputs[0])
    nmask = nt.nodes.new("ShaderNodeMapRange"); nmask.interpolation_type = 'SMOOTHSTEP'
    nmask.inputs["From Min"].default_value = -0.14; nmask.inputs["From Max"].default_value = 0.08
    nmask.inputs["To Min"].default_value = 3.8;    nmask.inputs["To Max"].default_value = 0.0
    nt.links.new(dot.outputs["Value"], nmask.inputs["Value"])
    nt.links.new(ti_lit.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(nmask.outputs["Result"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); earth.data.materials.append(me)

    # Raised 8K Earth Clouds with shadow_terminator fix + gentle alpha shadow casting onto continents/oceans!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=2.785, location=(0, 0, 0))
    clouds = bpy.context.active_object; clouds.name = "SM_Earth_Clouds_8K"; bpy.ops.object.shade_smooth(); fix_terminator(clouds, 0.16)
    mc = bpy.data.materials.new("M_Earth_Clouds_8K_V10"); mc.use_nodes = True; cnt = mc.node_tree; cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial"); cbs = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cbs.inputs["Base Color"].default_value = (0.97, 0.985, 1.0, 1.0); cbs.inputs["Roughness"].default_value = 0.92
    tic = cnt.nodes.new("ShaderNodeTexImage"); tic.image = bpy.data.images.load(f"{ASSETS}/earth_8k_clouds.jpg")
    cmr = cnt.nodes.new("ShaderNodeMapRange"); cmr.interpolation_type = 'SMOOTHSTEP'
    cmr.inputs["From Min"].default_value = 0.14; cmr.inputs["From Max"].default_value = 0.80
    cnt.links.new(tic.outputs["Color"], cmr.inputs["Value"]); cnt.links.new(cmr.outputs["Result"], cbs.inputs["Alpha"])
    cbp = cnt.nodes.new("ShaderNodeBump"); cbp.inputs["Strength"].default_value = 0.25; cbp.inputs["Distance"].default_value = 0.015
    cnt.links.new(tic.outputs["Color"], cbp.inputs["Height"]); cnt.links.new(cbp.outputs["Normal"], cbs.inputs["Normal"])
    cnt.links.new(cbs.outputs["BSDF"], cout.inputs["Surface"]); clouds.data.materials.append(mc)

    # Smooth Integrated Rayleigh Atmosphere Rim (ZERO curved double-shell terminator seam!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=108, radius=2.84, location=(0, 0, 0))
    atmo = bpy.context.active_object; atmo.name = "SM_Earth_Atmo"; bpy.ops.object.shade_smooth(); atmo.visible_shadow = False
    ma = bpy.data.materials.new("M_Rayleigh_Atmo_V10"); ma.use_nodes = True; ant = ma.node_tree; ant.nodes.clear()
    aout = ant.nodes.new("ShaderNodeOutputMaterial"); atr = ant.nodes.new("ShaderNodeBsdfTransparent")
    aem = ant.nodes.new("ShaderNodeEmission"); aem.inputs["Color"].default_value = (0.18, 0.58, 1.0, 1.0); aem.inputs["Strength"].default_value = 2.6
    lw = ant.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.28
    acr = ant.nodes.new("ShaderNodeValToRGB")
    acr.color_ramp.elements[0].position = 0.56; acr.color_ramp.elements[0].color = (0,0,0,1)
    acr.color_ramp.elements[1].position = 1.00; acr.color_ramp.elements[1].color = (0,0,0,1)
    apk = acr.color_ramp.elements.new(0.84); apk.color = (0.52, 0.52, 0.52, 1)
    agn = ant.nodes.new("ShaderNodeNewGeometry")
    adot = ant.nodes.new("ShaderNodeVectorMath"); adot.operation = 'DOT_PRODUCT'; adot.inputs[1].default_value = tuple(sun_vec)
    ant.links.new(agn.outputs["Normal"], adot.inputs[0])
    aday = ant.nodes.new("ShaderNodeMapRange"); aday.inputs["From Min"].default_value = -0.25; aday.inputs["From Max"].default_value = 0.45; aday.inputs["To Min"].default_value = 0.12; aday.inputs["To Max"].default_value = 1.0
    ant.links.new(adot.outputs["Value"], aday.inputs["Value"])
    amul = ant.nodes.new("ShaderNodeMath"); amul.operation = 'MULTIPLY'
    ant.links.new(lw.outputs["Facing"], acr.inputs["Fac"])
    ant.links.new(acr.outputs["Color"], amul.inputs[0]); ant.links.new(aday.outputs["Result"], amul.inputs[1])
    amix = ant.nodes.new("ShaderNodeMixShader")
    ant.links.new(amul.outputs["Value"], amix.inputs["Fac"]); ant.links.new(atr.outputs["BSDF"], amix.inputs[1]); ant.links.new(aem.outputs["Emission"], amix.inputs[2])
    ant.links.new(amix.outputs["Shader"], aout.inputs["Surface"]); atmo.data.materials.append(ma)

    # Tapered Translucent Glowing Dipole Magnetosphere (soft volumetric-feel Fresnel energy curves blooming gently!)
    mag_rig = bpy.data.objects.new("Magnetosphere_Rig", None); scene.collection.objects.link(mag_rig)
    mag_rig.rotation_euler = (math.radians(8), math.radians(-11.5), math.radians(18))

    m_dip = bpy.data.materials.new("M_PlasmaDipole_V10"); m_dip.use_nodes = True; dnt = m_dip.node_tree; dnt.nodes.clear()
    dout = dnt.nodes.new("ShaderNodeOutputMaterial"); dtr = dnt.nodes.new("ShaderNodeBsdfTransparent")
    dem = dnt.nodes.new("ShaderNodeEmission"); dem.inputs["Color"].default_value = (0.14, 0.74, 1.0, 1.0); dem.inputs["Strength"].default_value = 3.2
    dgn = dnt.nodes.new("ShaderNodeNewGeometry")
    dlen = dnt.nodes.new("ShaderNodeVectorMath"); dlen.operation = 'LENGTH'; dnt.links.new(dgn.outputs["Position"], dlen.inputs[0])
    d_in = dnt.nodes.new("ShaderNodeMapRange"); d_in.interpolation_type = 'SMOOTHSTEP'
    d_in.inputs["From Min"].default_value = 2.86; d_in.inputs["From Max"].default_value = 3.65; d_in.inputs["To Min"].default_value = 0.0; d_in.inputs["To Max"].default_value = 0.34
    dnt.links.new(dlen.outputs["Value"], d_in.inputs["Value"])
    dmix = dnt.nodes.new("ShaderNodeMixShader")
    dnt.links.new(d_in.outputs["Result"], dmix.inputs["Fac"]); dnt.links.new(dtr.outputs["BSDF"], dmix.inputs[1]); dnt.links.new(dem.outputs["Emission"], dmix.inputs[2])
    dnt.links.new(dmix.outputs["Shader"], dout.inputs["Surface"])

    for i in range(10):
        az = math.radians(i * 36.0 + 18.0)
        for shell_idx, (R_eq, lat_anchor) in enumerate([(5.05, 68.0), (6.45, 74.0)]):
            if shell_idx == 1 and (i % 2 == 1): continue
            cd = bpy.data.curves.new(f"Dipole_{i}_{shell_idx}", type='CURVE'); cd.dimensions = '3D'
            cd.bevel_depth = 0.007 if shell_idx == 0 else 0.005; cd.use_map_taper = True
            sp = cd.splines.new('POLY'); pts = 72; sp.points.add(pts - 1)
            for j in range(pts):
                t = j / (pts - 1)
                lat = math.radians(-lat_anchor + 2.0 * lat_anchor * t)
                s_env = math.sin(t * math.pi)
                r = 2.65 + (R_eq - 2.65) * (s_env ** 1.35)
                sp.points[j].co = (r * math.cos(lat) * math.cos(az), r * math.cos(lat) * math.sin(az), r * math.sin(lat), 1.0)
                sp.points[j].radius = 0.20 + 0.80 * s_env
            co = bpy.data.objects.new(f"Dipole_{i}_{shell_idx}", cd); scene.collection.objects.link(co)
            co.data.materials.append(m_dip); co.parent = mag_rig; co.visible_shadow = False; co.visible_diffuse = False

    # Soft Volumetric Polar Aurora Glow Halos (ZERO jagged cutout ribbon edges!)
    m_aur = bpy.data.materials.new("M_SoftAuroraVol_V10"); m_aur.use_nodes = True; rnt = m_aur.node_tree; rnt.nodes.clear()
    rout = rnt.nodes.new("ShaderNodeOutputMaterial"); rvol = rnt.nodes.new("ShaderNodeVolumePrincipled")
    rvol.inputs["Color"].default_value = (0.10, 1.0, 0.56, 1.0); rvol.inputs["Emission Color"].default_value = (0.08, 1.0, 0.58, 1.0)
    rtc = rnt.nodes.new("ShaderNodeTexCoord"); rsep = rnt.nodes.new("ShaderNodeSeparateXYZ"); rnt.links.new(rtc.outputs["Generated"], rsep.inputs["Vector"])
    # Radial torus profile inside bounding box (strictly 0 at outer box faces -> ZERO jagged edges!)
    dx_a = rnt.nodes.new("ShaderNodeMath"); dx_a.operation = 'SUBTRACT'; dx_a.inputs[1].default_value = 0.5; rnt.links.new(rsep.outputs["X"], dx_a.inputs[0])
    dy_a = rnt.nodes.new("ShaderNodeMath"); dy_a.operation = 'SUBTRACT'; dy_a.inputs[1].default_value = 0.5; rnt.links.new(rsep.outputs["Y"], dy_a.inputs[0])
    dx2 = rnt.nodes.new("ShaderNodeMath"); dx2.operation = 'MULTIPLY'; rnt.links.new(dx_a.outputs["Value"], dx2.inputs[0]); rnt.links.new(dx_a.outputs["Value"], dx2.inputs[1])
    dy2 = rnt.nodes.new("ShaderNodeMath"); dy2.operation = 'MULTIPLY'; rnt.links.new(dy_a.outputs["Value"], dy2.inputs[0]); rnt.links.new(dy_a.outputs["Value"], dy2.inputs[1])
    rr2 = rnt.nodes.new("ShaderNodeMath"); rr2.operation = 'ADD'; rnt.links.new(dx2.outputs["Value"], rr2.inputs[0]); rnt.links.new(dy2.outputs["Value"], rr2.inputs[1])
    rr = rnt.nodes.new("ShaderNodeMath"); rr.operation = 'SQRT'; rnt.links.new(rr2.outputs["Value"], rr.inputs[0])
    dr = rnt.nodes.new("ShaderNodeMath"); dr.operation = 'SUBTRACT'; dr.inputs[1].default_value = 0.34; rnt.links.new(rr.outputs["Value"], dr.inputs[0])
    adr = rnt.nodes.new("ShaderNodeMath"); adr.operation = 'ABSOLUTE'; rnt.links.new(dr.outputs["Value"], adr.inputs[0])
    r_env = rnt.nodes.new("ShaderNodeMapRange"); r_env.interpolation_type = 'SMOOTHSTEP'; r_env.inputs["From Min"].default_value = 0.11; r_env.inputs["From Max"].default_value = 0.0
    rnt.links.new(adr.outputs["Value"], r_env.inputs["Value"])
    z_lo = rnt.nodes.new("ShaderNodeMapRange"); z_lo.interpolation_type = 'SMOOTHSTEP'; z_lo.inputs["From Min"].default_value = 0.06; z_lo.inputs["From Max"].default_value = 0.35
    z_hi = rnt.nodes.new("ShaderNodeMapRange"); z_hi.interpolation_type = 'SMOOTHSTEP'; z_hi.inputs["From Min"].default_value = 0.94; z_hi.inputs["From Max"].default_value = 0.38
    rnt.links.new(rsep.outputs["Z"], z_lo.inputs["Value"]); rnt.links.new(rsep.outputs["Z"], z_hi.inputs["Value"])
    z_ev = rnt.nodes.new("ShaderNodeMath"); z_ev.operation = 'MULTIPLY'; rnt.links.new(z_lo.outputs["Result"], z_ev.inputs[0]); rnt.links.new(z_hi.outputs["Result"], z_ev.inputs[1])
    rns = rnt.nodes.new("ShaderNodeTexNoise"); rns.inputs["Scale"].default_value = 6.5; rns.inputs["Detail"].default_value = 6.0; rnt.links.new(rtc.outputs["Generated"], rns.inputs["Vector"])
    m1 = rnt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; rnt.links.new(r_env.outputs["Result"], m1.inputs[0]); rnt.links.new(z_ev.outputs["Value"], m1.inputs[1])
    m2 = rnt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; rnt.links.new(m1.outputs["Value"], m2.inputs[0]); rnt.links.new(rns.outputs["Fac"], m2.inputs[1])
    md = rnt.nodes.new("ShaderNodeMath"); md.operation = 'MULTIPLY'; md.inputs[1].default_value = 0.45; rnt.links.new(m2.outputs["Value"], md.inputs[0])
    me_a = rnt.nodes.new("ShaderNodeMath"); me_a.operation = 'MULTIPLY'; me_a.inputs[1].default_value = 4.2; rnt.links.new(m2.outputs["Value"], me_a.inputs[0])
    rnt.links.new(md.outputs["Value"], rvol.inputs["Density"]); rnt.links.new(me_a.outputs["Value"], rvol.inputs["Emission Strength"])
    rnt.links.new(rvol.outputs["Volume"], rout.inputs["Volume"])
    for sign_z in [1.0, -1.0]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, sign_z * 2.74))
        abx = bpy.context.active_object; abx.scale = (2.2, 2.2, 0.48); abx.data.materials.append(m_aur); abx.parent = mag_rig; abx.visible_shadow = False

    # Realistic Properly-Scaled Orbital Telemetry Constellation (2 glowing rings + 10 sleek pinpoint satellite nodes - ZERO absurd 2,000km LRO!)
    m_orb = bpy.data.materials.new("M_OrbitGold_V10"); m_orb.use_nodes = True; ont = m_orb.node_tree; ont.nodes.clear()
    oout = ont.nodes.new("ShaderNodeOutputMaterial"); otr = ont.nodes.new("ShaderNodeBsdfTransparent")
    oem = ont.nodes.new("ShaderNodeEmission"); oem.inputs["Color"].default_value = (1.0, 0.78, 0.28, 1.0); oem.inputs["Strength"].default_value = 3.2
    omix = ont.nodes.new("ShaderNodeMixShader"); omix.inputs["Fac"].default_value = 0.46
    ont.links.new(otr.outputs["BSDF"], omix.inputs[1]); ont.links.new(oem.outputs["Emission"], omix.inputs[2]); ont.links.new(omix.outputs["Shader"], oout.inputs["Surface"])
    m_node = bpy.data.materials.new("M_SatNode"); m_node.use_nodes = True; nnt = m_node.node_tree; nnt.nodes.clear()
    nout = nnt.nodes.new("ShaderNodeOutputMaterial"); nem = nnt.nodes.new("ShaderNodeEmission")
    nem.inputs["Color"].default_value = (1.0, 0.88, 0.45, 1.0); nem.inputs["Strength"].default_value = 8.5
    nnt.links.new(nem.outputs["Emission"], nout.inputs["Surface"])
    for o_idx, (r_orb, rot_o) in enumerate([(3.45, (32, -18, 0)), (3.85, (-28, 24, 15))]):
        orig = bpy.data.objects.new(f"OrbRig_{o_idx}", None); scene.collection.objects.link(orig)
        orig.rotation_euler = tuple(math.radians(a) for a in rot_o)
        cd_orb = bpy.data.curves.new(f"LEO_Track_{o_idx}", type='CURVE'); cd_orb.dimensions = '3D'; cd_orb.bevel_depth = 0.006
        sp_o = cd_orb.splines.new('POLY'); sp_o.use_cyclic_u = True; sp_o.points.add(95)
        for j in range(96):
            th = j * math.tau / 96.0
            sp_o.points[j].co = (r_orb * math.cos(th), r_orb * math.sin(th), 0.0, 1.0)
        orb_obj = bpy.data.objects.new(f"LEO_Track_{o_idx}", cd_orb); scene.collection.objects.link(orb_obj)
        orb_obj.parent = orig; orb_obj.visible_shadow = False; orb_obj.visible_diffuse = False; orb_obj.data.materials.append(m_orb)
        for k in range(5):
            ang = k * math.tau / 5.0 + o_idx * 0.6
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.045, location=(r_orb * math.cos(ang), r_orb * math.sin(ang), 0.0))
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
# V10 FAMILY 8 (D2): CRATERED INTERSTELLAR MONOLITH + 2-LAYER TURBULENT JET + DUST MOTES + 8K EARTH!
# ==============================================================================
def build_D2_interstellar_anomaly(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.05, glare_mix=-0.70)
    add_starfield_world(scene, density=580.0, strength=0.80)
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
        macro = mnoise.fractal(p * 1.45 + Vector((2.1, -1.2, 0.9)), 1.0, 2.0, 4) * 0.28
        strata = 0.045 * math.sin(p.z * 16.0 + p.x * 3.5 + macro * 6.0)
        crags = (mnoise.ridged_multi_fractal(p * 2.6 + Vector((-1.0, 0.6, 1.8)), 0.95, 2.1, 4, 1.0, 1.0) - 0.72) * 0.14
        c_disp = 0.0
        for c_dir, c_rad, c_dep in craters:
            ang = math.acos(max(-1.0, min(1.0, pn.dot(c_dir))))
            q = ang / c_rad
            if q < 1.35:
                if q < 1.0: c_disp -= c_dep * (1.0 - q * q) ** 1.4
                c_disp += (c_dep * 0.28) * math.exp(-((q - 1.02) / 0.18) ** 2)
        disp = macro + strata + crags + c_disp
        v.co = base + Vector((pn.x * disp * 0.42, pn.y * disp * 0.72, pn.z * disp * 0.68))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(rock.data); bm.free()
    bpy.ops.object.shade_smooth()

    mr = bpy.data.materials.new("M_InterstellarRock_V10"); mr.use_nodes = True; nt = mr.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.86; bs.inputs["Specular IOR Level"].default_value = 0.18
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.6; n1.inputs["Detail"].default_value = 14.0; n1.inputs["Roughness"].default_value = 0.76
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 18.0; n2.inputs["Detail"].default_value = 10.0
    v1 = nt.nodes.new("ShaderNodeTexVoronoi"); v1.inputs["Scale"].default_value = 7.5
    for nd in (n1, n2, v1): nt.links.new(gn.outputs["Position"], nd.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22; cr.color_ramp.elements[0].color = (0.028, 0.024, 0.024, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.19,  0.115, 0.082, 1.0)
    em_r = cr.color_ramp.elements.new(0.52); em_r.color = (0.085, 0.058, 0.048, 1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.30
    nt.links.new(v1.outputs["Distance"], mh.inputs[0]); nt.links.new(n2.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.78; bp.inputs["Distance"].default_value = 0.08
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    rock.data.materials.append(mr)

    # 2-LAYER TURBULENT SUBLIMATION JET (blazing collimated fissure core + heavily distorted wispy turbulent dust/gas streaks!)
    def make_turbulent_jet(name, loc, scale, r_start, r_end, dens_v, emit_v, col_rgb, turb_dist):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=(math.radians(-8), math.radians(-18), math.radians(10)))
        pl = bpy.context.active_object; pl.name = name; pl.scale = scale; pl.visible_shadow = False
        mp = bpy.data.materials.new("M_" + name); mp.use_nodes = True; pnt = mp.node_tree; pnt.nodes.clear()
        pout = pnt.nodes.new("ShaderNodeOutputMaterial"); pvol = pnt.nodes.new("ShaderNodeVolumePrincipled")
        pvol.inputs["Color"].default_value = (*col_rgb, 1.0); pvol.inputs["Emission Color"].default_value = (*col_rgb, 1.0)
        tc = pnt.nodes.new("ShaderNodeTexCoord")
        # Domain-warp Generated coords with turbulent noise BEFORE computing radial profile -> destroys straight cone edges 100%!
        nw = pnt.nodes.new("ShaderNodeTexNoise"); nw.inputs["Scale"].default_value = 4.2; nw.inputs["Detail"].default_value = 8.0; nw.inputs["Distortion"].default_value = 1.4
        pnt.links.new(tc.outputs["Generated"], nw.inputs["Vector"])
        nsub = pnt.nodes.new("ShaderNodeVectorMath"); nsub.operation = 'SUBTRACT'; nsub.inputs[1].default_value = (0.5, 0.5, 0.5); pnt.links.new(nw.outputs["Color"], nsub.inputs[0])
        namp = pnt.nodes.new("ShaderNodeVectorMath"); namp.operation = 'SCALE'; namp.inputs["Scale"].default_value = turb_dist; pnt.links.new(nsub.outputs["Vector"], namp.inputs[0])
        wco = pnt.nodes.new("ShaderNodeVectorMath"); wco.operation = 'ADD'; pnt.links.new(tc.outputs["Generated"], wco.inputs[0]); pnt.links.new(namp.outputs["Vector"], wco.inputs[1])
        sep = pnt.nodes.new("ShaderNodeSeparateXYZ"); pnt.links.new(wco.outputs["Vector"], sep.inputs["Vector"])
        ax_in = pnt.nodes.new("ShaderNodeMapRange"); ax_in.interpolation_type = 'SMOOTHSTEP'; ax_in.inputs["From Min"].default_value = 0.06; ax_in.inputs["From Max"].default_value = 0.22
        ax_out = pnt.nodes.new("ShaderNodeMapRange"); ax_out.interpolation_type = 'SMOOTHSTEP'; ax_out.inputs["From Min"].default_value = 0.90; ax_out.inputs["From Max"].default_value = 0.16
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
        map_n = pnt.nodes.new("ShaderNodeMapping"); map_n.inputs["Scale"].default_value = (1.2, 8.5, 8.5); pnt.links.new(wco.outputs["Vector"], map_n.inputs["Vector"])
        wisp = pnt.nodes.new("ShaderNodeTexNoise"); wisp.inputs["Scale"].default_value = 3.2; wisp.inputs["Detail"].default_value = 10.0; pnt.links.new(map_n.outputs["Vector"], wisp.inputs["Vector"])
        wcr = pnt.nodes.new("ShaderNodeValToRGB"); wcr.color_ramp.elements[0].position = 0.36; wcr.color_ramp.elements[0].color = (0,0,0,1); wcr.color_ramp.elements[1].position = 0.78; wcr.color_ramp.elements[1].color = (1,1,1,1)
        pnt.links.new(wisp.outputs["Fac"], wcr.inputs["Fac"])
        env1 = pnt.nodes.new("ShaderNodeMath"); env1.operation = 'MULTIPLY'; pnt.links.new(ax_env.outputs["Value"], env1.inputs[0]); pnt.links.new(rad_env.outputs["Result"], env1.inputs[1])
        env2 = pnt.nodes.new("ShaderNodeMath"); env2.operation = 'MULTIPLY'; pnt.links.new(env1.outputs["Value"], env2.inputs[0]); pnt.links.new(wcr.outputs["Color"], env2.inputs[1])
        dens = pnt.nodes.new("ShaderNodeMath"); dens.operation = 'MULTIPLY'; dens.inputs[1].default_value = dens_v; pnt.links.new(env2.outputs["Value"], dens.inputs[0])
        ems  = pnt.nodes.new("ShaderNodeMath"); ems.operation  = 'MULTIPLY'; ems.inputs[1].default_value = emit_v; pnt.links.new(env2.outputs["Value"], ems.inputs[0])
        pnt.links.new(dens.outputs["Value"], pvol.inputs["Density"]); pnt.links.new(ems.outputs["Value"], pvol.inputs["Emission Strength"])
        pnt.links.new(pvol.outputs["Volume"], pout.inputs["Volume"]); pl.data.materials.append(mp)

    make_turbulent_jet("FX_JetCore", (1.85, -0.10, 1.48), (3.2, 1.25, 1.25), 0.03, 0.22, 0.48, 4.6, (0.76, 0.97, 1.0), 0.14)
    make_turbulent_jet("FX_JetTail", (2.45, -0.05, 1.65), (5.6, 2.5, 2.5), 0.06, 0.38, 0.22, 1.45, (0.20, 0.82, 1.0), 0.24)

    # Ultra-fine twinkling sublimation ice crystals tucked strictly inside the wispy jet wake (ZERO giant white polygons!)
    m_mote = bpy.data.materials.new("M_DustMote_V10c"); m_mote.use_nodes = True; mbs = m_mote.node_tree.nodes.get("Principled BSDF")
    mbs.inputs["Base Color"].default_value = (0.75, 0.94, 1.0, 1.0); mbs.inputs["Emission Color"].default_value = (0.55, 0.88, 1.0, 1.0); mbs.inputs["Emission Strength"].default_value = 1.6
    for _ in range(42):
        t_j = random.uniform(0.0, 1.0)
        mx = 1.15 + t_j * 3.2
        my = -0.08 + random.gauss(0, 0.12 + 0.22 * t_j)
        mz = 1.35 + t_j * 0.65 + random.gauss(0, 0.10 + 0.18 * t_j)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=random.uniform(0.0020, 0.0048), location=(mx, my, mz))
        mt = bpy.context.active_object; mt.data.materials.append(m_mote); mt.visible_shadow = False

    # 8K Blue Marble + 8K Clouds Equatorial Earth Horizon (high-res Pacific/Americas view, soft integrated Rayleigh scatter!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=16.5, location=(0.0, 12.5, -18.5))
    eh = bpy.context.active_object; eh.rotation_euler = (math.radians(78), math.radians(-24), math.radians(115)); bpy.ops.object.shade_smooth(); fix_terminator(eh, 0.14)
    meh = bpy.data.materials.new("M_EarthHorizon_8K_V10"); meh.use_nodes = True; ent = meh.node_tree; ebs = ent.nodes.get("Principled BSDF")
    ebs.inputs["Roughness"].default_value = 0.74; ebs.inputs["Specular IOR Level"].default_value = 0.08
    eti = ent.nodes.new("ShaderNodeTexImage"); eti.image = bpy.data.images.load(f"{ASSETS}/earth_8k_day.jpg")
    ent.links.new(eti.outputs["Color"], ebs.inputs["Base Color"])
    elw = ent.nodes.new("ShaderNodeLayerWeight"); elw.inputs["Blend"].default_value = 0.22
    ecr = ent.nodes.new("ShaderNodeValToRGB")
    ecr.color_ramp.elements[0].position = 0.56; ecr.color_ramp.elements[0].color = (0,0,0,1)
    ecr.color_ramp.elements[1].position = 0.99; ecr.color_ramp.elements[1].color = (0.24, 0.62, 1.0, 1)
    ent.links.new(elw.outputs["Facing"], ecr.inputs["Fac"]); ent.links.new(ecr.outputs["Color"], ebs.inputs["Emission Color"])
    ebs.inputs["Emission Strength"].default_value = 2.2; eh.data.materials.append(meh)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=108, radius=16.56, location=(0.0, 12.5, -18.5))
    ehc = bpy.context.active_object; ehc.rotation_euler = (math.radians(78), math.radians(-24), math.radians(119)); bpy.ops.object.shade_smooth(); fix_terminator(ehc, 0.14)
    mhc = bpy.data.materials.new("M_EarthHorizonClouds_8K_V10"); mhc.use_nodes = True; cnt = mhc.node_tree; cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial"); cbs = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cbs.inputs["Base Color"].default_value = (0.96, 0.98, 1.0, 1.0); cbs.inputs["Roughness"].default_value = 0.92
    tic = cnt.nodes.new("ShaderNodeTexImage"); tic.image = bpy.data.images.load(f"{ASSETS}/earth_8k_clouds.jpg")
    cmr = cnt.nodes.new("ShaderNodeMapRange"); cmr.interpolation_type = 'SMOOTHSTEP'; cmr.inputs["From Min"].default_value = 0.16; cmr.inputs["From Max"].default_value = 0.78
    cnt.links.new(tic.outputs["Color"], cmr.inputs["Value"]); cnt.links.new(cmr.outputs["Result"], cbs.inputs["Alpha"])
    cnt.links.new(cbs.outputs["BSDF"], cout.inputs["Surface"]); ehc.data.materials.append(mhc)

    aim_sun(scene, "Sun_Rim", from_pos=(-12.0, 2.5, 9.5), to_pos=(0, 0, 1.0), energy=8.2, angle_deg=0.53)
    make_area(scene, "Earth_Bounce", (0, -2.2, -2.5), (0, 0, 1.05), energy=300.0, size=11.0, color=(0.28, 0.66, 1.0), glossy=False)

    cam = make_cam(scene, "Cam_Anomaly", (0.15, -8.6, 1.15), (0.35, 0.0, 0.72), lens=50.0)
    rock.rotation_euler = (math.radians(6), math.radians(-12), math.radians(-10)); rock.keyframe_insert("rotation_euler", frame=1)
    rock.rotation_euler = (math.radians(14), math.radians(4),  math.radians(14));  rock.keyframe_insert("rotation_euler", frame=168); set_bezier(rock)
    cam.location = (0.15, -8.6, 1.15); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.35, -7.4, 0.92); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D2_cycles_interstellar_anomaly", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V10 FAMILY 9 (D3): AEROSPACE SCALE LINEUP - ZERO DROP SHADOWS + TAUT KAPTON JWST + BLAZING GOLD MIRRORS!
# ==============================================================================
def build_D3_spacecraft_scale_lineup(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=1.10, glare_mix=-0.74)
    scene.view_settings.exposure = 0.22

    voy  = import_normalized_glb(scene, f"{ASSETS}/voyager.glb",  2.2, "Voyager", upgrade_pbr=True, prune_stray=True)
    lro  = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 2.8, "LRO",     upgrade_pbr=True, prune_stray=True)
    jwst = import_normalized_glb(scene, f"{ASSETS}/jwst.glb",     5.0, "JWST",    upgrade_pbr=True, prune_stray=True, is_jwst=True)

    voy.location  = (-2.45,  2.45, 0.40); voy.rotation_euler  = (math.radians(14), math.radians(-12), math.radians(38))
    lro.location  = (-0.25,  0.30, 0.30); lro.rotation_euler  = (math.radians(20), math.radians(-12), math.radians(34))
    # Front-facing JWST angle showing ALL 18 gleaming gold beryllium hex mirrors + 5-layer silver-violet Kapton kite!
    jwst.location = ( 2.05, -1.30, 0.25); jwst.rotation_euler = (math.radians(-22), math.radians(16), math.radians(208))

    # PURE-EMISSION ZERO-SHADOW OBSIDIAN BLUEPRINT GRID (100% IMPOSSIBLE FOR SPACECRAFT TO CAST UGLY DROP SHADOWS!)
    make_pure_emission_grid(scene, loc=(0.0, 0.0, -3.2), rot=(0, 0, 0), size=58.0, grid_scale=0.95, fade_max=13.0, line_emit=0.14, bg_col=(0.001, 0.003, 0.008))

    m_txt = bpy.data.materials.new("M_ScaleLabelWhite"); m_txt.use_nodes = True; tnt = m_txt.node_tree; tnt.nodes.clear()
    tout = tnt.nodes.new("ShaderNodeOutputMaterial"); tem = tnt.nodes.new("ShaderNodeEmission")
    tem.inputs["Color"].default_value = (0.94, 0.96, 1.0, 1.0); tem.inputs["Strength"].default_value = 1.8
    tnt.links.new(tem.outputs["Emission"], tout.inputs["Surface"])

    m_sub = bpy.data.materials.new("M_ScaleSubCyan"); m_sub.use_nodes = True; snt = m_sub.node_tree; snt.nodes.clear()
    sout = snt.nodes.new("ShaderNodeOutputMaterial"); sem = snt.nodes.new("ShaderNodeEmission")
    sem.inputs["Color"].default_value = (0.38, 0.78, 1.0, 1.0); sem.inputs["Strength"].default_value = 1.5
    snt.links.new(sem.outputs["Emission"], sout.inputs["Surface"])

    cam_rot = (Vector((-0.25, 0.1, 0.2)) - Vector((-0.25, -12.0, 9.8))).to_track_quat('-Z', 'Y').to_euler()
    label_specs = [
        ("VOYAGER 1", "3.7 m DISH",    (-5.85,  2.70, 0.55)),
        ("NASA LRO",  "4.3 m SPAN",    (-4.45, -0.45, 0.45)),
        ("JWST",      "21.2 m SHIELD", (-2.65, -2.95, 0.35)),
    ]
    for title_s, sub_s, (lx, ly, lz) in label_specs:
        bpy.ops.object.text_add(location=(lx, ly, lz), rotation=cam_rot)
        to = bpy.context.active_object; to.data.body = title_s; to.data.size = 0.36; to.data.extrude = 0.006
        to.data.align_x = 'LEFT'; to.data.materials.append(m_txt); to.visible_shadow = False
        bpy.ops.object.text_add(location=(lx, ly - 0.30, lz - 0.22), rotation=cam_rot)
        so = bpy.context.active_object; so.data.body = sub_s; so.data.size = 0.21; so.data.extrude = 0.004
        so.data.align_x = 'LEFT'; so.data.materials.append(m_sub); so.visible_shadow = False

    # Crisp Aerospace 3-Point Rig + Focused Gold Mirror Catchlight (ZERO blown-out white sunshield!)
    aim_sun(scene, "Key_Studio", from_pos=(-9.0, -11.0, 11.5), to_pos=(0, 0, 0), energy=4.2, angle_deg=2.4)
    make_area(scene, "Rim_Back", (6.5, 9.5, 7.0), (0, 0, 0), energy=280.0, size=10.0, color=(0.56, 0.80, 1.0))
    make_area(scene, "Fill_Warm", (-7.5, -8.0, 3.2), (0, 0, 0), energy=120.0, size=10.0, color=(1.0, 0.94, 0.86))
    make_area(scene, "JWST_Mirror_Blast", (0.8, -6.8, 5.6), (2.15, -1.25, 0.55), energy=175.0, size=3.2, color=(1.0, 0.88, 0.58))

    # Generous breathing room (ortho_scale=12.4) -> ZERO corner clipping on JWST, ZERO crowded Voyager label!
    cam = make_cam(scene, "Cam_Scale", (-0.25, -12.0, 9.8), (-0.25, 0.1, 0.2), ortho_scale=12.4)
    cam.location = (-0.65, -12.0, 9.8); cam.keyframe_insert("location", frame=1)
    cam.location = ( 0.20, -12.0, 9.8); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D3_cycles_spacecraft_scale_lineup", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V10 FAMILY 10 (D4): REAL 20M/PX NASA DEM CALDERA CLIFFS + 65 3D BOULDERS + CRUMBLED LAVA + HUBBLE JUPITER!
# ==============================================================================
def build_D4_io_volcanic_caldera(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56, glare_thresh=0.95, glare_mix=-0.66)
    add_starfield_world(scene, density=560.0, strength=0.72)
    random.seed(77)

    # REAL 20m/px NASA LOLA Planetary Crater Rim Geology for caldera cliffs (100% erases synthetic pinched clay spikes!)
    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy"); ny, nx = dem.shape
    mesh = bpy.data.meshes.new("SM_IoCaldera_V10"); terr = bpy.data.objects.new("SM_IoCaldera_V10", mesh); scene.collection.objects.link(terr)
    bm = bmesh.new(); size = 84.0; bmesh.ops.create_grid(bm, x_segments=360, y_segments=360, size=size * 0.5)
    for v in bm.verts:
        u = (v.co.x + size*0.5) / size; w = (v.co.y + size*0.5) / size
        ix = min(nx-1, max(0, int(round(u*(nx-1))))); iy = min(ny-1, max(0, int(round(w*(ny-1)))))
        real_geo = float(dem[iy, ix])
        warp_r = 2.4 * mnoise.noise(Vector((v.co.x * 0.08, v.co.y * 0.08, 1.3)))
        r = math.hypot(v.co.x * 0.80, max(0.0, v.co.y - 3.5) * 0.92) + warp_r
        south_open = min(1.0, max(0.0, (v.co.y + 5.0) / 8.0))
        rim_rise = min(1.0, max(0.0, (r - 8.2) / 9.0))
        rim_fall = min(1.0, max(0.0, (34.0 - r) / 14.0))
        rim = rim_rise * (0.48 + 0.52 * rim_fall) * south_open
        saddle = 1.0 - 0.48 * math.exp(-((v.co.x - 1.2) ** 2) / 85.0)
        if rim > 0.02:
            # Blend REAL NASA LOLA elevation morphology + jagged ridged volcanic crags (ZERO corduroy sine stripes!)
            crag = mnoise.ridged_multi_fractal(Vector((v.co.x*0.16, v.co.y*0.16, 1.4)), 0.92, 2.1, 4, 1.0, 1.0)
            raw_h = rim * saddle * (1.2 + 4.4 * real_geo + 1.15 * crag)
            v.co.z = max(0.30, min(6.6, raw_h))
        else:
            # Organic crumbled dark basalt crust slabs over recessed glowing crimson-orange magma rifts!
            wx = v.co.x + 2.4 * mnoise.noise(Vector((v.co.x * 0.22, v.co.y * 0.22, 0.5)))
            wy = v.co.y + 2.4 * mnoise.noise(Vector((v.co.x * 0.22, v.co.y * 0.22, 3.1)))
            vor_d, _ = mnoise.voronoi(Vector((wx * 0.30, wy * 0.30, 0.0)))
            edge_gap = vor_d[1] - vor_d[0]
            if edge_gap < 0.068:
                v.co.z = -0.12 + (edge_gap / 0.068) * 0.16
            else:
                plate_lip = min(1.0, (edge_gap - 0.068) / 0.18)
                wrinkle = 0.12 * mnoise.fractal(Vector((v.co.x * 1.1, v.co.y * 1.1, 1.1)), 0.8, 2.0, 5)
                v.co.z = 0.06 + plate_lip * 0.30 + wrinkle
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()
    fix_terminator(terr, 0.16)

    # Richly Stratified Basalt Cliff Shader + Deep Crimson-to-Orange Blackbody Lava (NO clipped white triangles!)
    mi = bpy.data.materials.new("M_IoCalderaLava_V10"); mi.use_nodes = True; nt = mi.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gn.outputs["Position"], sep.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.85; ns.inputs["Detail"].default_value = 15.0; ns.inputs["Roughness"].default_value = 0.80
    ns_fine = nt.nodes.new("ShaderNodeTexNoise"); ns_fine.inputs["Scale"].default_value = 7.5; ns_fine.inputs["Detail"].default_value = 12.0; ns_fine.inputs["Roughness"].default_value = 0.78
    # Natural jagged Voronoi fractured basalt rock bump (ZERO horizontal corduroy wave stripes!)
    v_crk = nt.nodes.new("ShaderNodeTexVoronoi"); v_crk.feature = 'DISTANCE_TO_EDGE'; v_crk.inputs["Scale"].default_value = 2.2
    for nd in (ns, ns_fine, v_crk): nt.links.new(gn.outputs["Position"], nd.inputs["Vector"])

    alb_cliff = nt.nodes.new("ShaderNodeValToRGB")
    alb_cliff.color_ramp.elements[0].position = 0.25; alb_cliff.color_ramp.elements[0].color = (0.016, 0.015, 0.016, 1.0)
    alb_cliff.color_ramp.elements[1].position = 0.82; alb_cliff.color_ramp.elements[1].color = (0.20,  0.145, 0.042, 1.0)
    e_mc = alb_cliff.color_ramp.elements.new(0.54); e_mc.color = (0.048, 0.040, 0.032, 1.0)
    nt.links.new(ns.outputs["Fac"], alb_cliff.inputs["Fac"])
    cliff_z = nt.nodes.new("ShaderNodeMapRange"); cliff_z.interpolation_type = 'SMOOTHSTEP'
    cliff_z.inputs["From Min"].default_value = 0.42; cliff_z.inputs["From Max"].default_value = 1.25
    nt.links.new(sep.outputs["Z"], cliff_z.inputs["Value"])
    alb_mix = nt.nodes.new("ShaderNodeMix"); alb_mix.data_type = 'RGBA'
    alb_mix.inputs[6].default_value = (0.010, 0.010, 0.012, 1.0)
    nt.links.new(cliff_z.outputs["Result"], alb_mix.inputs["Factor"]); nt.links.new(alb_cliff.outputs["Color"], alb_mix.inputs[7])
    nt.links.new(alb_mix.outputs[2], bs.inputs["Base Color"])

    rmp = nt.nodes.new("ShaderNodeMapRange"); rmp.inputs["From Min"].default_value = 0.0; rmp.inputs["From Max"].default_value = 1.0
    rmp.inputs["To Min"].default_value = 0.22; rmp.inputs["To Max"].default_value = 0.84
    nt.links.new(cliff_z.outputs["Result"], rmp.inputs["Value"]); nt.links.new(rmp.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.42

    bm1 = nt.nodes.new("ShaderNodeMath"); bm1.operation = 'MULTIPLY_ADD'; bm1.inputs[1].default_value = 0.36
    nt.links.new(v_crk.outputs["Distance"], bm1.inputs[0]); nt.links.new(ns.outputs["Fac"], bm1.inputs[2])
    bm2 = nt.nodes.new("ShaderNodeMath"); bm2.operation = 'MULTIPLY_ADD'; bm2.inputs[1].default_value = 0.32
    nt.links.new(ns_fine.outputs["Fac"], bm2.inputs[0]); nt.links.new(bm1.outputs["Value"], bm2.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.92; bp.inputs["Distance"].default_value = 0.20
    nt.links.new(bm2.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # Physical Blackbody Cooling Magma Falloff (rich fiery amber-orange -> deep crimson -> black obsidian, ZERO clipped white cracks!)
    z_lava = nt.nodes.new("ShaderNodeMapRange"); z_lava.interpolation_type = 'SMOOTHSTEP'
    z_lava.inputs["From Min"].default_value = -0.11; z_lava.inputs["From Max"].default_value = 0.14
    nt.links.new(sep.outputs["Z"], z_lava.inputs["Value"])
    bb_ramp = nt.nodes.new("ShaderNodeValToRGB")
    bb_ramp.color_ramp.elements[0].position = 0.0;  bb_ramp.color_ramp.elements[0].color = (1.0, 0.38, 0.03, 1.0)
    bb_ramp.color_ramp.elements[1].position = 0.92; bb_ramp.color_ramp.elements[1].color = (0.0, 0.0,  0.0,  1.0)
    b1 = bb_ramp.color_ramp.elements.new(0.28); b1.color = (0.88, 0.11, 0.008, 1.0)
    b2 = bb_ramp.color_ramp.elements.new(0.62); b2.color = (0.28, 0.012, 0.001, 1.0)
    nt.links.new(z_lava.outputs["Result"], bb_ramp.inputs["Fac"])
    n_act = nt.nodes.new("ShaderNodeTexNoise"); n_act.inputs["Scale"].default_value = 0.20; n_act.inputs["Detail"].default_value = 6.0
    nt.links.new(gn.outputs["Position"], n_act.inputs["Vector"])
    act_mr = nt.nodes.new("ShaderNodeMapRange"); act_mr.interpolation_type = 'SMOOTHSTEP'
    act_mr.inputs["From Min"].default_value = 0.28; act_mr.inputs["From Max"].default_value = 0.72
    act_mr.inputs["To Min"].default_value = 1.8; act_mr.inputs["To Max"].default_value = 7.8
    nt.links.new(n_act.outputs["Fac"], act_mr.inputs["Value"])
    nt.links.new(bb_ramp.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(act_mr.outputs["Result"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); terr.data.materials.append(mi)

    # 45 Angular Flat-Topped Fractured Basalt Slabs & Volcanic Shoreline Blocks (ZERO spiky sea-urchin blobs!)
    for idx_b in range(45):
        bx = random.uniform(-13.0, 13.0); by = random.uniform(-5.5, 16.5)
        if abs(bx) < 6.2 and by < 7.5 and random.random() < 0.80: continue
        br = random.uniform(0.18, 0.65)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=br, location=(bx, by, br * 0.16 + 0.12))
        bk = bpy.context.active_object
        bbm = bmesh.new(); bbm.from_mesh(bk.data); sv = Vector((idx_b*2.3, idx_b*1.9, idx_b*3.7))
        for bv in bbm.verts:
            bv.co.x *= (0.76 + 0.36 * abs(mnoise.noise(bv.co * 2.8 + sv)))
            bv.co.y *= (0.76 + 0.36 * abs(mnoise.noise(bv.co * 2.8 + sv + Vector((4,2,1)))))
            bv.co.z = max(-br * 0.45, min(br * 0.32, bv.co.z * (0.48 + 0.25 * abs(mnoise.noise(bv.co * 3.0 + sv)))))
        bmesh.ops.recalc_face_normals(bbm, faces=bbm.faces); bbm.to_mesh(bk.data); bbm.free()
        bk.data.polygons.foreach_set("use_smooth", [False] * len(bk.data.polygons)); bk.data.update()
        bv_b = bk.modifiers.new("BasaltBevel", 'BEVEL'); bv_b.width = br * 0.05; bv_b.segments = 1
        bk.scale = (random.uniform(0.9, 1.6), random.uniform(0.9, 1.6), random.uniform(0.32, 0.60))
        bk.rotation_euler = (random.uniform(-0.15, 0.15), random.uniform(-0.15, 0.15), random.uniform(0, 6.28))
        bk.data.materials.append(mi)

    # Layered Backlit Volumetric Sulfur Plumes & Caldera Haze (wispy turbulent density, NOT uniform orange fog!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 14.0, 3.6))
    mist = bpy.context.active_object; mist.name = "FX_SulfurVolumetricMist"; mist.scale = (56.0, 38.0, 8.2); mist.visible_shadow = False
    mm = bpy.data.materials.new("M_SulfurMist_V10"); mm.use_nodes = True; mnt = mm.node_tree; mnt.nodes.clear()
    mout = mnt.nodes.new("ShaderNodeOutputMaterial"); mvol = mnt.nodes.new("ShaderNodeVolumePrincipled")
    mvol.inputs["Color"].default_value = (0.86, 0.66, 0.44, 1.0); mvol.inputs["Anisotropy"].default_value = 0.62
    mtc = mnt.nodes.new("ShaderNodeTexCoord"); msep = mnt.nodes.new("ShaderNodeSeparateXYZ"); mnt.links.new(mtc.outputs["Generated"], msep.inputs["Vector"])
    hz = mnt.nodes.new("ShaderNodeMapRange"); hz.interpolation_type = 'SMOOTHSTEP'; hz.inputs["From Min"].default_value = 0.85; hz.inputs["From Max"].default_value = 0.06
    mnt.links.new(msep.outputs["Z"], hz.inputs["Value"])
    mn = mnt.nodes.new("ShaderNodeTexNoise"); mn.inputs["Scale"].default_value = 4.5; mn.inputs["Detail"].default_value = 8.0; mn.inputs["Distortion"].default_value = 1.2
    mnt.links.new(mtc.outputs["Generated"], mn.inputs["Vector"])
    mcr = mnt.nodes.new("ShaderNodeValToRGB"); mcr.color_ramp.elements[0].position = 0.35; mcr.color_ramp.elements[0].color = (0,0,0,1); mcr.color_ramp.elements[1].position = 0.80; mcr.color_ramp.elements[1].color = (1,1,1,1)
    mnt.links.new(mn.outputs["Fac"], mcr.inputs["Fac"])
    md1 = mnt.nodes.new("ShaderNodeMath"); md1.operation = 'MULTIPLY'; mnt.links.new(hz.outputs["Result"], md1.inputs[0]); mnt.links.new(mcr.outputs["Color"], md1.inputs[1])
    md2 = mnt.nodes.new("ShaderNodeMath"); md2.operation = 'MULTIPLY'; md2.inputs[1].default_value = 0.032; mnt.links.new(md1.outputs["Value"], md2.inputs[0])
    mnt.links.new(md2.outputs["Value"], mvol.inputs["Density"])
    mnt.links.new(mvol.outputs["Volume"], mout.inputs["Volume"]); mist.data.materials.append(mm)

    for lx, ly, eng in [(-3.0, 2.0, 720.0), (2.5, 6.5, 840.0), (-5.5, 11.5, 680.0), (6.5, 10.5, 640.0)]:
        ll = bpy.data.lights.new(f"LavaGlow_{lx}", type='POINT'); ll.energy = eng; ll.color = (1.0, 0.28, 0.025); ll.shadow_soft_size = 2.8
        lo = bpy.data.objects.new(f"LavaGlow_{lx}", ll); scene.collection.objects.link(lo); lo.location = (lx, ly, 1.55)

    # UNCOMPRESSED NASA HUBBLE WFC3 JUPITER LOOMING BEHIND THE SMOKY NASA-DEM BASALT CALDERA!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=200, ring_count=130, radius=24.0, location=(4.5, 66.0, 17.8))
    jup = bpy.context.active_object; jup.rotation_euler = (math.radians(-16), 0, math.radians(-96)); bpy.ops.object.shade_smooth(); fix_terminator(jup, 0.14)
    mj = bpy.data.materials.new("M_JupiterSky_Hubble_V10"); mj.use_nodes = True; jnt = mj.node_tree; jbs = jnt.nodes.get("Principled BSDF")
    jbs.inputs["Roughness"].default_value = 0.84
    jti = jnt.nodes.new("ShaderNodeTexImage"); jti.image = bpy.data.images.load(f"{ASSETS}/hubble_jupiter_clean.png")
    jhs = jnt.nodes.new("ShaderNodeHueSaturation"); jhs.inputs["Saturation"].default_value = 1.34; jhs.inputs["Value"].default_value = 0.90
    jbc = jnt.nodes.new("ShaderNodeBrightContrast"); jbc.inputs["Bright"].default_value = -0.02; jbc.inputs["Contrast"].default_value = 0.24
    jnt.links.new(jti.outputs["Color"], jhs.inputs["Color"]); jnt.links.new(jhs.outputs["Color"], jbc.inputs["Color"]); jnt.links.new(jbc.outputs["Color"], jbs.inputs["Base Color"])
    jup.data.materials.append(mj)

    aim_sun(scene, "Sun_Io", from_pos=(42.0, -6.0, 16.5), to_pos=(0.0, 14.0, 0.0), energy=7.6, angle_deg=0.53)
    make_area(scene, "Jupiter_SkyBounce", (4.0, 26.0, 16.0), (0.0, 8.0, 1.0), energy=380.0, size=18.0, color=(1.0, 0.82, 0.62), glossy=False)
    target = bpy.data.objects.new("IoTarget", None); target.location = (1.0, 16.0, 4.2); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Io", (-2.2, -9.2, 4.0), (1.0, 16.0, 4.2), lens=34.0, dof_dist=16.5, fstop=4.8); track_to(cam, target)
    cam.location = (-2.2, -9.2, 4.0); cam.keyframe_insert("location", frame=1)
    cam.location = ( 1.8, -7.2, 3.4); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D4_cycles_io_volcanic_caldera", hero_frame=84, f_start=1, f_end=168, mode=mode)

print(f"=== RUNNING 10-FAMILY BLENDER CYCLES V10 MASTER CINEMA PIPELINE ({MODE}) ===")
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
else:
    for code, fn in ALL_SHOTS:
        fn(MODE)
print(f"=== 10-FAMILY BLENDER CYCLES V10 ({MODE}) COMPLETE! ===")
'''

with open(bpy_path, "w") as f:
    f.write(bpy_src)

subprocess.run([BLENDER_BIN, "-b", "--python-exit-code", "1", "-P", bpy_path, "--", MODE], check=True)

# 4. Built-in Automated blender-asset-qa Pixel Telemetry Gate
if MODE != "videos":
    print("\n=== AUTOMATED BLENDER-ASSET-QA PIXEL TELEMETRY (V10) ===")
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
    with open(f"{OUT_STILLS}/qa_telemetry_v10.json", "w") as qf:
        json.dump(qa, qf, indent=2)
print("=== V10 RUN COMPLETE ===")
