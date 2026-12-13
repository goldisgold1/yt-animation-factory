import os, sys, subprocess, re, json
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
MODE = sys.argv[1] if len(sys.argv) > 1 else "stills_all"
WORK = "/content/blender_work"
ASSETS = f"{WORK}/assets"
BLENDER_BIN = "/content/blender-4.3.2-linux-x64/blender"
OUT_ROOT = os.environ.get("DC_OUT_ROOT", "/content/v7_local_out")
OUT_STILLS = f"{OUT_ROOT}/stills"
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(OUT_STILLS, exist_ok=True)

# 1. Pull ALL verified HTTP-200 official NASA GLBs + TRUE 8K planetary maps (zero 404 / zero 403!)
downloads = [
    ("lroc_color_8k.tif",       "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_8k.tif"),
    ("ldem_16_uint.tif",        "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/ldem_16_uint.tif"),
    ("ldem_85s_20m.jp2",        "https://pds-geosciences.wustl.edu/lro/lro-l-lola-3-rdr-v1/lrolol_1xxx/data/lola_gdr/polar/jp2/ldem_85s_20m.jp2"),
    ("nasa_lro.glb",            "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Lunar%20Reconnaissance%20Orbiter%20(A)/Lunar%20Reconnaissance%20Orbiter%20(A).glb"),
    ("voyager.glb",             "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Voyager%20Probe%20(A)/Voyager%20Probe%20(A).glb"),
    ("jwst.glb",                "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/James%20Webb%20Space%20Telescope%20(A)/James%20Webb%20Space%20Telescope%20(A).glb"),
    ("perseverance.glb",        "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Mars%202020%20Perseverance%20Rover/Mars%202020%20Perseverance%20Rover.glb"),
    ("apollo_lm.glb",           "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Apollo%20Lunar%20Module/Apollo%20Lunar%20Module.glb"),
    ("europa_color_4k.jpg",     "https://raw.githubusercontent.com/goldisgold1/yt-animation-factory/niche/dizzy-cosmos/studio/public/spacerace_assets/textures/europa_color_4k.jpg"),
    ("jupiter_8k.jpg",          "https://www.solarsystemscope.com/textures/download/8k_jupiter.jpg"),
    ("earth_8k_day.jpg",        "https://www.solarsystemscope.com/textures/download/8k_earth_daymap.jpg"),
    ("earth_8k_clouds.jpg",     "https://www.solarsystemscope.com/textures/download/8k_earth_clouds.jpg"),
    ("earth_8k_night.jpg",      "https://www.solarsystemscope.com/textures/download/8k_earth_nightmap.jpg"),
    ("earth_8k_spec.tif",       "https://www.solarsystemscope.com/textures/download/8k_earth_specular_map.tif"),
]
for fn, url in downloads:
    dst = f"{ASSETS}/{fn}"
    if not os.path.exists(dst) or os.path.getsize(dst) < 80000:
        print(f">>> Pulling verified 8K/NASA asset {fn} ...")
        subprocess.run(["curl", "-s", "-L", "-A", "Mozilla/5.0", "-o", dst, url], check=True)
        print(f"    Saved {fn}: {os.path.getsize(dst):,} bytes")

# 2. Ensure REAL 20m/pixel NASA Shackleton Crater South Pole Float32 DEM exists (install gdal-bin if missing)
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

bpy_path = f"{WORK}/blender_10families_v7.py"
bpy_src = r'''
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, noise as mnoise

ASSETS = "/content/blender_work/assets"
OUT_ROOT = os.environ.get("DC_OUT_ROOT", "/content/v7_local_out")
OUT_STILLS = f"{OUT_ROOT}/stills"
OUT_VIDEOS = f"{OUT_ROOT}/videos"
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "stills_all"

os.makedirs(OUT_STILLS, exist_ok=True)
os.makedirs(OUT_VIDEOS, exist_ok=True)

def setup_cycles_gpu(samples=128, res_x=1920, res_y=1080, motion_blur=True):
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
    scene.cycles.transparent_max_bounces = 12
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
    return scene

def add_starfield_world(scene, density=460.0, strength=0.60):
    wn = scene.world.node_tree
    bg = wn.nodes.get("Background")
    tc = wn.nodes.new("ShaderNodeTexCoord")
    vor = wn.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = density
    wn.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
    cr = wn.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0;   cr.color_ramp.elements[0].color = (1, 1, 1, 1)
    cr.color_ramp.elements[1].position = 0.022; cr.color_ramp.elements[1].color = (0, 0, 0, 1)
    wn.links.new(vor.outputs["Distance"], cr.inputs["Fac"])
    wn.links.new(cr.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength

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
    cd.clip_start = 0.05; cd.clip_end = 2200.0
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
    # 1. Realistic Crinkled Gold Kapton MLI Foil
    m_kapton = bpy.data.materials.new("M_NASA_GoldKapton_MLI")
    m_kapton.use_nodes = True
    kt = m_kapton.node_tree; kb = kt.nodes.get("Principled BSDF")
    kb.inputs["Base Color"].default_value = (0.86, 0.58, 0.11, 1.0)
    kb.inputs["Metallic"].default_value = 0.95; kb.inputs["Roughness"].default_value = 0.22
    kg = kt.nodes.new("ShaderNodeNewGeometry")
    kv = kt.nodes.new("ShaderNodeTexVoronoi"); kv.inputs["Scale"].default_value = 28.0
    kn = kt.nodes.new("ShaderNodeTexNoise");   kn.inputs["Scale"].default_value = 20.0; kn.inputs["Detail"].default_value = 8.0
    kt.links.new(kg.outputs["Position"], kv.inputs["Vector"])
    kt.links.new(kg.outputs["Position"], kn.inputs["Vector"])
    km = kt.nodes.new("ShaderNodeMath"); km.operation = 'MULTIPLY_ADD'; km.inputs[1].default_value = 0.55
    kt.links.new(kv.outputs["Distance"], km.inputs[0]); kt.links.new(kn.outputs["Fac"], km.inputs[2])
    kbp = kt.nodes.new("ShaderNodeBump"); kbp.inputs["Strength"].default_value = 0.36; kbp.inputs["Distance"].default_value = 0.014
    kt.links.new(km.outputs["Value"], kbp.inputs["Height"])
    kt.links.new(kbp.outputs["Normal"], kb.inputs["Normal"])

    # 2. TRI-AXIS / UV PHOTOVOLTAIC SILICON CELL ARRAY (Crisp deep-navy cells + silver busbars on ANY panel orientation!)
    m_solar = bpy.data.materials.new("M_NASA_SolarCellArray_V7")
    m_solar.use_nodes = True
    st = m_solar.node_tree; sb = st.nodes.get("Principled BSDF")
    sb.inputs["Metallic"].default_value = 0.56; sb.inputs["Roughness"].default_value = 0.15
    sb.inputs["Coat Weight"].default_value = 0.95; sb.inputs["Coat Roughness"].default_value = 0.04
    sg = st.nodes.new("ShaderNodeTexCoord")
    # Use world-scale Object coords projected cleanly across XY + XZ blend so even thin rotated wings show sharp grid!
    sep = st.nodes.new("ShaderNodeSeparateXYZ"); st.links.new(sg.outputs["Object"], sep.inputs["Vector"])
    # Create crisp rectangular silicon cells using repeating cosine/fract grid in X, Y, Z simultaneously!
    def grid_line(sock, freq, width):
        ml = st.nodes.new("ShaderNodeMath"); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = freq; st.links.new(sock, ml.inputs[0])
        fr = st.nodes.new("ShaderNodeMath"); fr.operation = 'FRACT'; st.links.new(ml.outputs["Value"], fr.inputs[0])
        su = st.nodes.new("ShaderNodeMath"); su.operation = 'SUBTRACT'; su.inputs[1].default_value = 0.5; st.links.new(fr.outputs["Value"], su.inputs[0])
        ab = st.nodes.new("ShaderNodeMath"); ab.operation = 'ABSOLUTE'; st.links.new(su.outputs["Value"], ab.inputs[0])
        mr = st.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = 'SMOOTHSTEP'
        mr.inputs["From Min"].default_value = 0.5 - width; mr.inputs["From Max"].default_value = 0.5 - width * 0.25
        st.links.new(ab.outputs["Value"], mr.inputs["Value"])
        return mr.outputs["Result"]
    # Major cell borders + fine busbars across all 3 axes (whichever 2 axes span the wing show razor-sharp solar grid!)
    gx = grid_line(sep.outputs["X"], 22.0, 0.045)
    gy = grid_line(sep.outputs["Y"], 11.0, 0.032)
    gz = grid_line(sep.outputs["Z"], 22.0, 0.045)
    gxy = st.nodes.new("ShaderNodeMath"); gxy.operation = 'MAXIMUM'; st.links.new(gx, gxy.inputs[0]); st.links.new(gy, gxy.inputs[1])
    gall = st.nodes.new("ShaderNodeMath"); gall.operation = 'MAXIMUM'; st.links.new(gxy.outputs["Value"], gall.inputs[0]); st.links.new(gz, gall.inputs[1])
    # Subtle cell-to-cell silicon sheen variation
    ns = st.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 16.0; ns.inputs["Detail"].default_value = 4.0
    st.links.new(sg.outputs["Object"], ns.inputs["Vector"])
    c_cell = st.nodes.new("ShaderNodeMix"); c_cell.data_type = 'RGBA'
    c_cell.inputs[6].default_value = (0.005, 0.016, 0.058, 1.0)
    c_cell.inputs[7].default_value = (0.014, 0.042, 0.135, 1.0)
    st.links.new(ns.outputs["Fac"], c_cell.inputs["Factor"])
    c_fin = st.nodes.new("ShaderNodeMix"); c_fin.data_type = 'RGBA'
    c_fin.inputs[7].default_value = (0.64, 0.72, 0.84, 1.0)  # bright silver micro-busbars
    st.links.new(gall.outputs["Value"], c_fin.inputs["Factor"])
    st.links.new(c_cell.outputs[2], c_fin.inputs[6])
    st.links.new(c_fin.outputs[2], sb.inputs["Base Color"])
    sbp = st.nodes.new("ShaderNodeBump"); sbp.inputs["Strength"].default_value = 0.22; sbp.inputs["Distance"].default_value = 0.004
    st.links.new(gall.outputs["Value"], sbp.inputs["Height"]); st.links.new(sbp.outputs["Normal"], sb.inputs["Normal"])

    # 3. Brushed Aerospace Titanium Alloy
    m_metal = bpy.data.materials.new("M_NASA_TitaniumAlloy")
    m_metal.use_nodes = True
    mb = m_metal.node_tree.nodes.get("Principled BSDF")
    mb.inputs["Base Color"].default_value = (0.72, 0.75, 0.80, 1.0)
    mb.inputs["Metallic"].default_value = 0.86; mb.inputs["Roughness"].default_value = 0.24

    # 4. Authentic JWST Taut Metallic Rose-Silver Silicon-Coated Kapton Sunshield!
    m_sunshield = bpy.data.materials.new("M_JWST_MetallicKaptonShield")
    m_sunshield.use_nodes = True
    sht = m_sunshield.node_tree; shb = sht.nodes.get("Principled BSDF")
    shb.inputs["Base Color"].default_value = (0.78, 0.71, 0.76, 1.0)  # real JWST subtle violet-silver Kapton hue
    shb.inputs["Metallic"].default_value = 0.92; shb.inputs["Roughness"].default_value = 0.21
    shb.inputs["Coat Weight"].default_value = 0.35; shb.inputs["Coat Roughness"].default_value = 0.14
    shg = sht.nodes.new("ShaderNodeNewGeometry")
    shmap = sht.nodes.new("ShaderNodeMapping"); shmap.inputs["Scale"].default_value = (2.2, 8.5, 2.2)
    sht.links.new(shg.outputs["Position"], shmap.inputs["Vector"])
    shn = sht.nodes.new("ShaderNodeTexNoise"); shn.inputs["Scale"].default_value = 5.5; shn.inputs["Detail"].default_value = 8.0; shn.inputs["Roughness"].default_value = 0.55
    sht.links.new(shmap.outputs["Vector"], shn.inputs["Vector"])
    shw = sht.nodes.new("ShaderNodeTexWave"); shw.wave_type = 'BANDS'; shw.inputs["Scale"].default_value = 3.5; shw.inputs["Distortion"].default_value = 3.2
    sht.links.new(shmap.outputs["Vector"], shw.inputs["Vector"])
    shm = sht.nodes.new("ShaderNodeMath"); shm.operation = 'MULTIPLY_ADD'; shm.inputs[1].default_value = 0.45
    sht.links.new(shw.outputs["Fac"], shm.inputs[0]); sht.links.new(shn.outputs["Fac"], shm.inputs[2])
    shbp = sht.nodes.new("ShaderNodeBump"); shbp.inputs["Strength"].default_value = 0.18; shbp.inputs["Distance"].default_value = 0.012
    sht.links.new(shm.outputs["Value"], shbp.inputs["Height"]); sht.links.new(shbp.outputs["Normal"], shb.inputs["Normal"])

    # 5. Blazing Polished Gold-Coated Beryllium JWST Primary Mirror
    m_mirror = bpy.data.materials.new("M_JWST_GoldMirror")
    m_mirror.use_nodes = True
    mrb = m_mirror.node_tree.nodes.get("Principled BSDF")
    mrb.inputs["Base Color"].default_value = (1.0, 0.74, 0.12, 1.0)
    mrb.inputs["Metallic"].default_value = 1.0; mrb.inputs["Roughness"].default_value = 0.06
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
        for m in meshes:
            for idx, slot in enumerate(m.material_slots):
                orig = slot.material
                cname = (orig.name.lower() if orig else "") + " " + m.name.lower()
                r, g, b = 0.5, 0.5, 0.5
                if orig and orig.use_nodes:
                    bs = orig.node_tree.nodes.get("Principled BSDF")
                    if bs:
                        c = bs.inputs["Base Color"].default_value
                        r, g, b = c[0], c[1], c[2]
                if is_jwst and ("shield" in cname or "kapton" in cname or "membrane" in cname or "layer" in cname or (r > 0.45 and g > 0.45 and b > 0.45 and abs(r-b) < 0.12)):
                    m.data.materials[idx] = m_sunshield
                elif ("mirror" in cname or "primary" in cname or "hex" in cname):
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

def make_navy_blueprint_backdrop(scene, loc=(0, 8.0, 0), rot=(math.radians(90), 0, 0), size=44.0, grid_scale=1.1, fade_max=11.0, emit_max=0.22):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
    pl = bpy.context.active_object; pl.name = "SM_TechGridBackdrop"; pl.visible_shadow = False
    ms = bpy.data.materials.new("M_TechGridBackdrop"); ms.use_nodes = True; nt = ms.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.002, 0.006, 0.014, 1.0)
    bs.inputs["Roughness"].default_value = 0.92; bs.inputs["Specular IOR Level"].default_value = 0.02
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    def axis_line(val_out):
        sc = nt.nodes.new("ShaderNodeMath"); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = grid_scale; nt.links.new(val_out, sc.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = 'FRACT'; nt.links.new(sc.outputs["Value"], fr.inputs[0])
        sb = nt.nodes.new("ShaderNodeMath"); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = 0.5; nt.links.new(fr.outputs["Value"], sb.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = 'ABSOLUTE'; nt.links.new(sb.outputs["Value"], ab.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs["From Min"].default_value = 0.484; mr.inputs["From Max"].default_value = 0.496
        nt.links.new(ab.outputs["Value"], mr.inputs["Value"])
        return mr.outputs["Result"]
    gx = axis_line(sep.outputs["X"]); gy = axis_line(sep.outputs["Y"])
    gmax = nt.nodes.new("ShaderNodeMath"); gmax.operation = 'MAXIMUM'; nt.links.new(gx, gmax.inputs[0]); nt.links.new(gy, gmax.inputs[1])
    rdist = nt.nodes.new("ShaderNodeVectorMath"); rdist.operation = 'LENGTH'; nt.links.new(tc.outputs["Object"], rdist.inputs[0])
    rfade = nt.nodes.new("ShaderNodeMapRange"); rfade.interpolation_type = 'SMOOTHSTEP'
    rfade.inputs["From Min"].default_value = fade_max; rfade.inputs["From Max"].default_value = 1.5
    rfade.inputs["To Min"].default_value = 0.0; rfade.inputs["To Max"].default_value = emit_max
    nt.links.new(rdist.outputs["Value"], rfade.inputs["Value"])
    gmul = nt.nodes.new("ShaderNodeMath"); gmul.operation = 'MULTIPLY'
    nt.links.new(gmax.outputs["Value"], gmul.inputs[0]); nt.links.new(rfade.outputs["Result"], gmul.inputs[1])
    bs.inputs["Emission Color"].default_value = (0.14, 0.42, 0.78, 1.0)
    nt.links.new(gmul.outputs["Value"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); pl.data.materials.append(ms)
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
# V7 FAMILY 1 (A1): 16-BIT LOLA MOON TERMINATOR - 60% BALANCED FRAME + MICRO-REGOLITH GRAIN + EARTHSHINE!
# ==============================================================================
def build_A1_moon_terminator(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 64)
    add_starfield_world(scene, density=520.0, strength=0.45)
    scene.cycles.feature_set = 'EXPERIMENTAL'; scene.cycles.dicing_rate = 1.0
    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=140, radius=2.6, location=(0,0,0))
    moon = bpy.context.active_object; moon.name = "SM_NASA_Moon_Cycles"; bpy.ops.object.shade_smooth()
    sub = moon.modifiers.new("AdaptiveSub", 'SUBSURF'); sub.subdivision_type = 'CATMULL_CLARK'; sub.levels = 2; sub.render_levels = 3
    if hasattr(moon.cycles, "use_adaptive_subdivision"):
        moon.cycles.use_adaptive_subdivision = True; moon.cycles.dicing_rate = 1.0
    mat = bpy.data.materials.new("M_NASA_LRO_LOLA_Moon_V7"); mat.use_nodes = True; mat.cycles.displacement_method = 'BOTH'
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.96; bsdf.inputs["Specular IOR Level"].default_value = 0.06
    tex_col = nt.nodes.new("ShaderNodeTexImage"); img_col = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); img_col.colorspace_settings.name = 'sRGB'; tex_col.image = img_col
    nt.links.new(tex_col.outputs["Color"], bsdf.inputs["Base Color"])
    tex_dem = nt.nodes.new("ShaderNodeTexImage"); img_dem = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); img_dem.colorspace_settings.name = 'Non-Color'; tex_dem.image = img_dem
    disp = nt.nodes.new("ShaderNodeDisplacement"); disp.inputs["Midlevel"].default_value = 0.5; disp.inputs["Scale"].default_value = 0.088
    nt.links.new(tex_dem.outputs["Color"], disp.inputs["Height"])
    # High-frequency micro-regolith grain bump so close-up craters show powdery lunar dust texture!
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n_grain = nt.nodes.new("ShaderNodeTexNoise"); n_grain.inputs["Scale"].default_value = 185.0; n_grain.inputs["Detail"].default_value = 12.0; n_grain.inputs["Roughness"].default_value = 0.78
    nt.links.new(gn.outputs["Position"], n_grain.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.34; bp.inputs["Distance"].default_value = 0.008
    nt.links.new(n_grain.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"]); nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
    moon.data.materials.append(mat)
    aim_sun(scene, "Sun_Solar", from_pos=(-14.0, -4.8, 2.4), to_pos=(0, 0, 0), energy=6.8, angle_deg=0.53)
    # Subtle cool Earthshine breathing into the dark lunar hemisphere so right half isn't dead #000000
    make_area(scene, "Earthshine_Subtle", (8.0, -4.0, 2.0), (0, 0, 0), energy=4.5, size=8.0, color=(0.45, 0.70, 1.0), glossy=False)
    target = bpy.data.objects.new("CamTarget", None); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Moon", (0.2, -8.2, 0.0), (0, 0, 0), lens=48.0); track_to(cam, target)
    moon.rotation_euler = (math.radians(14), 0, math.radians(-110)); moon.keyframe_insert("rotation_euler", frame=1)
    moon.rotation_euler = (math.radians(22), 0, math.radians(-92));  moon.keyframe_insert("rotation_euler", frame=186); set_bezier(moon)
    cam.location = (0.2, -8.2, 0.0); cam.keyframe_insert("location", frame=1)
    cam.location = (0.7, -5.8, -0.35); cam.keyframe_insert("location", frame=90)
    cam.location = (0.6, -4.4, -0.95); cam.keyframe_insert("location", frame=186); set_bezier(cam)
    target.location = (0.15, 0.0, 0.0); target.keyframe_insert("location", frame=1)
    target.location = (-0.55, 0.0, -0.62); target.keyframe_insert("location", frame=186); set_bezier(target)
    render_shot(scene, "A1_cycles_moon_terminator", hero_frame=138, f_start=1, f_end=186, mode=mode)

# ==============================================================================
# V7 FAMILY 2 (A2): 20M/PX SHACKLETON DEM - CATMULL-CLARK SMOOTHED + MICRO-REGOLITH + HOLOGRAPHIC LIDAR BATHYMETRY!
# ==============================================================================
def build_A2_shackleton_real_dem(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 64)
    scene.view_settings.exposure = 0.06
    terr, z_min, z_max = build_real_dem_mesh(scene, "SM_Real_NASA_Shackleton_DEM", f"{ASSETS}/shackleton_real_dem_400.npy", size=54.0, height_scale=7.4)
    # Catmull-Clark Subdivision eliminates 100% of 20m DEM stair-stepping & ridge polygon faceting!
    sub = terr.modifiers.new("SmoothDEM", 'SUBSURF'); sub.subdivision_type = 'CATMULL_CLARK'; sub.levels = 2; sub.render_levels = 2

    mat = bpy.data.materials.new("M_RealDEM_Shackleton_V7"); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.95; bsdf.inputs["Specular IOR Level"].default_value = 0.06
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    n_macro = nt.nodes.new("ShaderNodeTexNoise"); n_macro.inputs["Scale"].default_value = 0.65; n_macro.inputs["Detail"].default_value = 12.0; n_macro.inputs["Roughness"].default_value = 0.68
    n_micro = nt.nodes.new("ShaderNodeTexNoise"); n_micro.inputs["Scale"].default_value = 11.5; n_micro.inputs["Detail"].default_value = 14.0; n_micro.inputs["Roughness"].default_value = 0.76
    n_dust  = nt.nodes.new("ShaderNodeTexNoise"); n_dust.inputs["Scale"].default_value  = 46.0; n_dust.inputs["Detail"].default_value  = 8.0;  n_dust.inputs["Roughness"].default_value  = 0.72
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 3.2
    for nd in (n_macro, n_micro, n_dust, vor):
        nt.links.new(geom.outputs["Position"], nd.inputs["Vector"])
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

    # Soft Holographic LOLA LiDAR Bathymetry Glow + Crisp Elevation Contours CLAMPED strictly inside Shackleton Pit!
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
    mult = nt.nodes.new("ShaderNodeMath"); mult.operation = 'MULTIPLY'; mult.inputs[1].default_value = 2.6; nt.links.new(sep.outputs["Z"], mult.inputs[0])
    frac = nt.nodes.new("ShaderNodeMath"); frac.operation = 'FRACT'; nt.links.new(mult.outputs["Value"], frac.inputs[0])
    subh = nt.nodes.new("ShaderNodeMath"); subh.operation = 'SUBTRACT'; subh.inputs[1].default_value = 0.5; nt.links.new(frac.outputs["Value"], subh.inputs[0])
    absd = nt.nodes.new("ShaderNodeMath"); absd.operation = 'ABSOLUTE'; nt.links.new(subh.outputs["Value"], absd.inputs[0])
    lmask = nt.nodes.new("ShaderNodeMapRange"); lmask.interpolation_type = 'SMOOTHSTEP'; lmask.inputs["From Min"].default_value = 0.478; lmask.inputs["From Max"].default_value = 0.496
    nt.links.new(absd.outputs["Value"], lmask.inputs["Value"])
    # Subtle soft icy-blue depth projection floor glow + bright elevation rings
    pit_mask = nt.nodes.new("ShaderNodeMapRange"); pit_mask.interpolation_type = 'SMOOTHSTEP'
    pit_mask.inputs["From Min"].default_value = z_min + (z_max - z_min) * 0.48
    pit_mask.inputs["From Max"].default_value = z_min + (z_max - z_min) * 0.08
    pit_mask.inputs["To Min"].default_value = 0.0; pit_mask.inputs["To Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], pit_mask.inputs["Value"])
    xy_pos = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], xy_pos.inputs["X"]); nt.links.new(sep.outputs["Y"], xy_pos.inputs["Y"])
    rdist = nt.nodes.new("ShaderNodeVectorMath"); rdist.operation = 'DISTANCE'; rdist.inputs[1].default_value = (3.5, 6.5, 0.0)
    nt.links.new(xy_pos.outputs["Vector"], rdist.inputs[0])
    rmask = nt.nodes.new("ShaderNodeMapRange"); rmask.interpolation_type = 'SMOOTHSTEP'
    rmask.inputs["From Min"].default_value = 11.2; rmask.inputs["From Max"].default_value = 7.2
    nt.links.new(rdist.outputs["Value"], rmask.inputs["Value"])
    # Combine crisp contour line (0.85) + subtle holographic ice-trap floor wash (0.08)
    l_plus = nt.nodes.new("ShaderNodeMath"); l_plus.operation = 'MULTIPLY_ADD'; l_plus.inputs[1].default_value = 0.85; l_plus.inputs[2].default_value = 0.065
    nt.links.new(lmask.outputs["Result"], l_plus.inputs[0])
    em1 = nt.nodes.new("ShaderNodeMath"); em1.operation = 'MULTIPLY'
    nt.links.new(l_plus.outputs["Value"], em1.inputs[0]); nt.links.new(pit_mask.outputs["Result"], em1.inputs[1])
    emit = nt.nodes.new("ShaderNodeMath"); emit.operation = 'MULTIPLY'
    nt.links.new(em1.outputs["Value"], emit.inputs[0]); nt.links.new(rmask.outputs["Result"], emit.inputs[1])
    bsdf.inputs["Emission Color"].default_value = (0.10, 0.68, 1.0, 1.0)
    nt.links.new(emit.outputs["Value"], bsdf.inputs["Emission Strength"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    terr.data.materials.append(mat)

    aim_sun(scene, "Sun_SouthPole_Graze", from_pos=(-34.0, -10.0, 6.4), to_pos=(1.0, 3.0, -1.0), energy=8.6, angle_deg=0.53)
    target = bpy.data.objects.new("CraterTarget", None); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Crater", (-3.5, -24.0, 16.5), (0.8, 3.2, -1.2), lens=36.0, dof_dist=26.5, fstop=5.0)
    track_to(cam, target)
    cam.location = (-5.0, -25.5, 17.5); cam.keyframe_insert("location", frame=1)
    cam.location = (-1.5, -16.5, 11.8); cam.keyframe_insert("location", frame=214); set_bezier(cam)
    target.location = (0.8, 3.2, -1.2); target.keyframe_insert("location", frame=1)
    target.location = (1.6, 5.2, -1.8); target.keyframe_insert("location", frame=214); set_bezier(target)
    render_shot(scene, "A2_cycles_shackleton_real_dem", hero_frame=105, f_start=1, f_end=214, mode=mode)

# ==============================================================================
# V7 FAMILY 3 (B1): NASA LRO .GLB - CRISP SILICON CELL SOLAR WINGS + TRUE DISPLACED 8K LUNAR LIMB + BOUNCE!
# ==============================================================================
def build_B1_nasa_lro_flyby(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=420.0, strength=0.50)
    scene.cycles.feature_set = 'EXPERIMENTAL'; scene.cycles.dicing_rate = 1.2
    bpy.ops.mesh.primitive_uv_sphere_add(segments=200, ring_count=128, radius=18.0, location=(0, 7.5, -19.8))
    moon = bpy.context.active_object; moon.name = "SM_LunarLimb_8K"; bpy.ops.object.shade_smooth()
    sub = moon.modifiers.new("SubMoon", 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    m_moon = bpy.data.materials.new("M_MoonLimb_V7"); m_moon.use_nodes = True; m_moon.cycles.displacement_method = 'BOTH'
    nt = m_moon.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.96; bsdf.inputs["Specular IOR Level"].default_value = 0.05
    tc = nt.nodes.new("ShaderNodeTexImage"); tc.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif")
    # Crisp cool lunar grey contrast (eliminates warm beige wash!)
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.15; hs.inputs["Value"].default_value = 0.85
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Bright"].default_value = -0.02; bc.inputs["Contrast"].default_value = 0.18
    nt.links.new(tc.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bsdf.inputs["Base Color"])
    td = nt.nodes.new("ShaderNodeTexImage"); img_d = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); img_d.colorspace_settings.name = 'Non-Color'; td.image = img_d
    disp = nt.nodes.new("ShaderNodeDisplacement"); disp.inputs["Midlevel"].default_value = 0.5; disp.inputs["Scale"].default_value = 0.28
    nt.links.new(td.outputs["Color"], disp.inputs["Height"])
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    nm = nt.nodes.new("ShaderNodeTexNoise"); nm.inputs["Scale"].default_value = 38.0; nm.inputs["Detail"].default_value = 12.0; nm.inputs["Roughness"].default_value = 0.74
    nt.links.new(gn.outputs["Position"], nm.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.55; bp.inputs["Distance"].default_value = 0.08
    nt.links.new(nm.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"]); nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
    moon.data.materials.append(m_moon)

    lro_root = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 2.6, "LRO", upgrade_pbr=True)
    aim_sun(scene, "Sun_Space", from_pos=(-18.0, -5.5, 4.2), to_pos=(0, 0, -2.0), energy=7.6, angle_deg=0.53)
    # Crisp Earthshine cool rim + subtle lunar-albedo under-bounce so LRO's shadow-side instruments separate cleanly!
    make_area(scene, "Earthshine_Rim", (5.5, 2.8, 2.8), (0, 0, 0.4), energy=42.0, size=4.5, color=(0.56, 0.78, 1.0))
    make_area(scene, "Lunar_Albedo_Bounce", (0.5, -1.5, -2.2), (0, 0, 0.5), energy=55.0, size=6.0, color=(0.82, 0.84, 0.88))
    target = bpy.data.objects.new("LRO_Target", None); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_LRO", (0.7, -5.6, 1.25), (0, 0, 0.25), lens=48.0, dof_dist=5.7, fstop=5.0); track_to(cam, target)
    lro_root.location = (-1.4, 0.4, 0.72); lro_root.keyframe_insert("location", frame=1)
    lro_root.location = (1.1, -0.3, 0.28); lro_root.keyframe_insert("location", frame=168)
    lro_root.rotation_euler = (math.radians(16), math.radians(-18), math.radians(28)); lro_root.keyframe_insert("rotation_euler", frame=1)
    lro_root.rotation_euler = (math.radians(24), math.radians(-8),  math.radians(52)); lro_root.keyframe_insert("rotation_euler", frame=168); set_bezier(lro_root)
    target.location = (-0.8, 0.2, 0.55); target.keyframe_insert("location", frame=1)
    target.location = (0.6, -0.1, 0.25); target.keyframe_insert("location", frame=168); set_bezier(target)
    render_shot(scene, "B1_cycles_nasa_lro_flyby", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V7 FAMILY 4 (B2): TRUE 8K JUNO-GRADE JUPITER GRS + SOFT LIMB SCATTER + EUROPA ICE-CRACK NORMAL + JUPITER-SHINE!
# ==============================================================================
def build_B2_jupiter_system(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=460.0, strength=0.72)
    sun_dir = Vector((26.0, 9.5, 4.2)).normalized()

    # Massive 8K Jupiter with centered swirling Great Red Spot in upper-right + soft Fresnel atmospheric limb scatter!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=200, ring_count=140, radius=7.4, location=(-2.2, 5.5, 1.55))
    jup = bpy.context.active_object; jup.name = "Jupiter_8K"; bpy.ops.object.shade_smooth()
    mj = bpy.data.materials.new("M_Jupiter_8K_V7"); mj.use_nodes = True; nt = mj.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.84; bs.inputs["Specular IOR Level"].default_value = 0.05
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(f"{ASSETS}/jupiter_8k.jpg")
    # Rich Hubble/Juno terracotta & ivory cloud contrast
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.32; hs.inputs["Value"].default_value = 0.90
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Bright"].default_value = -0.04; bc.inputs["Contrast"].default_value = 0.22
    nt.links.new(ti.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bs.inputs["Base Color"])
    # Subtle cloud-band bump relief
    bpj = nt.nodes.new("ShaderNodeBump"); bpj.inputs["Strength"].default_value = 0.14; bpj.inputs["Distance"].default_value = 0.02
    nt.links.new(ti.outputs["Color"], bpj.inputs["Height"]); nt.links.new(bpj.outputs["Normal"], bs.inputs["Normal"])
    # Integrated atmospheric Rayleigh/amber limb scatter on sunlit right edge (ZERO seam gap!)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.24
    lcr = nt.nodes.new("ShaderNodeValToRGB")
    lcr.color_ramp.elements[0].position = 0.56; lcr.color_ramp.elements[0].color = (0,0,0,1)
    lcr.color_ramp.elements[1].position = 0.99; lcr.color_ramp.elements[1].color = (0.76, 0.86, 1.0, 1)
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    dt = nt.nodes.new("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = tuple(sun_dir)
    nt.links.new(gn.outputs["Normal"], dt.inputs[0])
    dm = nt.nodes.new("ShaderNodeMapRange"); dm.inputs["From Min"].default_value = 0.0; dm.inputs["From Max"].default_value = 0.55; dm.inputs["To Min"].default_value = 0.0; dm.inputs["To Max"].default_value = 1.35
    nt.links.new(dt.outputs["Value"], dm.inputs["Value"])
    nt.links.new(lw.outputs["Facing"], lcr.inputs["Fac"])
    nt.links.new(lcr.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(dm.outputs["Result"], bs.inputs["Emission Strength"])
    jup.data.materials.append(mj)

    # Outer ultra-feathered translucent atmospheric halo shell (peaks cleanly at limb and fades to 0 at outer boundary!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=100, radius=7.52, location=(-2.2, 5.5, 1.55))
    jh = bpy.context.active_object; jh.name = "Jupiter_Halo"; bpy.ops.object.shade_smooth(); jh.visible_shadow = False
    mh = bpy.data.materials.new("M_JupHalo_V7"); mh.use_nodes = True; hnt = mh.node_tree; hnt.nodes.clear()
    hout = hnt.nodes.new("ShaderNodeOutputMaterial"); htr = hnt.nodes.new("ShaderNodeBsdfTransparent")
    hem = hnt.nodes.new("ShaderNodeEmission"); hem.inputs["Color"].default_value = (0.74, 0.84, 1.0, 1.0); hem.inputs["Strength"].default_value = 1.6
    hlw = hnt.nodes.new("ShaderNodeLayerWeight"); hlw.inputs["Blend"].default_value = 0.16
    # Bell curve: 0 in center -> peak at 0.84 -> 0 at 1.0 extreme outer rim (soft feathered scatter, ZERO hard edge!)
    hcr = hnt.nodes.new("ShaderNodeValToRGB")
    hcr.color_ramp.elements[0].position = 0.65; hcr.color_ramp.elements[0].color = (0,0,0,1)
    hcr.color_ramp.elements[1].position = 1.00; hcr.color_ramp.elements[1].color = (0,0,0,1)
    he_pk = hcr.color_ramp.elements.new(0.86); he_pk.color = (0.34, 0.34, 0.34, 1)
    hgn = hnt.nodes.new("ShaderNodeNewGeometry")
    hdt = hnt.nodes.new("ShaderNodeVectorMath"); hdt.operation = 'DOT_PRODUCT'; hdt.inputs[1].default_value = tuple(sun_dir)
    hnt.links.new(hgn.outputs["Normal"], hdt.inputs[0])
    hday = hnt.nodes.new("ShaderNodeMapRange"); hday.inputs["From Min"].default_value = 0.05; hday.inputs["From Max"].default_value = 0.55; hday.inputs["To Min"].default_value = 0.0; hday.inputs["To Max"].default_value = 1.0
    hnt.links.new(hdt.outputs["Value"], hday.inputs["Value"])
    hmul = hnt.nodes.new("ShaderNodeMath"); hmul.operation = 'MULTIPLY'
    hnt.links.new(hlw.outputs["Facing"], hcr.inputs["Fac"])
    hnt.links.new(hcr.outputs["Color"], hmul.inputs[0]); hnt.links.new(hday.outputs["Result"], hmul.inputs[1])
    hmix = hnt.nodes.new("ShaderNodeMixShader")
    hnt.links.new(hmul.outputs["Value"], hmix.inputs["Fac"]); hnt.links.new(htr.outputs["BSDF"], hmix.inputs[1]); hnt.links.new(hem.outputs["Emission"], hmix.inputs[2])
    hnt.links.new(hmix.outputs["Shader"], hout.inputs["Surface"]); jh.data.materials.append(mh)

    # Crisp 4K Europa with DEEP ice-crack normal relief, specular ice roughness modulation, and warm JUPITER-SHINE bounce!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=1.10, location=(0.20, -5.2, -1.25))
    eur = bpy.context.active_object; eur.name = "Europa_Hero"; bpy.ops.object.shade_smooth(); eur.visible_shadow = False
    me = bpy.data.materials.new("M_Europa_V7"); me.use_nodes = True; ent = me.node_tree; ebs = ent.nodes.get("Principled BSDF")
    ebs.inputs["Specular IOR Level"].default_value = 0.34; ebs.inputs["Coat Weight"].default_value = 0.32; ebs.inputs["Coat Roughness"].default_value = 0.18
    eti = ent.nodes.new("ShaderNodeTexImage"); eti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg")
    ebc = ent.nodes.new("ShaderNodeBrightContrast"); ebc.inputs["Bright"].default_value = -0.02; ebc.inputs["Contrast"].default_value = 0.16
    ent.links.new(eti.outputs["Color"], ebc.inputs["Color"]); ent.links.new(ebc.outputs["Color"], ebs.inputs["Base Color"])
    # Modulate ice roughness (bright fresh ice = glossy 0.22, dark reddish lineae cracks = rough 0.62)
    erm = ent.nodes.new("ShaderNodeMapRange"); erm.inputs["From Min"].default_value = 0.25; erm.inputs["From Max"].default_value = 0.85
    erm.inputs["To Min"].default_value = 0.62; erm.inputs["To Max"].default_value = 0.22
    ent.links.new(eti.outputs["Color"], erm.inputs["Value"]); ent.links.new(erm.outputs["Result"], ebs.inputs["Roughness"])
    # Deep multi-scale ice fracture bump (lineae + fine crystalline noise!)
    egn = ent.nodes.new("ShaderNodeNewGeometry"); ens = ent.nodes.new("ShaderNodeTexNoise"); ens.inputs["Scale"].default_value = 32.0; ens.inputs["Detail"].default_value = 10.0
    ent.links.new(egn.outputs["Position"], ens.inputs["Vector"])
    eh = ent.nodes.new("ShaderNodeMath"); eh.operation = 'MULTIPLY_ADD'; eh.inputs[1].default_value = 0.20
    ent.links.new(ens.outputs["Fac"], eh.inputs[0]); ent.links.new(eti.outputs["Color"], eh.inputs[2])
    ebp = ent.nodes.new("ShaderNodeBump"); ebp.inputs["Strength"].default_value = 0.58; ebp.inputs["Distance"].default_value = 0.025
    ent.links.new(eh.outputs["Value"], ebp.inputs["Height"]); ent.links.new(ebp.outputs["Normal"], ebs.inputs["Normal"])
    eur.data.materials.append(me)

    # Hard right solar key + WARM ORANGE-TAN JUPITER-SHINE BOUNCE lighting Europa's night hemisphere (ZERO crushed black side!)
    aim_sun(scene, "Sun_Jupiter", from_pos=(26.0, 9.5, 4.2), to_pos=(-1.0, 2.0, 0.0), energy=8.4, angle_deg=0.5)
    make_area(scene, "Jupiter_Shine_Bounce", (-2.2, 0.5, 0.6), (0.20, -5.2, -1.25), energy=65.0, size=7.5, color=(1.0, 0.76, 0.50), glossy=False)

    cam = make_cam(scene, "Cam_Jup", (0.4, -26.5, 0.25), (0.15, 1.0, -0.05), lens=85.0)
    cam.location = (0.4, -26.5, 0.25); cam.keyframe_insert("location", frame=1)
    cam.location = (0.9, -23.8, 0.10); cam.keyframe_insert("location", frame=168); set_bezier(cam)

    # Negative X tilt (-18 deg) lifts the MASSIVE Southern Great Red Spot prominently into the sunlit upper-center above Europa!
    jup.rotation_euler = (math.radians(-18), 0, math.radians(-30)); jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (math.radians(-18), 0, math.radians(-16)); jup.keyframe_insert("rotation_euler", frame=168); set_bezier(jup)
    eur.rotation_euler = (0, 0, math.radians(-65)); eur.keyframe_insert("rotation_euler", frame=1)
    eur.rotation_euler = (0, 0, math.radians(-37)); eur.keyframe_insert("rotation_euler", frame=168); set_bezier(eur)
    render_shot(scene, "B2_cycles_jupiter_moons", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V7 FAMILY 5 (C1): GEOLOGICAL 3D EUROPA CUTAWAY ON DARK-NAVY TECH GRID (WHOLE SPHERICAL CRACKED CORE!)
# Modeled directly against competitor 02_3D_cutaway_on_navy_grid_04.png (ZERO smooth glass CAD / ZERO triangle core!)
# ==============================================================================
def build_C1_europa_cutaway(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    make_navy_blueprint_backdrop(scene, loc=(0.0, 12.0, -0.4), rot=(math.radians(90), 0, 0), size=48.0, grid_scale=0.95, fade_max=14.0, emit_max=0.22)

    def make_geo_cut_mat(name, col1, col2, col3, rough, bump_str, n_scale, vor_scale, emit_str=0.0, coat=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = rough; bs.inputs["Specular IOR Level"].default_value = 0.22
        if coat > 0: bs.inputs["Coat Weight"].default_value = coat; bs.inputs["Coat Roughness"].default_value = 0.12
        gn = nt.nodes.new("ShaderNodeNewGeometry")
        ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = n_scale; ns.inputs["Detail"].default_value = 14.0; ns.inputs["Roughness"].default_value = 0.78
        vr = nt.nodes.new("ShaderNodeTexVoronoi"); vr.feature = 'DISTANCE_TO_EDGE'; vr.inputs["Scale"].default_value = vor_scale
        nt.links.new(gn.outputs["Position"], ns.inputs["Vector"]); nt.links.new(gn.outputs["Position"], vr.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.18; cr.color_ramp.elements[0].color = (*col1, 1.0)
        cr.color_ramp.elements[1].position = 0.82; cr.color_ramp.elements[1].color = (*col3, 1.0)
        em_m = cr.color_ramp.elements.new(0.50); em_m.color = (*col2, 1.0)
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
        # Intense geological granular fracture relief
        mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.42
        nt.links.new(vr.outputs["Distance"], mh.inputs[0]); nt.links.new(ns.outputs["Fac"], mh.inputs[2])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.055
        nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        if emit_str > 0:
            nt.links.new(cr.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emit_str
        return m

    # Crisp 4K Europa outer ice crust with deep fracture bump
    m_ice_ext = bpy.data.materials.new("M_Europa_Ext4K_V7"); m_ice_ext.use_nodes = True; nt = m_ice_ext.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.42; bs.inputs["Specular IOR Level"].default_value = 0.24
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg")
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Contrast"].default_value = 0.18
    nt.links.new(ti.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.48; bp.inputs["Distance"].default_value = 0.025
    nt.links.new(ti.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # Granular crystalline ice crust cut face, deep sapphire caustic subsurface ocean, rugged silicate mantle
    m_ice_cut = make_geo_cut_mat("M_Cut_IceCrust_V7", (0.58, 0.78, 0.94), (0.82, 0.92, 0.98), (0.96, 0.99, 1.0), 0.36, 0.72, 16.0, 12.0, emit_str=0.04, coat=0.45)
    m_ocean   = make_geo_cut_mat("M_Cut_Ocean_V7",    (0.008, 0.10, 0.32),(0.02, 0.32, 0.74), (0.08, 0.62, 0.96), 0.18, 0.32, 9.5,  5.5,  emit_str=0.22, coat=0.75)
    m_mantle  = make_geo_cut_mat("M_Cut_Mantle_V7",   (0.06, 0.04, 0.03), (0.22, 0.12, 0.06), (0.44, 0.26, 0.14), 0.88, 0.95, 14.0, 10.0)

    # WHOLE INTACT SPHERICAL VOLCANIC-SILICATE CORE WITH GLOWING MAGMA FISSURES (ZERO awkward flat triangle!)
    m_core = bpy.data.materials.new("M_WholeCrackedCore_V7"); m_core.use_nodes = True; cnt = m_core.node_tree; cbs = cnt.nodes.get("Principled BSDF")
    cbs.inputs["Base Color"].default_value = (0.08, 0.04, 0.025, 1.0); cbs.inputs["Roughness"].default_value = 0.72
    cgn = cnt.nodes.new("ShaderNodeNewGeometry")
    cn = cnt.nodes.new("ShaderNodeTexNoise"); cn.inputs["Scale"].default_value = 6.5; cn.inputs["Detail"].default_value = 12.0
    cv = cnt.nodes.new("ShaderNodeTexVoronoi"); cv.feature = 'DISTANCE_TO_EDGE'; cv.inputs["Scale"].default_value = 5.5
    cnt.links.new(cgn.outputs["Position"], cn.inputs["Vector"]); cnt.links.new(cgn.outputs["Position"], cv.inputs["Vector"])
    ccr = cnt.nodes.new("ShaderNodeValToRGB")
    ccr.color_ramp.elements[0].position = 0.0;   ccr.color_ramp.elements[0].color = (1.0, 0.90, 0.42, 1.0)
    ccr.color_ramp.elements[1].position = 0.16;  ccr.color_ramp.elements[1].color = (0.0, 0.0,  0.0,  1.0)
    ce1 = ccr.color_ramp.elements.new(0.055); ce1.color = (1.0, 0.32, 0.02, 1.0)
    cnt.links.new(cv.outputs["Distance"], ccr.inputs["Fac"])
    cnt.links.new(ccr.outputs["Color"], cbs.inputs["Emission Color"]); cbs.inputs["Emission Strength"].default_value = 9.5
    cbp = cnt.nodes.new("ShaderNodeBump"); cbp.inputs["Strength"].default_value = 0.85; cbp.inputs["Distance"].default_value = 0.04
    cnt.links.new(cn.outputs["Fac"], cbp.inputs["Height"]); cnt.links.new(cbp.outputs["Normal"], cbs.inputs["Normal"])

    # Build 3 concentric 90-deg wedge-cut outer shells + 1 WHOLE UNCUT spherical core nested cleanly inside!
    def make_cut_shell(name, rad, ext_mat, cut_mat, cut_offset=0.0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=110, radius=rad, location=(0,0,0))
        ob = bpy.context.active_object; ob.name = name; bpy.ops.object.shade_smooth(); ob.data.materials.append(ext_mat)
        # Stepped radial cutaway offset creates crisp physical layer ledges between Crust -> Ocean -> Mantle!
        bpy.ops.mesh.primitive_cube_add(size=6.0, location=(3.0 + cut_offset, -3.0 - cut_offset, 3.0 + cut_offset))
        cut_obj = bpy.context.active_object; cut_obj.name = name + "_Cutter"; cut_obj.data.materials.append(cut_mat)
        cut_obj.hide_render = True; cut_obj.hide_viewport = True; ob.data.materials.append(cut_mat)
        b = ob.modifiers.new("WedgeCut", 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.object = cut_obj
        return ob

    s_ice = make_cut_shell("Europa_IceCrust", 2.58, m_ice_ext, m_ice_cut, cut_offset=0.0)
    s_ice.rotation_euler = (0, 0, math.radians(-55))
    make_cut_shell("Europa_SubOcean",    2.36, m_ocean,  m_ocean,  cut_offset=0.04)
    make_cut_shell("Europa_RockyMantle", 1.88, m_mantle, m_mantle, cut_offset=0.08)

    # WHOLE SPHERICAL CORE with 3D rocky surface displacement (ZERO wedge cut!)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=0.92, location=(0, 0, 0))
    core = bpy.context.active_object; core.name = "Europa_WholeCore"; bpy.ops.object.shade_smooth()
    cbm = bmesh.new(); cbm.from_mesh(core.data)
    for cv_pt in cbm.verts:
        cv_pt.co *= (0.94 + 0.08 * mnoise.ridged_multi_fractal(cv_pt.co * 3.8, 0.9, 2.0, 4, 1.0, 1.0))
    bmesh.ops.recalc_face_normals(cbm, faces=cbm.faces); cbm.to_mesh(core.data); cbm.free()
    core.data.materials.append(m_core)

    # Warm core point light illuminating the rocky mantle walls from within + crisp key + sapphire dark-limb rim!
    cl = bpy.data.lights.new("CoreInternalGlow", type='POINT'); cl.energy = 120.0; cl.color = (1.0, 0.45, 0.12); cl.shadow_soft_size = 0.65
    clo = bpy.data.objects.new("CoreInternalGlow", cl); scene.collection.objects.link(clo); clo.location = (0.65, -0.65, 0.65)
    aim_sun(scene, "Sun_Cut", from_pos=(-12.0, -9.0, 7.5), to_pos=(0, 0, 0), energy=6.2, angle_deg=0.8)
    make_area(scene, "Fill_Wedge", (5.8, -6.2, 4.6), (0, 0, 0), energy=75.0, size=5.5, color=(0.82, 0.92, 1.0), glossy=False)
    make_area(scene, "Rim_DarkEdge", (-6.0, 5.0, -3.5), (0, 0, 0), energy=140.0, size=7.0, color=(0.24, 0.62, 1.0), glossy=False)

    # Slightly wider hero framing matching competitor 02_3D_cutaway_on_navy_grid_04.png (full sphere unclipped on navy grid!)
    cam = make_cam(scene, "Cam_Cutaway", (5.2, -8.8, 3.6), (0.0, 0.0, 0.0), lens=48.0)
    cam.location = (5.2, -8.8, 3.6); cam.keyframe_insert("location", frame=1)
    cam.location = (4.1, -7.6, 2.9); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "C1_cycles_europa_3d_cutaway", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V7 FAMILY 6 (C2): MOODY LOW-KEY NIGHT-GLOW HEX BIODOMES + NASA PERSEVERANCE & APOLLO LM (ZERO SOFTBOX REFL!)
# ==============================================================================
def build_C2_lunar_base_surface(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=480.0, strength=0.45)
    random.seed(42)

    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy")
    ny, nx = dem.shape
    mesh = bpy.data.meshes.new("SM_LunarBaseGround")
    ground = bpy.data.objects.new("SM_LunarBaseGround", mesh); scene.collection.objects.link(ground)
    bm = bmesh.new(); size = 94.0; bmesh.ops.create_grid(bm, x_segments=260, y_segments=260, size=size * 0.5)
    half = size * 0.5
    for v in bm.verts:
        u = (v.co.x + half) / size; w = (v.co.y + half) / size
        ix = min(nx - 1, max(0, int(round(u * (nx - 1))))); iy = min(ny - 1, max(0, int(round(w * (ny - 1)))))
        d_pad = math.hypot(v.co.x - 0.8, v.co.y - 5.5)
        pad_blend = min(1.0, max(0.0, (d_pad - 9.2) / 9.0))
        ridge_boost = max(0.0, (v.co.y - 14.0) * 0.16)
        v.co.z = (float(dem[iy, ix]) - 0.44) * 6.2 * pad_blend + ridge_boost * (0.6 + 0.4 * float(dem[iy, ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()

    # Moody dark lunar charcoal regolith (dramatic high-contrast backdrop for glowing golden domes!)
    mg = bpy.data.materials.new("M_Regolith_V7"); mg.use_nodes = True; nt = mg.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.94; bs.inputs["Specular IOR Level"].default_value = 0.06
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.8; n1.inputs["Detail"].default_value = 14.0; n1.inputs["Roughness"].default_value = 0.74
    n2 = nt.nodes.new("ShaderNodeTexVoronoi"); n2.inputs["Scale"].default_value = 4.0
    nt.links.new(gn.outputs["Position"], n1.inputs["Vector"]); nt.links.new(gn.outputs["Position"], n2.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.24; cr.color_ramp.elements[0].color = (0.018, 0.020, 0.024, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.085, 0.090, 0.098, 1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.30
    nt.links.new(n2.outputs["Distance"], mh.inputs[0]); nt.links.new(n1.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.82; bp.inputs["Distance"].default_value = 0.16
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    ground.data.materials.append(mg)

    def pbr_mat(name, col, met, rough, emit=0.0, trans=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1.0); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rough
        if trans > 0: b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = 1.48
        if emit > 0: b.inputs["Emission Color"].default_value = (*col, 1.0); b.inputs["Emission Strength"].default_value = emit
        return m

    m_bronze_hex = pbr_mat("M_DarkBronzeTitanium", (0.14, 0.11, 0.085), 0.96, 0.18)
    m_dark_steel = pbr_mat("M_DarkSteel",          (0.08, 0.09, 0.105), 0.90, 0.26)
    m_glass      = pbr_mat("M_SmokyDomeGlass",     (0.32, 0.40, 0.48),  0.02, 0.02, trans=0.95)
    m_floor      = pbr_mat("M_HabitatDeck",        (0.035, 0.036, 0.04), 0.30, 0.42)
    m_warm_led   = pbr_mat("M_WarmHabLED",         (1.0,  0.68, 0.28),  0.0,  0.10, emit=10.5)
    m_amber_pad  = pbr_mat("M_AmberBeacon",        (1.0,  0.46, 0.06),  0.0,  0.10, emit=12.0)
    m_gold       = pbr_mat("M_KaptonGold",         (0.68, 0.46, 0.09),  0.94, 0.28)
    m_white_hab  = pbr_mat("M_SpaceTitanium",      (0.32, 0.35, 0.39),  0.72, 0.30)

    # Rich botanical foliage canopy shader (lush varied dark-to-vibrant emerald hydroponics)
    m_foliage = bpy.data.materials.new("M_BotanicalCanopy"); m_foliage.use_nodes = True; fnt = m_foliage.node_tree; fb = fnt.nodes.get("Principled BSDF")
    fb.inputs["Roughness"].default_value = 0.56; fb.inputs["Subsurface Weight"].default_value = 0.38
    fgn = fnt.nodes.new("ShaderNodeNewGeometry"); fns = fnt.nodes.new("ShaderNodeTexNoise"); fns.inputs["Scale"].default_value = 14.0; fns.inputs["Detail"].default_value = 10.0
    fnt.links.new(fgn.outputs["Position"], fns.inputs["Vector"])
    fcr = fnt.nodes.new("ShaderNodeValToRGB")
    fcr.color_ramp.elements[0].position = 0.26; fcr.color_ramp.elements[0].color = (0.025, 0.11, 0.015, 1.0)
    fcr.color_ramp.elements[1].position = 0.76; fcr.color_ramp.elements[1].color = (0.16,  0.42, 0.055, 1.0)
    fnt.links.new(fns.outputs["Fac"], fcr.inputs["Fac"]); fnt.links.new(fcr.outputs["Color"], fb.inputs["Base Color"])

    # Sleek Dark-Navy Photovoltaic Solar Wing Material
    _, m_solar, _, _, _ = build_aerospace_pbr_pack()

    # 3 Luxury Moody Night-Glow Dual-Mesh Hexagonal Biodomes (ZERO softbox glass reflections! Dense tiered hydroponics!)
    dome_specs = [(2.6, 5.2, 2.75), (-2.9, 7.2, 1.95), (7.0, 8.6, 1.55)]
    for idx_d, (dx, dy, rad) in enumerate(dome_specs):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=rad * 1.05, depth=0.36, location=(dx, dy, -0.06))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=rad * 0.94, depth=0.10, location=(dx, dy, 0.14))
        bpy.context.active_object.data.materials.append(m_floor)

        # Tiered dark-steel circular hydroponic planter decks + recessed warm amber LED rings (NO poking top cap!)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=rad * 0.11, depth=rad * 0.42, location=(dx, dy, 0.14 + rad * 0.21))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        for lvl, r_frac, z_frac in [(0, 0.74, 0.14), (1, 0.52, 0.30)]:
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.052, location=(dx, dy, rad * z_frac))
            bpy.context.active_object.data.materials.append(m_dark_steel)
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.016, location=(dx, dy, rad * z_frac - 0.036))
            bpy.context.active_object.data.materials.append(m_warm_led)

        # Practical interior lighting with visible_glossy=False -> ZERO fake white studio softbox discs on the dome glass!!
        pl = bpy.data.lights.new(f"HabCoreLight_{idx_d}", type='POINT'); pl.energy = 420.0 * rad; pl.color = (1.0, 0.72, 0.34); pl.shadow_soft_size = 0.45
        plo = bpy.data.objects.new(f"HabCoreLight_{idx_d}", pl); scene.collection.objects.link(plo); plo.location = (dx, dy, rad * 0.34)
        plo.visible_glossy = False

        # Lush dense multi-tier hydroponic foliage canopy clusters resting directly in planter beds (ZERO cartoonish stick-trees!)
        for k in range(28):
            ang = k * 2.39996 + idx_d  # golden angle phyllotaxis packing!
            ring_r = rad * (0.16 + 0.56 * math.sqrt((k + 0.5) / 28.0))
            bx = dx + math.cos(ang) * ring_r
            by = dy + math.sin(ang) * ring_r
            bz = 0.22 + rad * (0.28 * max(0.0, 1.0 - (ring_r / (rad * 0.85)) ** 1.8)) + random.uniform(0.0, 0.12)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rad * random.uniform(0.065, 0.115), location=(bx, by, bz))
            lf = bpy.context.active_object; bpy.ops.object.shade_smooth()
            lbm = bmesh.new(); lbm.from_mesh(lf.data)
            for lv in lbm.verts:
                lv.co *= (0.70 + 0.55 * abs(mnoise.noise(lv.co * 7.5 + Vector((k, idx_d, bz)))))
            bmesh.ops.recalc_face_normals(lbm, faces=lbm.faces); lbm.to_mesh(lf.data); lbm.free()
            lf.data.materials.append(m_foliage)

        # Ultra-clean smoky reflective geodesic glass dome (zero softbox circles!)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rad * 0.988, location=(dx, dy, 0.02))
        glass_dome = bpy.context.active_object; glass_dome.scale = (1.0, 1.0, 0.66); bpy.ops.object.shade_smooth()
        glass_dome.data.materials.append(m_glass)

        # Dark Gunmetal-Bronze Dual-Mesh Hexagonal Honeycomb Exoskeleton
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rad, location=(dx, dy, 0.02))
        hex_frame = bpy.context.active_object; hex_frame.name = f"HexFrame_{idx_d}"; hex_frame.scale = (1.0, 1.0, 0.66)
        add_dual_hex_modifier(hex_frame)
        wf = hex_frame.modifiers.new("HexRibs", 'WIREFRAME'); wf.thickness = 0.024; wf.use_even_offset = True
        hex_frame.data.materials.append(m_bronze_hex)

        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.016, depth=0.48, location=(dx, dy, rad * 0.66 + 0.24))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.032, location=(dx, dy, rad * 0.66 + 0.48))
        bpy.context.active_object.data.materials.append(m_amber_pad)

    # Sleek Armored Corrugated Airlock Corridor between Domes 1 & 2 (dark brushed titanium + subtle gold thermal joint)
    p1, p2 = Vector((2.6, 5.2, 0.52)), Vector((-2.9, 7.2, 0.52))
    mid = (p1 + p2) * 0.5; dvec = p2 - p1; qrot = dvec.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.42, depth=dvec.length * 0.66, location=mid, rotation=qrot)
    bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_white_hab)
    for frac_t in [0.28, 0.35, 0.42, 0.50, 0.58, 0.65, 0.72]:
        rp = p1.lerp(p2, frac_t)
        is_gold = (abs(frac_t - 0.50) < 0.02)
        bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.47 if is_gold else 0.46, depth=0.22 if is_gold else 0.06, location=rp, rotation=qrot)
        bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_gold if is_gold else m_dark_steel)

    # Structural Truss-Braced Vertical Solar Wing Towers (tucked lower & darker with real silicon cells!)
    for (sx, sy, yaw) in [(-6.4, 10.6, -24), (8.6, 11.4, -32)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.42, depth=0.32, location=(sx, sy, 0.04))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        # Dual steel support truss legs + cross-bracing
        for ox in [-0.14, 0.14]:
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.032, depth=4.0, location=(sx + ox, sy, 2.0))
            bpy.context.active_object.data.materials.append(m_dark_steel)
        for side in [-0.72, 0.72]:
            wx = sx + math.cos(math.radians(yaw)) * side; wy = sy + math.sin(math.radians(yaw)) * side
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(wx, wy, 2.95))
            frm = bpy.context.active_object; frm.scale = (1.28, 0.055, 2.22); frm.rotation_euler = (0, 0, math.radians(yaw))
            frm.data.materials.append(m_dark_steel)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(wx, wy, 2.95))
            pan = bpy.context.active_object; pan.scale = (1.18, 0.072, 2.10); pan.rotation_euler = (0, 0, math.radians(yaw))
            pan.data.materials.append(m_solar)

    # REAL OFFICIAL NASA PERSEVERANCE ROVER .GLB with dark brushed titanium wheel override (unlinks bright striped texture!)
    rover = import_normalized_glb(scene, f"{ASSETS}/perseverance.glb", 2.05, "NASA_Perseverance", upgrade_pbr=False, ground_z=True)
    rover.location = (-1.75, 2.35, 0.02); rover.rotation_euler = (0, 0, math.radians(-38))
    m_dark_wheel = pbr_mat("M_RoverDarkTitaniumWheel", (0.09, 0.10, 0.11), 0.84, 0.44)
    for o in bpy.data.objects:
        if o.type == 'MESH' and any(k in o.name.lower() for k in ["wheel", "tire", "grouser", "rim", "tread"]):
            o.data.materials.clear(); o.data.materials.append(m_dark_wheel)
    for m in bpy.data.materials:
        if any(k in m.name.lower() for k in ["wheel", "tread", "tire", "grouser"]):
            if m.use_nodes and m.node_tree.nodes.get("Principled BSDF"):
                wb = m.node_tree.nodes.get("Principled BSDF")
                for lk in list(wb.inputs["Base Color"].links):
                    m.node_tree.links.remove(lk)
                wb.inputs["Base Color"].default_value = (0.09, 0.10, 0.11, 1.0)
                wb.inputs["Metallic"].default_value = 0.84; wb.inputs["Roughness"].default_value = 0.44

    # REAL OFFICIAL NASA APOLLO LUNAR MODULE .GLB stationed on distant rear sunlit pad (toned-down realistic gold!)
    lander = import_normalized_glb(scene, f"{ASSETS}/apollo_lm.glb", 2.85, "NASA_ApolloLM", upgrade_pbr=True, ground_z=True)
    lander.location = (0.8, 13.4, 0.12); lander.rotation_euler = (0, 0, math.radians(24))

    # Scattered angular lunar boulders kept STRICTLY >= 2.8m away from rover wheels (ZERO wheel clipping!)
    for idx_r in range(26):
        rx = random.uniform(-6.8, 7.8); ry = random.uniform(-1.5, 4.4)
        if math.hypot(rx - 2.6, ry - 5.2) < 3.4 or math.hypot(rx + 1.75, ry - 2.35) < 2.8: continue
        rr = random.uniform(0.06, 0.24)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rr, location=(rx, ry, rr * 0.34))
        rock = bpy.context.active_object; bpy.ops.object.shade_smooth()
        rbm = bmesh.new(); rbm.from_mesh(rock.data)
        seed_v = Vector((idx_r * 3.1, idx_r * 1.7, idx_r * 2.3))
        for rv_pt in rbm.verts:
            nv = mnoise.ridged_multi_fractal(rv_pt.co * 4.5 + seed_v, 1.0, 2.0, 4, 1.0, 1.0)
            rv_pt.co *= (0.72 + 0.34 * nv)
        bmesh.ops.recalc_face_normals(rbm, faces=rbm.faces); rbm.to_mesh(rock.data); rbm.free()
        rock.scale = (random.uniform(0.8, 1.4), random.uniform(0.8, 1.4), random.uniform(0.45, 0.80))
        rock.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
        rock.data.materials.append(mg)

    # Natural 8K Crescent Earthrise in starry sky (ZERO fake cyan outline!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=2.1, location=(1.8, 46.0, 7.8))
    earth = bpy.context.active_object; earth.rotation_euler = (math.radians(14), 0, math.radians(-70)); bpy.ops.object.shade_smooth()
    me = bpy.data.materials.new("M_EarthSky_V7"); me.use_nodes = True; et = me.node_tree; bse = et.nodes.get("Principled BSDF")
    bse.inputs["Roughness"].default_value = 0.72; bse.inputs["Specular IOR Level"].default_value = 0.08
    tie = et.nodes.new("ShaderNodeTexImage"); tie.image = bpy.data.images.load(f"{ASSETS}/earth_8k_day.jpg")
    et.links.new(tie.outputs["Color"], bse.inputs["Base Color"]); earth.data.materials.append(me)

    # MOODY LOW-KEY GRAZING LUNAR TERMINATOR SUN -> glowing golden biodomes become the unmistakable visual hero!
    aim_sun(scene, "Sun_Base", from_pos=(-28.0, -7.5, 3.0), to_pos=(1.0, 5.5, 0.4), energy=3.2, angle_deg=0.53)
    target = bpy.data.objects.new("BaseTarget", None); target.location = (0.8, 5.6, 1.40); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Base", (-3.1, -5.0, 2.25), (0.8, 5.6, 1.40), lens=38.0, dof_dist=11.0, fstop=5.0); track_to(cam, target)
    cam.location = (-3.1, -5.0, 2.25); cam.keyframe_insert("location", frame=1)
    cam.location = ( 0.4, -6.2, 2.95); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "C2_cycles_lunar_base_surface", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V7 FAMILY 7 (D1): TRUE 8K BLUE MARBLE + 8K CLOUDS + SMOOTH-TAPERED POLAR DIPOLE + UNDULATING AURORA + LRO!
# ==============================================================================
def build_D1_earth_dipole_orbits(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=460.0, strength=0.65)
    sun_vec = Vector((-16.0, -5.5, 3.2)).normalized()

    # 8K Blue Marble Earth Surface (16x sharper continents, natural satin ocean roughness, 8K Black Marble city lights!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=2.75, location=(0, 0, 0))
    earth = bpy.context.active_object; earth.name = "SM_Earth_8K"; bpy.ops.object.shade_smooth()
    me = bpy.data.materials.new("M_Earth_8K_V7"); me.use_nodes = True; nt = me.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Specular IOR Level"].default_value = 0.14  # eliminates plastic-ball ocean hotspot!
    ti_col = nt.nodes.new("ShaderNodeTexImage"); ti_col.image = bpy.data.images.load(f"{ASSETS}/earth_8k_day.jpg")
    ti_spc = nt.nodes.new("ShaderNodeTexImage"); ispc = bpy.data.images.load(f"{ASSETS}/earth_8k_spec.tif"); ispc.colorspace_settings.name = 'Non-Color'; ti_spc.image = ispc
    ti_lit = nt.nodes.new("ShaderNodeTexImage"); ti_lit.image = bpy.data.images.load(f"{ASSETS}/earth_8k_night.jpg")
    nt.links.new(ti_col.outputs["Color"], bs.inputs["Base Color"])
    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.inputs["From Min"].default_value = 0.0; rmap.inputs["From Max"].default_value = 1.0
    rmap.inputs["To Min"].default_value = 0.90; rmap.inputs["To Max"].default_value = 0.50
    nt.links.new(ti_spc.outputs["Color"], rmap.inputs["Value"]); nt.links.new(rmap.outputs["Result"], bs.inputs["Roughness"])
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = tuple(sun_vec)
    nt.links.new(gn.outputs["Normal"], dot.inputs[0])
    nmask = nt.nodes.new("ShaderNodeMapRange"); nmask.interpolation_type = 'SMOOTHSTEP'
    nmask.inputs["From Min"].default_value = -0.14; nmask.inputs["From Max"].default_value = 0.08
    nmask.inputs["To Min"].default_value = 3.6;    nmask.inputs["To Max"].default_value = 0.0
    nt.links.new(dot.outputs["Value"], nmask.inputs["Value"])
    nt.links.new(ti_lit.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(nmask.outputs["Result"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); earth.data.materials.append(me)

    # Raised 8K Earth Cloud Layer casting REAL subtle volumetric-feel cloud shadows onto continents!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=108, radius=2.785, location=(0, 0, 0))
    clouds = bpy.context.active_object; clouds.name = "SM_Earth_Clouds_8K"; bpy.ops.object.shade_smooth()
    mc = bpy.data.materials.new("M_Earth_Clouds_8K_V7"); mc.use_nodes = True; cnt = mc.node_tree; cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial"); cbs = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cbs.inputs["Base Color"].default_value = (0.97, 0.985, 1.0, 1.0); cbs.inputs["Roughness"].default_value = 0.92
    tic = cnt.nodes.new("ShaderNodeTexImage"); tic.image = bpy.data.images.load(f"{ASSETS}/earth_8k_clouds.jpg")
    # 8k_earth_clouds.jpg is grayscale (white = cloud, black = clear) -> wire Color through smooth MapRange to Alpha!
    cmr = cnt.nodes.new("ShaderNodeMapRange"); cmr.interpolation_type = 'SMOOTHSTEP'
    cmr.inputs["From Min"].default_value = 0.14; cmr.inputs["From Max"].default_value = 0.82
    cnt.links.new(tic.outputs["Color"], cmr.inputs["Value"]); cnt.links.new(cmr.outputs["Result"], cbs.inputs["Alpha"])
    cnt.links.new(cbs.outputs["BSDF"], cout.inputs["Surface"]); clouds.data.materials.append(mc)

    # Physically-Soft Bell-Curved Rayleigh Sapphire Atmosphere Halo (ZERO hard edge ring!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=140, ring_count=96, radius=2.845, location=(0, 0, 0))
    atmo = bpy.context.active_object; atmo.name = "SM_Earth_Atmo"; bpy.ops.object.shade_smooth(); atmo.visible_shadow = False
    ma = bpy.data.materials.new("M_Rayleigh_Atmo_V7"); ma.use_nodes = True; ant = ma.node_tree; ant.nodes.clear()
    aout = ant.nodes.new("ShaderNodeOutputMaterial"); atr = ant.nodes.new("ShaderNodeBsdfTransparent")
    aem = ant.nodes.new("ShaderNodeEmission"); aem.inputs["Color"].default_value = (0.16, 0.58, 1.0, 1.0); aem.inputs["Strength"].default_value = 2.8
    lw = ant.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.28
    acr = ant.nodes.new("ShaderNodeValToRGB")
    acr.color_ramp.elements[0].position = 0.56; acr.color_ramp.elements[0].color = (0,0,0,1)
    acr.color_ramp.elements[1].position = 1.00; acr.color_ramp.elements[1].color = (0,0,0,1)
    apk = acr.color_ramp.elements.new(0.84); apk.color = (0.58, 0.58, 0.58, 1)
    agn = ant.nodes.new("ShaderNodeNewGeometry")
    adot = ant.nodes.new("ShaderNodeVectorMath"); adot.operation = 'DOT_PRODUCT'; adot.inputs[1].default_value = tuple(sun_vec)
    ant.links.new(agn.outputs["Normal"], adot.inputs[0])
    aday = ant.nodes.new("ShaderNodeMapRange"); aday.inputs["From Min"].default_value = -0.25; aday.inputs["From Max"].default_value = 0.45; aday.inputs["To Min"].default_value = 0.10; aday.inputs["To Max"].default_value = 1.0
    ant.links.new(adot.outputs["Value"], aday.inputs["Value"])
    amul = ant.nodes.new("ShaderNodeMath"); amul.operation = 'MULTIPLY'
    ant.links.new(lw.outputs["Facing"], acr.inputs["Fac"])
    ant.links.new(acr.outputs["Color"], amul.inputs[0]); ant.links.new(aday.outputs["Result"], amul.inputs[1])
    amix = ant.nodes.new("ShaderNodeMixShader")
    ant.links.new(amul.outputs["Value"], amix.inputs["Fac"]); ant.links.new(atr.outputs["BSDF"], amix.inputs[1]); ant.links.new(aem.outputs["Emission"], amix.inputs[2])
    ant.links.new(amix.outputs["Shader"], aout.inputs["Surface"]); atmo.data.materials.append(ma)

    # SMOOTH-TAPERED POLAR MAGNETOSPHERE DIPOLE LINES (enter strictly inside polar caps + fade to 0.0 at ends -> ZERO ocean spaghetti!)
    mag_rig = bpy.data.objects.new("Magnetosphere_Rig", None); scene.collection.objects.link(mag_rig)
    mag_rig.rotation_euler = (math.radians(8), math.radians(-11.5), math.radians(18))

    m_dip = bpy.data.materials.new("M_PlasmaDipole_V7"); m_dip.use_nodes = True; dnt = m_dip.node_tree; dnt.nodes.clear()
    dout = dnt.nodes.new("ShaderNodeOutputMaterial"); dtr = dnt.nodes.new("ShaderNodeBsdfTransparent")
    dem = dnt.nodes.new("ShaderNodeEmission"); dem.inputs["Color"].default_value = (0.14, 0.72, 1.0, 1.0); dem.inputs["Strength"].default_value = 2.6
    # Deterministic radial distance fade from Earth center: strictly 0.0 at r<=2.82 -> smooth glow in outer magnetosphere!
    dgn = dnt.nodes.new("ShaderNodeNewGeometry")
    dlen = dnt.nodes.new("ShaderNodeVectorMath"); dlen.operation = 'LENGTH'; dnt.links.new(dgn.outputs["Position"], dlen.inputs[0])
    d_in = dnt.nodes.new("ShaderNodeMapRange"); d_in.interpolation_type = 'SMOOTHSTEP'
    d_in.inputs["From Min"].default_value = 2.84; d_in.inputs["From Max"].default_value = 3.55
    d_in.inputs["To Min"].default_value = 0.0; d_in.inputs["To Max"].default_value = 0.44
    dnt.links.new(dlen.outputs["Value"], d_in.inputs["Value"])
    dmix = dnt.nodes.new("ShaderNodeMixShader")
    dnt.links.new(d_in.outputs["Result"], dmix.inputs["Fac"]); dnt.links.new(dtr.outputs["BSDF"], dmix.inputs[1]); dnt.links.new(dem.outputs["Emission"], dmix.inputs[2])
    dnt.links.new(dmix.outputs["Shader"], dout.inputs["Surface"])

    for i in range(10):
        az = math.radians(i * 36.0 + 18.0)
        for shell_idx, R_eq in enumerate([4.85, 6.25]):
            if shell_idx == 1 and (i % 2 == 1): continue
            cd = bpy.data.curves.new(f"Dipole_{i}_{shell_idx}", type='CURVE'); cd.dimensions = '3D'
            cd.bevel_depth = 0.008 if shell_idx == 0 else 0.006
            cd.use_map_taper = True
            sp = cd.splines.new('POLY'); pts = 72; sp.points.add(pts - 1)
            for j in range(pts):
                t = j / (pts - 1)
                # True magnetic dipole all the way from -86 deg to +86 deg so BOTH ends plunge cleanly inside Earth's polar caps!
                lat = -math.radians(86) + (math.radians(172) * t)
                r = R_eq * (math.cos(lat) ** 2)
                sp.points[j].co = (r * math.cos(lat) * math.cos(az), r * math.cos(lat) * math.sin(az), r * math.sin(lat), 1.0)
                # Taper physical curve radius smoothly toward poles too!
                sp.points[j].radius = 0.35 + 0.65 * math.sin(t * math.pi)
            co = bpy.data.objects.new(f"Dipole_{i}_{shell_idx}", cd); scene.collection.objects.link(co)
            co.data.materials.append(m_dip); co.parent = mag_rig
            co.visible_shadow = False; co.visible_diffuse = False

    # ORGANICALLY UNDULATING SINUOUS EMERALD-TO-CYAN AURORA RIBBONS (ZERO rigid barcode cylinder!)
    m_aur = bpy.data.materials.new("M_AuroraRibbon_V7"); m_aur.use_nodes = True; rnt = m_aur.node_tree; rnt.nodes.clear()
    rout = rnt.nodes.new("ShaderNodeOutputMaterial"); rtr = rnt.nodes.new("ShaderNodeBsdfTransparent")
    rtc = rnt.nodes.new("ShaderNodeTexCoord"); rsep = rnt.nodes.new("ShaderNodeSeparateXYZ"); rnt.links.new(rtc.outputs["Generated"], rsep.inputs["Vector"])
    # Vertical color gradient: bright emerald base fading upward into soft cyan-violet top veil!
    acol = rnt.nodes.new("ShaderNodeValToRGB")
    acol.color_ramp.elements[0].position = 0.15; acol.color_ramp.elements[0].color = (0.10, 1.0, 0.54, 1.0)
    acol.color_ramp.elements[1].position = 0.85; acol.color_ramp.elements[1].color = (0.28, 0.45, 1.0, 1.0)
    rnt.links.new(rsep.outputs["Z"], acol.inputs["Fac"])
    rem = rnt.nodes.new("ShaderNodeEmission"); rem.inputs["Strength"].default_value = 3.2
    rnt.links.new(acol.outputs["Color"], rem.inputs["Color"])
    v_lo = rnt.nodes.new("ShaderNodeMapRange"); v_lo.interpolation_type = 'SMOOTHSTEP'; v_lo.inputs["From Min"].default_value = 0.0; v_lo.inputs["From Max"].default_value = 0.28
    v_hi = rnt.nodes.new("ShaderNodeMapRange"); v_hi.interpolation_type = 'SMOOTHSTEP'; v_hi.inputs["From Min"].default_value = 1.0; v_hi.inputs["From Max"].default_value = 0.35
    rnt.links.new(rsep.outputs["Z"], v_lo.inputs["Value"]); rnt.links.new(rsep.outputs["Z"], v_hi.inputs["Value"])
    v_env = rnt.nodes.new("ShaderNodeMath"); v_env.operation = 'MULTIPLY'
    rnt.links.new(v_lo.outputs["Result"], v_env.inputs[0]); rnt.links.new(v_hi.outputs["Result"], v_env.inputs[1])
    rmap = rnt.nodes.new("ShaderNodeMapping"); rmap.inputs["Scale"].default_value = (4.5, 4.5, 0.6)
    rnt.links.new(rtc.outputs["Generated"], rmap.inputs["Vector"])
    rns = rnt.nodes.new("ShaderNodeTexNoise"); rns.inputs["Scale"].default_value = 2.0; rns.inputs["Detail"].default_value = 6.0; rns.inputs["Distortion"].default_value = 1.2
    rnt.links.new(rmap.outputs["Vector"], rns.inputs["Vector"])
    rcr = rnt.nodes.new("ShaderNodeValToRGB")
    rcr.color_ramp.elements[0].position = 0.36; rcr.color_ramp.elements[0].color = (0,0,0,1)
    rcr.color_ramp.elements[1].position = 0.78; rcr.color_ramp.elements[1].color = (0.38,0.38,0.38,1)
    rnt.links.new(rns.outputs["Fac"], rcr.inputs["Fac"])
    raf = rnt.nodes.new("ShaderNodeMath"); raf.operation = 'MULTIPLY'
    rnt.links.new(v_env.outputs["Value"], raf.inputs[0]); rnt.links.new(rcr.outputs["Color"], raf.inputs[1])
    rmix = rnt.nodes.new("ShaderNodeMixShader")
    rnt.links.new(raf.outputs["Value"], rmix.inputs["Fac"]); rnt.links.new(rtr.outputs["BSDF"], rmix.inputs[1]); rnt.links.new(rem.outputs["Emission"], rmix.inputs[2])
    rnt.links.new(rmix.outputs["Shader"], rout.inputs["Surface"])

    # Build sinuous wavy ribbon mesh for north & south aurorae
    for sign_z in [1.0, -1.0]:
        for layer_i, r_base in enumerate([0.74, 0.88]):
            amesh = bpy.data.meshes.new(f"Aurora_{sign_z}_{layer_i}")
            aobj = bpy.data.objects.new(f"Aurora_{sign_z}_{layer_i}", amesh); scene.collection.objects.link(aobj)
            abm = bmesh.new(); segs = 128
            bot_v, top_v = [], []
            for s in range(segs):
                th = s * math.tau / segs
                wob = 0.08 * math.sin(th * 5.0 + layer_i * 1.4) + 0.045 * math.cos(th * 9.0 - layer_i)
                rr = r_base + wob
                z_base = sign_z * math.sqrt(max(0.1, 2.75**2 - rr**2))
                bot_v.append(abm.verts.new((rr * math.cos(th), rr * math.sin(th), z_base)))
                top_v.append(abm.verts.new(((rr * 1.07) * math.cos(th), (rr * 1.07) * math.sin(th), z_base + sign_z * 0.30)))
            for s in range(segs):
                sn = (s + 1) % segs
                abm.faces.new((bot_v[s], bot_v[sn], top_v[sn], top_v[s]))
            bmesh.ops.recalc_face_normals(abm, faces=abm.faces); abm.to_mesh(amesh); abm.free()
            amesh.polygons.foreach_set("use_smooth", [True] * len(amesh.polygons)); amesh.update()
            aobj.data.materials.append(m_aur); aobj.parent = mag_rig
            aobj.visible_shadow = False; aobj.visible_diffuse = False

    # Inclined LEO Orbit Track + REAL NASA LRO .glb with subtle Earthshine bounce!
    orb_rig = bpy.data.objects.new("LEO_Orbit_Rig", None); scene.collection.objects.link(orb_rig)
    orb_rig.rotation_euler = (math.radians(32), math.radians(-18), 0)
    cd_orb = bpy.data.curves.new("LEO_Track", type='CURVE'); cd_orb.dimensions = '3D'; cd_orb.bevel_depth = 0.007
    sp_o = cd_orb.splines.new('POLY'); sp_o.use_cyclic_u = True; sp_o.points.add(95)
    for j in range(96):
        th = j * math.tau / 96.0
        sp_o.points[j].co = (3.65 * math.cos(th), 3.65 * math.sin(th), 0.0, 1.0)
    orb_obj = bpy.data.objects.new("LEO_Track", cd_orb); scene.collection.objects.link(orb_obj)
    orb_obj.parent = orb_rig; orb_obj.visible_shadow = False; orb_obj.visible_diffuse = False
    m_orb = bpy.data.materials.new("M_OrbitGold_V7"); m_orb.use_nodes = True; ont = m_orb.node_tree; ont.nodes.clear()
    oout = ont.nodes.new("ShaderNodeOutputMaterial"); otr = ont.nodes.new("ShaderNodeBsdfTransparent")
    oem = ont.nodes.new("ShaderNodeEmission"); oem.inputs["Color"].default_value = (1.0, 0.78, 0.28, 1.0); oem.inputs["Strength"].default_value = 2.8
    omix = ont.nodes.new("ShaderNodeMixShader"); omix.inputs["Fac"].default_value = 0.48
    ont.links.new(otr.outputs["BSDF"], omix.inputs[1]); ont.links.new(oem.outputs["Emission"], omix.inputs[2]); ont.links.new(omix.outputs["Shader"], oout.inputs["Surface"])
    orb_obj.data.materials.append(m_orb)

    sat_rig = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 1.15, "LEO_Sat", upgrade_pbr=True)
    sat_rig.parent = orb_rig
    sat_ang = math.radians(-42)
    sat_rig.location = (3.65 * math.cos(sat_ang), 3.65 * math.sin(sat_ang), 0.0)
    sat_rig.rotation_euler = (math.radians(15), math.radians(-12), math.radians(40))
    # Subtle blue Earthshine rim onto LRO so it integrates photorealistically!
    make_area(scene, "LRO_Earthshine", (0.5, -1.8, -0.4), (2.7, -2.5, -0.8), energy=35.0, size=3.5, color=(0.35, 0.68, 1.0))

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
# V7 FAMILY 8 (D2): CRATERED STRATIFIED INTERSTELLAR MONOLITH + VENT-ANCHORED ION JET + 8K EARTH HORIZON!
# ==============================================================================
def build_D2_interstellar_anomaly(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=480.0, strength=0.75)

    # Asymmetric Geological Interstellar Body with TRUE Impact Craters (raised rims + bowls) + Stratified Rock Planes!
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1.0, location=(-0.15, 0.0, 1.05))
    rock = bpy.context.active_object; rock.name = "SM_Interstellar_3I_Atlas"
    bm = bmesh.new(); bm.from_mesh(rock.data)
    # 8 seeded real circular impact craters (center dir on unit sphere, angular radius, depth)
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
        # Asymmetric blocky-elongated monolith silhouette (fatter west lobe, sharper faceted east prow)
        taper = (1.0 - 0.32 * (abs(p.x) ** 1.5)) * (1.08 if p.x < 0 else 0.94)
        bend_z = 0.16 * (p.x ** 2) - 0.10 * p.x
        base = Vector((p.x * 2.65, p.y * 0.78 * taper, p.z * 0.58 * taper + bend_z))
        # Macro planar cleavage + subtle stratified layers (NO uniform spiky noise pancake!)
        macro = mnoise.fractal(p * 1.45 + Vector((2.1, -1.2, 0.9)), 1.0, 2.0, 4) * 0.28
        strata = 0.045 * math.sin(p.z * 16.0 + p.x * 3.5 + macro * 6.0)
        crags = (mnoise.ridged_multi_fractal(p * 2.6 + Vector((-1.0, 0.6, 1.8)), 0.95, 2.1, 4, 1.0, 1.0) - 0.72) * 0.14
        # Real circular impact craters: smooth concave bowl + raised rim lip!
        c_disp = 0.0
        for c_dir, c_rad, c_dep in craters:
            ang = math.acos(max(-1.0, min(1.0, pn.dot(c_dir))))
            q = ang / c_rad
            if q < 1.35:
                if q < 1.0:
                    c_disp -= c_dep * (1.0 - q * q) ** 1.4
                c_disp += (c_dep * 0.28) * math.exp(-((q - 1.02) / 0.18) ** 2)
        disp = macro + strata + crags + c_disp
        v.co = base + Vector((pn.x * disp * 0.42, pn.y * disp * 0.72, pn.z * disp * 0.68))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(rock.data); bm.free()
    bpy.ops.object.shade_smooth()

    # Carbonaceous dark regolith + rusty tholin slopes + fine cratered micro-bump
    mr = bpy.data.materials.new("M_InterstellarRock_V7"); mr.use_nodes = True; nt = mr.node_tree; bs = nt.nodes.get("Principled BSDF")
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

    # VENT-ANCHORED ZERO-EDGE VOLUMETRIC SUBLIMATION ION JET (rooted directly inside the sunlit right flank vent!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(2.15, -0.10, 1.55), rotation=(math.radians(-8), math.radians(-18), math.radians(10)))
    plume = bpy.context.active_object; plume.name = "FX_VentIonJet"; plume.scale = (4.8, 2.0, 2.0); plume.visible_shadow = False
    mp = bpy.data.materials.new("M_VentIonJet_V7"); mp.use_nodes = True; pnt = mp.node_tree; pnt.nodes.clear()
    pout = pnt.nodes.new("ShaderNodeOutputMaterial"); pvol = pnt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.42, 0.90, 1.0, 1.0)
    pvol.inputs["Emission Color"].default_value = (0.28, 0.86, 1.0, 1.0)
    tc = pnt.nodes.new("ShaderNodeTexCoord"); sep = pnt.nodes.new("ShaderNodeSeparateXYZ"); pnt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    ax_in = pnt.nodes.new("ShaderNodeMapRange"); ax_in.interpolation_type = 'SMOOTHSTEP'; ax_in.inputs["From Min"].default_value = 0.06; ax_in.inputs["From Max"].default_value = 0.24
    ax_out = pnt.nodes.new("ShaderNodeMapRange"); ax_out.interpolation_type = 'SMOOTHSTEP'; ax_out.inputs["From Min"].default_value = 0.94; ax_out.inputs["From Max"].default_value = 0.16
    pnt.links.new(sep.outputs["X"], ax_in.inputs["Value"]); pnt.links.new(sep.outputs["X"], ax_out.inputs["Value"])
    ax_env = pnt.nodes.new("ShaderNodeMath"); ax_env.operation = 'MULTIPLY'
    pnt.links.new(ax_in.outputs["Result"], ax_env.inputs[0]); pnt.links.new(ax_out.outputs["Result"], ax_env.inputs[1])
    dy_n = pnt.nodes.new("ShaderNodeMath"); dy_n.operation = 'SUBTRACT'; dy_n.inputs[1].default_value = 0.5; pnt.links.new(sep.outputs["Y"], dy_n.inputs[0])
    dz_n = pnt.nodes.new("ShaderNodeMath"); dz_n.operation = 'SUBTRACT'; dz_n.inputs[1].default_value = 0.5; pnt.links.new(sep.outputs["Z"], dz_n.inputs[0])
    dy2 = pnt.nodes.new("ShaderNodeMath"); dy2.operation = 'MULTIPLY'; pnt.links.new(dy_n.outputs["Value"], dy2.inputs[0]); pnt.links.new(dy_n.outputs["Value"], dy2.inputs[1])
    dz2 = pnt.nodes.new("ShaderNodeMath"); dz2.operation = 'MULTIPLY'; pnt.links.new(dz_n.outputs["Value"], dz2.inputs[0]); pnt.links.new(dz_n.outputs["Value"], dz2.inputs[1])
    r2 = pnt.nodes.new("ShaderNodeMath"); r2.operation = 'ADD'; pnt.links.new(dy2.outputs["Value"], r2.inputs[0]); pnt.links.new(dz2.outputs["Value"], r2.inputs[1])
    r_dist = pnt.nodes.new("ShaderNodeMath"); r_dist.operation = 'SQRT'; pnt.links.new(r2.outputs["Value"], r_dist.inputs[0])
    # Narrow tight jet nozzle right at rock vent (0.04) flaring organically into wide gossamer coma (0.40)!
    cone_r = pnt.nodes.new("ShaderNodeMapRange"); cone_r.inputs["From Min"].default_value = 0.0; cone_r.inputs["From Max"].default_value = 1.0
    cone_r.inputs["To Min"].default_value = 0.045; cone_r.inputs["To Max"].default_value = 0.40
    pnt.links.new(sep.outputs["X"], cone_r.inputs["Value"])
    r_norm = pnt.nodes.new("ShaderNodeMath"); r_norm.operation = 'DIVIDE'; pnt.links.new(r_dist.outputs["Value"], r_norm.inputs[0]); pnt.links.new(cone_r.outputs["Result"], r_norm.inputs[1])
    rad_env = pnt.nodes.new("ShaderNodeMapRange"); rad_env.interpolation_type = 'SMOOTHSTEP'; rad_env.inputs["From Min"].default_value = 1.0; rad_env.inputs["From Max"].default_value = 0.0
    pnt.links.new(r_norm.outputs["Value"], rad_env.inputs["Value"])
    map_n = pnt.nodes.new("ShaderNodeMapping"); map_n.inputs["Scale"].default_value = (1.4, 6.2, 6.2); pnt.links.new(tc.outputs["Generated"], map_n.inputs["Vector"])
    wisp = pnt.nodes.new("ShaderNodeTexNoise"); wisp.inputs["Scale"].default_value = 2.6; wisp.inputs["Detail"].default_value = 8.0; pnt.links.new(map_n.outputs["Vector"], wisp.inputs["Vector"])
    wcr = pnt.nodes.new("ShaderNodeValToRGB"); wcr.color_ramp.elements[0].position = 0.28; wcr.color_ramp.elements[0].color = (0.18,0.18,0.18,1); wcr.color_ramp.elements[1].position = 0.78; wcr.color_ramp.elements[1].color = (1,1,1,1)
    pnt.links.new(wisp.outputs["Fac"], wcr.inputs["Fac"])
    env1 = pnt.nodes.new("ShaderNodeMath"); env1.operation = 'MULTIPLY'; pnt.links.new(ax_env.outputs["Value"], env1.inputs[0]); pnt.links.new(rad_env.outputs["Result"], env1.inputs[1])
    env2 = pnt.nodes.new("ShaderNodeMath"); env2.operation = 'MULTIPLY'; pnt.links.new(env1.outputs["Value"], env2.inputs[0]); pnt.links.new(wcr.outputs["Color"], env2.inputs[1])
    dens = pnt.nodes.new("ShaderNodeMath"); dens.operation = 'MULTIPLY'; dens.inputs[1].default_value = 0.24; pnt.links.new(env2.outputs["Value"], dens.inputs[0])
    ems  = pnt.nodes.new("ShaderNodeMath"); ems.operation  = 'MULTIPLY'; ems.inputs[1].default_value = 1.15; pnt.links.new(env2.outputs["Value"], ems.inputs[0])
    pnt.links.new(dens.outputs["Value"], pvol.inputs["Density"]); pnt.links.new(ems.outputs["Value"], pvol.inputs["Emission Strength"])
    pnt.links.new(pvol.outputs["Volume"], pout.inputs["Volume"]); plume.data.materials.append(mp)

    # 8K Blue Marble + 8K Clouds Equatorial Earth Horizon + Physically-Soft Atmospheric Scattering (ZERO hard cyan edge!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=16.5, location=(0.0, 12.5, -18.5))
    eh = bpy.context.active_object; eh.rotation_euler = (math.radians(82), math.radians(-18), math.radians(34)); bpy.ops.object.shade_smooth()
    meh = bpy.data.materials.new("M_EarthHorizon_8K_V7"); meh.use_nodes = True; ent = meh.node_tree; ebs = ent.nodes.get("Principled BSDF")
    ebs.inputs["Roughness"].default_value = 0.74; ebs.inputs["Specular IOR Level"].default_value = 0.08
    eti = ent.nodes.new("ShaderNodeTexImage"); eti.image = bpy.data.images.load(f"{ASSETS}/earth_8k_day.jpg")
    ent.links.new(eti.outputs["Color"], ebs.inputs["Base Color"]); eh.data.materials.append(meh)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=108, radius=16.56, location=(0.0, 12.5, -18.5))
    ehc = bpy.context.active_object; ehc.rotation_euler = (math.radians(82), math.radians(-18), math.radians(38)); bpy.ops.object.shade_smooth()
    mhc = bpy.data.materials.new("M_EarthHorizonClouds_8K_V7"); mhc.use_nodes = True; cnt = mhc.node_tree; cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial"); cbs = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cbs.inputs["Base Color"].default_value = (0.96, 0.98, 1.0, 1.0); cbs.inputs["Roughness"].default_value = 0.92
    tic = cnt.nodes.new("ShaderNodeTexImage"); tic.image = bpy.data.images.load(f"{ASSETS}/earth_8k_clouds.jpg")
    cmr = cnt.nodes.new("ShaderNodeMapRange"); cmr.interpolation_type = 'SMOOTHSTEP'; cmr.inputs["From Min"].default_value = 0.14; cmr.inputs["From Max"].default_value = 0.80
    cnt.links.new(tic.outputs["Color"], cmr.inputs["Value"]); cnt.links.new(cmr.outputs["Result"], cbs.inputs["Alpha"])
    cnt.links.new(cbs.outputs["BSDF"], cout.inputs["Surface"]); ehc.data.materials.append(mhc)

    # Physically feathered soft Rayleigh atmospheric veil (fades smoothly to 0 at extreme edge -> ZERO hard cyan line!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=100, radius=16.82, location=(0.0, 12.5, -18.5))
    eha = bpy.context.active_object; bpy.ops.object.shade_smooth(); eha.visible_shadow = False
    mha = bpy.data.materials.new("M_EarthHorizonAtmo_V7"); mha.use_nodes = True; ant = mha.node_tree; ant.nodes.clear()
    aout = ant.nodes.new("ShaderNodeOutputMaterial"); atr = ant.nodes.new("ShaderNodeBsdfTransparent")
    aem = ant.nodes.new("ShaderNodeEmission"); aem.inputs["Color"].default_value = (0.24, 0.62, 1.0, 1.0); aem.inputs["Strength"].default_value = 2.4
    alw = ant.nodes.new("ShaderNodeLayerWeight"); alw.inputs["Blend"].default_value = 0.18
    acr = ant.nodes.new("ShaderNodeValToRGB")
    acr.color_ramp.elements[0].position = 0.68; acr.color_ramp.elements[0].color = (0,0,0,1)
    acr.color_ramp.elements[1].position = 1.00; acr.color_ramp.elements[1].color = (0,0,0,1)
    apk = acr.color_ramp.elements.new(0.87); apk.color = (0.55, 0.55, 0.55, 1)
    ant.links.new(alw.outputs["Facing"], acr.inputs["Fac"])
    amix = ant.nodes.new("ShaderNodeMixShader")
    ant.links.new(acr.outputs["Color"], amix.inputs["Fac"]); ant.links.new(atr.outputs["BSDF"], amix.inputs[1]); ant.links.new(aem.outputs["Emission"], amix.inputs[2])
    ant.links.new(amix.outputs["Shader"], aout.inputs["Surface"]); eha.data.materials.append(mha)

    aim_sun(scene, "Sun_Rim", from_pos=(-12.0, 2.5, 9.5), to_pos=(0, 0, 1.0), energy=8.0, angle_deg=0.53)
    make_area(scene, "Earth_Bounce", (0, -2.2, -2.5), (0, 0, 1.05), energy=290.0, size=11.0, color=(0.28, 0.66, 1.0), glossy=False)

    cam = make_cam(scene, "Cam_Anomaly", (0.15, -8.6, 1.15), (0.35, 0.0, 0.72), lens=50.0)
    rock.rotation_euler = (math.radians(6), math.radians(-12), math.radians(-10)); rock.keyframe_insert("rotation_euler", frame=1)
    rock.rotation_euler = (math.radians(14), math.radians(4),  math.radians(14));  rock.keyframe_insert("rotation_euler", frame=168); set_bezier(rock)
    cam.location = (0.15, -8.6, 1.15); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.35, -7.4, 0.92); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D2_cycles_interstellar_anomaly", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V7 FAMILY 9 (D3): AEROSPACE SCALE SHOWCASE - METALLIC KAPTON JWST + CRISP LRO CELLS + 3D SCALE CALLOUTS!
# ==============================================================================
def build_D3_spacecraft_scale_lineup(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    scene.view_settings.exposure = 0.24

    voy  = import_normalized_glb(scene, f"{ASSETS}/voyager.glb",  2.3, "Voyager", upgrade_pbr=True, prune_stray=True)
    lro  = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 2.9, "LRO",     upgrade_pbr=True, prune_stray=True)
    jwst = import_normalized_glb(scene, f"{ASSETS}/jwst.glb",     5.2, "JWST",    upgrade_pbr=True, prune_stray=True, is_jwst=True)

    voy.location  = (-3.45,  2.35, 0.40); voy.rotation_euler  = (math.radians(14), math.radians(-12), math.radians(38))
    lro.location  = (-0.55,  0.25, 0.30); lro.rotation_euler  = (math.radians(20), math.radians(-12), math.radians(34))
    # Slightly tilted toward camera so JWST's 18 golden hexagonal primary mirrors blaze directly into camera!
    jwst.location = ( 1.95, -1.45, 0.25); jwst.rotation_euler = (math.radians(-24), math.radians(16), math.radians(206))

    make_navy_blueprint_backdrop(scene, loc=(0.0, 0.0, -2.55), rot=(0, 0, 0), size=48.0, grid_scale=1.0, fade_max=11.0, emit_max=0.18)

    # Clean Technical White Scale Typography (matching competitor 10_3D_satellite_scale_lineup_09.png V1.5/V2/V3 elegance!)
    m_txt = bpy.data.materials.new("M_ScaleLabelWhite"); m_txt.use_nodes = True; tnt = m_txt.node_tree; tnt.nodes.clear()
    tout = tnt.nodes.new("ShaderNodeOutputMaterial"); tem = tnt.nodes.new("ShaderNodeEmission")
    tem.inputs["Color"].default_value = (0.94, 0.96, 1.0, 1.0); tem.inputs["Strength"].default_value = 1.9
    tnt.links.new(tem.outputs["Emission"], tout.inputs["Surface"])

    m_sub = bpy.data.materials.new("M_ScaleSubCyan"); m_sub.use_nodes = True; snt = m_sub.node_tree; snt.nodes.clear()
    sout = snt.nodes.new("ShaderNodeOutputMaterial"); sem = snt.nodes.new("ShaderNodeEmission")
    sem.inputs["Color"].default_value = (0.38, 0.78, 1.0, 1.0); sem.inputs["Strength"].default_value = 1.6
    snt.links.new(sem.outputs["Emission"], sout.inputs["Surface"])

    cam_rot = (Vector((-0.1, 0.1, 0.2)) - Vector((-0.1, -12.0, 9.8))).to_track_quat('-Z', 'Y').to_euler()
    label_specs = [
        ("VOYAGER 1", "3.7 m DISH",  (-5.85,  2.65, 0.55)),
        ("NASA LRO",  "4.3 m SPAN",  (-3.85, -0.55, 0.45)),
        ("JWST",      "21.2 m SHIELD",(-1.25, -3.25, 0.35)),
    ]
    for title_s, sub_s, (lx, ly, lz) in label_specs:
        bpy.ops.object.text_add(location=(lx, ly, lz), rotation=cam_rot)
        to = bpy.context.active_object; to.data.body = title_s; to.data.size = 0.38; to.data.extrude = 0.008
        to.data.align_x = 'LEFT'; to.data.materials.append(m_txt); to.visible_shadow = False
        bpy.ops.object.text_add(location=(lx, ly - 0.32, lz - 0.24), rotation=cam_rot)
        so = bpy.context.active_object; so.data.body = sub_s; so.data.size = 0.22; so.data.extrude = 0.004
        so.data.align_x = 'LEFT'; so.data.materials.append(m_sub); so.visible_shadow = False

    # Museum-grade 3-point + dedicated JWST Gold Mirror specular highlight key!
    aim_sun(scene, "Key_Studio", from_pos=(-9.0, -11.0, 11.5), to_pos=(0, 0, 0), energy=5.6, angle_deg=2.8)
    make_area(scene, "Rim_Back", (6.5, 9.5, 7.0), (0, 0, 0), energy=380.0, size=10.0, color=(0.68, 0.86, 1.0))
    make_area(scene, "Fill_Warm", (-7.5, -8.0, 3.2), (0, 0, 0), energy=160.0, size=10.0, color=(1.0, 0.94, 0.86))
    make_area(scene, "JWST_Mirror_Key", (4.5, -6.5, 6.2), (1.95, -1.45, 0.4), energy=220.0, size=3.5, color=(1.0, 0.92, 0.72))

    cam = make_cam(scene, "Cam_Scale", (-0.35, -12.0, 9.8), (-0.35, 0.0, 0.2), ortho_scale=11.4)
    cam.location = (-0.75, -12.0, 9.8); cam.keyframe_insert("location", frame=1)
    cam.location = ( 0.15, -12.0, 9.8); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D3_cycles_spacecraft_scale_lineup", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V7 FAMILY 10 (D4): 3D DISPLACED BASALT CRUST PLATES OVER SUNKEN MAGMA + VOLUMETRIC SULFUR MIST + 8K JUPITER!
# ==============================================================================
def build_D4_io_volcanic_caldera(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=460.0, strength=0.68)
    random.seed(77)

    # 360x360 High-Res Volcanic Caldera with REAL 3D DISPLACED COOLING BASALT CRUST SLABS OVER SUNKEN MAGMA CHANNELS!
    mesh = bpy.data.meshes.new("SM_IoCaldera_V7"); terr = bpy.data.objects.new("SM_IoCaldera_V7", mesh); scene.collection.objects.link(terr)
    bm = bmesh.new(); size = 84.0; bmesh.ops.create_grid(bm, x_segments=360, y_segments=360, size=size * 0.5)
    for v in bm.verts:
        warp_r = 2.4 * mnoise.noise(Vector((v.co.x * 0.08, v.co.y * 0.08, 1.3)))
        r = math.hypot(v.co.x * 0.80, max(0.0, v.co.y - 3.5) * 0.92) + warp_r
        south_open = min(1.0, max(0.0, (v.co.y + 5.0) / 8.0))
        rim_rise = min(1.0, max(0.0, (r - 8.0) / 8.5))
        rim_fall = min(1.0, max(0.0, (34.0 - r) / 14.0))
        rim = rim_rise * (0.45 + 0.55 * rim_fall) * south_open
        saddle = 1.0 - 0.52 * math.exp(-((v.co.x - 1.2) ** 2) / 85.0)
        if rim > 0.02:
            rmf1 = mnoise.ridged_multi_fractal(Vector((v.co.x * 0.095, v.co.y * 0.095, 0.4)), 0.90, 2.15, 6, 1.0, 1.0)
            rmf2 = mnoise.ridged_multi_fractal(Vector((v.co.x * 0.32,  v.co.y * 0.32,  2.7)), 0.85, 2.0,  5, 1.0, 1.0)
            raw_h = rim * saddle * (1.2 + 3.9 * rmf1 + 1.1 * rmf2)
            # Crisp terraced basalt rock cliff strata
            terraced = raw_h - 0.16 * math.sin(raw_h * 2.8)
            v.co.z = max(0.28, min(7.2, terraced))
        else:
            # REAL 3D DISPLACED COOLED BASALT CRUST PLATES (+0.18..+0.42m) separated by SUNKEN MOLTEN MAGMA CHANNELS (-0.08m)!
            wx = v.co.x + 2.2 * mnoise.noise(Vector((v.co.x * 0.24, v.co.y * 0.24, 0.5)))
            wy = v.co.y + 2.2 * mnoise.noise(Vector((v.co.x * 0.24, v.co.y * 0.24, 3.1)))
            vor_d, _ = mnoise.voronoi(Vector((wx * 0.34, wy * 0.34, 0.0)))
            # Edge proximity: f2 - f1 approaches 0 along irregular basalt plate fractures!
            edge_gap = vor_d[1] - vor_d[0]
            if edge_gap < 0.075:
                # Deep sunken incandescent magma channel between 3D plates
                v.co.z = -0.10 + (edge_gap / 0.075) * 0.14
            else:
                # Raised jagged 3D cooled basalt plate with wrinkled volcanic crust top!
                plate_lip = min(1.0, (edge_gap - 0.075) / 0.14)
                wrinkle = 0.10 * mnoise.ridged_multi_fractal(Vector((v.co.x * 0.9, v.co.y * 0.9, 1.1)), 0.85, 2.0, 4, 1.0, 1.0)
                v.co.z = 0.08 + plate_lip * 0.28 + wrinkle
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()

    # Height-Driven Physical Blackbody Magma + Glossy Cooled Obsidian Crust Plates + Stratified Sulfur-Basalt Cliffs!
    mi = bpy.data.materials.new("M_IoCalderaLava_V7"); mi.use_nodes = True; nt = mi.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gn.outputs["Position"], sep.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.72; ns.inputs["Detail"].default_value = 14.0; ns.inputs["Roughness"].default_value = 0.78
    ns_fine = nt.nodes.new("ShaderNodeTexNoise"); ns_fine.inputs["Scale"].default_value = 5.5; ns_fine.inputs["Detail"].default_value = 12.0; ns_fine.inputs["Roughness"].default_value = 0.76
    nt.links.new(gn.outputs["Position"], ns.inputs["Vector"]); nt.links.new(gn.outputs["Position"], ns_fine.inputs["Vector"])

    alb_cliff = nt.nodes.new("ShaderNodeValToRGB")
    alb_cliff.color_ramp.elements[0].position = 0.28; alb_cliff.color_ramp.elements[0].color = (0.018, 0.017, 0.017, 1.0)
    alb_cliff.color_ramp.elements[1].position = 0.80; alb_cliff.color_ramp.elements[1].color = (0.22,  0.16,  0.048, 1.0)
    e_mc = alb_cliff.color_ramp.elements.new(0.55); e_mc.color = (0.055, 0.046, 0.034, 1.0)
    nt.links.new(ns.outputs["Fac"], alb_cliff.inputs["Fac"])
    cliff_z = nt.nodes.new("ShaderNodeMapRange"); cliff_z.interpolation_type = 'SMOOTHSTEP'
    cliff_z.inputs["From Min"].default_value = 0.42; cliff_z.inputs["From Max"].default_value = 1.25
    nt.links.new(sep.outputs["Z"], cliff_z.inputs["Value"])
    alb_mix = nt.nodes.new("ShaderNodeMix"); alb_mix.data_type = 'RGBA'
    alb_mix.inputs[6].default_value = (0.012, 0.012, 0.013, 1.0)
    nt.links.new(cliff_z.outputs["Result"], alb_mix.inputs["Factor"]); nt.links.new(alb_cliff.outputs["Color"], alb_mix.inputs[7])
    nt.links.new(alb_mix.outputs[2], bs.inputs["Base Color"])

    # Glossy obsidian lava slabs catching orange magma reflections (0.26) vs rough basalt cliffs (0.86)
    rmp = nt.nodes.new("ShaderNodeMapRange"); rmp.inputs["From Min"].default_value = 0.0; rmp.inputs["From Max"].default_value = 1.0
    rmp.inputs["To Min"].default_value = 0.26; rmp.inputs["To Max"].default_value = 0.86
    nt.links.new(cliff_z.outputs["Result"], rmp.inputs["Value"]); nt.links.new(rmp.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.36

    bmix = nt.nodes.new("ShaderNodeMath"); bmix.operation = 'MULTIPLY_ADD'; bmix.inputs[1].default_value = 0.50
    nt.links.new(ns_fine.outputs["Fac"], bmix.inputs[0]); nt.links.new(ns.outputs["Fac"], bmix.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.94; bp.inputs["Distance"].default_value = 0.22
    nt.links.new(bmix.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # Physical 3D Height-Driven Blackbody Magma Glow strictly inside the sunken 3D channels (z = -0.10 .. +0.09)!
    z_lava = nt.nodes.new("ShaderNodeMapRange"); z_lava.interpolation_type = 'SMOOTHSTEP'
    z_lava.inputs["From Min"].default_value = -0.09; z_lava.inputs["From Max"].default_value = 0.11
    nt.links.new(sep.outputs["Z"], z_lava.inputs["Value"])
    bb_ramp = nt.nodes.new("ShaderNodeValToRGB")
    bb_ramp.color_ramp.elements[0].position = 0.0;  bb_ramp.color_ramp.elements[0].color = (1.0, 0.92, 0.45, 1.0)
    bb_ramp.color_ramp.elements[1].position = 0.95; bb_ramp.color_ramp.elements[1].color = (0.0, 0.0,  0.0,  1.0)
    b1 = bb_ramp.color_ramp.elements.new(0.28); b1.color = (1.0, 0.28, 0.015, 1.0)
    b2 = bb_ramp.color_ramp.elements.new(0.62); b2.color = (0.45, 0.025, 0.002, 1.0)
    nt.links.new(z_lava.outputs["Result"], bb_ramp.inputs["Fac"])
    # Macro cooling crust modulation so active rifts blaze hotter than cooling channels
    n_act = nt.nodes.new("ShaderNodeTexNoise"); n_act.inputs["Scale"].default_value = 0.18; n_act.inputs["Detail"].default_value = 6.0
    nt.links.new(gn.outputs["Position"], n_act.inputs["Vector"])
    act_mr = nt.nodes.new("ShaderNodeMapRange"); act_mr.interpolation_type = 'SMOOTHSTEP'
    act_mr.inputs["From Min"].default_value = 0.30; act_mr.inputs["From Max"].default_value = 0.72
    act_mr.inputs["To Min"].default_value = 4.0; act_mr.inputs["To Max"].default_value = 28.0
    nt.links.new(n_act.outputs["Fac"], act_mr.inputs["Value"])
    nt.links.new(bb_ramp.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(act_mr.outputs["Result"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); terr.data.materials.append(mi)

    # 36 Jagged 3D Displaced Volcanic Basalt Boulders scattered along foreground caldera rim & lava shore!
    for idx_b in range(36):
        bx = random.uniform(-11.0, 11.0); by = random.uniform(-4.5, 13.5)
        if abs(bx) < 5.5 and by < 7.0 and random.random() < 0.72: continue
        br = random.uniform(0.18, 0.72)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=br, location=(bx, by, br * 0.38 + 0.18))
        bk = bpy.context.active_object; bpy.ops.object.shade_smooth()
        bbm = bmesh.new(); bbm.from_mesh(bk.data); sv = Vector((idx_b*2.3, idx_b*1.9, idx_b*3.7))
        for bv in bbm.verts:
            bv.co *= (0.68 + 0.44 * mnoise.ridged_multi_fractal(bv.co * 3.2 + sv, 0.9, 2.0, 4, 1.0, 1.0))
        bmesh.ops.recalc_face_normals(bbm, faces=bbm.faces); bbm.to_mesh(bk.data); bbm.free()
        bk.scale = (random.uniform(0.8, 1.6), random.uniform(0.8, 1.6), random.uniform(0.5, 1.0))
        bk.data.materials.append(mi)

    # LAYERED VOLUMETRIC SULFUR VALLEY MIST / AERIAL PERSPECTIVE (separates foreground lava -> cliffs -> 8K Jupiter!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 14.0, 3.6))
    mist = bpy.context.active_object; mist.name = "FX_SulfurVolumetricMist"; mist.scale = (56.0, 38.0, 8.2); mist.visible_shadow = False
    mm = bpy.data.materials.new("M_SulfurMist_V7"); mm.use_nodes = True; mnt = mm.node_tree; mnt.nodes.clear()
    mout = mnt.nodes.new("ShaderNodeOutputMaterial"); mvol = mnt.nodes.new("ShaderNodeVolumePrincipled")
    mvol.inputs["Color"].default_value = (0.85, 0.62, 0.36, 1.0); mvol.inputs["Anisotropy"].default_value = 0.52
    mtc = mnt.nodes.new("ShaderNodeTexCoord"); msep = mnt.nodes.new("ShaderNodeSeparateXYZ"); mnt.links.new(mtc.outputs["Generated"], msep.inputs["Vector"])
    # Smooth height falloff (densest low in caldera valley, fades strictly to 0 before top of volume box -> ZERO box seam!)
    hz = mnt.nodes.new("ShaderNodeMapRange"); hz.interpolation_type = 'SMOOTHSTEP'; hz.inputs["From Min"].default_value = 0.85; hz.inputs["From Max"].default_value = 0.08
    mnt.links.new(msep.outputs["Z"], hz.inputs["Value"])
    mn = mnt.nodes.new("ShaderNodeTexNoise"); mn.inputs["Scale"].default_value = 3.2; mn.inputs["Detail"].default_value = 6.0
    mnt.links.new(mtc.outputs["Generated"], mn.inputs["Vector"])
    md1 = mnt.nodes.new("ShaderNodeMath"); md1.operation = 'MULTIPLY'; mnt.links.new(hz.outputs["Result"], md1.inputs[0]); mnt.links.new(mn.outputs["Fac"], md1.inputs[1])
    md2 = mnt.nodes.new("ShaderNodeMath"); md2.operation = 'MULTIPLY'; md2.inputs[1].default_value = 0.022; mnt.links.new(md1.outputs["Value"], md2.inputs[0])
    mnt.links.new(md2.outputs["Value"], mvol.inputs["Density"])
    mnt.links.new(mvol.outputs["Volume"], mout.inputs["Volume"]); mist.data.materials.append(mm)

    # Fiery orange magma bounce uplights catching the jagged basalt cliffs & sulfur mist!
    for lx, ly, eng in [(-3.0, 2.0, 820.0), (2.5, 6.5, 920.0), (-5.5, 11.5, 760.0), (6.5, 10.5, 720.0)]:
        ll = bpy.data.lights.new(f"LavaGlow_{lx}", type='POINT'); ll.energy = eng; ll.color = (1.0, 0.30, 0.03); ll.shadow_soft_size = 2.8
        lo = bpy.data.objects.new(f"LavaGlow_{lx}", ll); scene.collection.objects.link(lo); lo.location = (lx, ly, 1.65)

    # TRUE 8K JUNO-GRADE JUPITER WITH CENTERED GREAT RED SPOT LOOMING OVER THE SMOKY VOLCANIC CALDERA!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=24.0, location=(4.5, 66.0, 18.2))
    jup = bpy.context.active_object; jup.rotation_euler = (math.radians(-16), 0, math.radians(-26)); bpy.ops.object.shade_smooth()
    mj = bpy.data.materials.new("M_JupiterSky_8K_V7"); mj.use_nodes = True; jnt = mj.node_tree; jbs = jnt.nodes.get("Principled BSDF")
    jbs.inputs["Roughness"].default_value = 0.85
    jti = jnt.nodes.new("ShaderNodeTexImage"); jti.image = bpy.data.images.load(f"{ASSETS}/jupiter_8k.jpg")
    jhs = jnt.nodes.new("ShaderNodeHueSaturation"); jhs.inputs["Saturation"].default_value = 1.28; jhs.inputs["Value"].default_value = 0.90
    jbc = jnt.nodes.new("ShaderNodeBrightContrast"); jbc.inputs["Bright"].default_value = -0.02; jbc.inputs["Contrast"].default_value = 0.20
    jnt.links.new(jti.outputs["Color"], jhs.inputs["Color"]); jnt.links.new(jhs.outputs["Color"], jbc.inputs["Color"]); jnt.links.new(jbc.outputs["Color"], jbs.inputs["Base Color"])
    jup.data.materials.append(mj)

    # Grazing side-elevated solar key + warm Jupiter-shine fill onto volcanic ridges!
    aim_sun(scene, "Sun_Io", from_pos=(42.0, -6.0, 16.5), to_pos=(0.0, 14.0, 0.0), energy=7.6, angle_deg=0.53)
    make_area(scene, "Jupiter_SkyBounce", (4.0, 26.0, 16.0), (0.0, 8.0, 1.0), energy=420.0, size=18.0, color=(1.0, 0.82, 0.62), glossy=False)
    target = bpy.data.objects.new("IoTarget", None); target.location = (1.0, 16.0, 4.4); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Io", (-2.2, -9.2, 4.1), (1.0, 16.0, 4.4), lens=34.0, dof_dist=18.0, fstop=5.6); track_to(cam, target)
    cam.location = (-2.2, -9.2, 4.1); cam.keyframe_insert("location", frame=1)
    cam.location = ( 1.8, -7.2, 3.5); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D4_cycles_io_volcanic_caldera", hero_frame=84, f_start=1, f_end=168, mode=mode)

print(f"=== RUNNING 10-FAMILY BLENDER CYCLES V7 8K GPU PIPELINE ({MODE}) ===")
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
print(f"=== 10-FAMILY BLENDER CYCLES V7 ({MODE}) COMPLETE! ===")
'''

with open(bpy_path, "w") as f:
    f.write(bpy_src)

subprocess.run([BLENDER_BIN, "-b", "-P", bpy_path, "--", MODE], check=True)

# 3. Built-in Automated blender-asset-qa Pixel Telemetry Gate
if MODE != "videos":
    print("\n=== AUTOMATED BLENDER-ASSET-QA PIXEL TELEMETRY (V7) ===")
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
    with open(f"{OUT_STILLS}/qa_telemetry_v7.json", "w") as qf:
        json.dump(qa, qf, indent=2)
print("=== V7 RUN COMPLETE ===")
