import os, sys, subprocess, re, json
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
MODE = sys.argv[1] if len(sys.argv) > 1 else "stills_v4_only"
WORK = "/content/blender_work"
ASSETS = f"{WORK}/assets"
BLENDER_BIN = "/content/blender-4.3.2-linux-x64/blender"
OUT_ROOT = os.environ.get("DC_OUT_ROOT", "/content/v5_local_out")
OUT_STILLS = f"{OUT_ROOT}/stills"
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(OUT_STILLS, exist_ok=True)

# 1. Pull ALL verified HTTP-200 official NASA GLBs + planetary textures (100% self-contained, zero 404 / zero Wikimedia 403!)
downloads = [
    ("lroc_color_8k.tif",    "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_8k.tif"),
    ("ldem_16_uint.tif",     "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/ldem_16_uint.tif"),
    ("ldem_85s_20m.jp2",     "https://pds-geosciences.wustl.edu/lro/lro-l-lola-3-rdr-v1/lrolol_1xxx/data/lola_gdr/polar/jp2/ldem_85s_20m.jp2"),
    ("nasa_lro.glb",         "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Lunar%20Reconnaissance%20Orbiter%20(A)/Lunar%20Reconnaissance%20Orbiter%20(A).glb"),
    ("jupiter_2k.jpg",       "https://www.solarsystemscope.com/textures/download/2k_jupiter.jpg"),
    ("europa_color_4k.jpg",  "https://raw.githubusercontent.com/goldisgold1/yt-animation-factory/niche/dizzy-cosmos/studio/public/spacerace_assets/textures/europa_color_4k.jpg"),
    ("earth_2k.jpg",         "https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/planets/earth_atmos_2048.jpg"),
    ("earth_clouds_1k.png",  "https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/planets/earth_clouds_1024.png"),
    ("earth_lights_2k.png",  "https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/planets/earth_lights_2048.png"),
    ("earth_spec_2k.jpg",    "https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/planets/earth_specular_2048.jpg"),
    ("voyager.glb",          "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Voyager%20Probe%20(A)/Voyager%20Probe%20(A).glb"),
    ("jwst.glb",             "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/James%20Webb%20Space%20Telescope%20(A)/James%20Webb%20Space%20Telescope%20(A).glb"),
]
for fn, url in downloads:
    dst = f"{ASSETS}/{fn}"
    if not os.path.exists(dst) or os.path.getsize(dst) < 40000:
        print(f">>> Pulling verified asset {fn} ...")
        subprocess.run(["curl", "-s", "-L", "-A", "Mozilla/5.0", "-o", dst, url], check=True)
        print(f"    Saved {fn}: {os.path.getsize(dst):,} bytes")

# 2. Ensure REAL 20m/pixel NASA Shackleton Crater South Pole Float32 DEM exists (install gdal-bin if missing)
dem_npy = f"{ASSETS}/shackleton_real_dem_400.npy"
if not os.path.exists(dem_npy):
    import shutil as _sh
    if not _sh.which("gdalinfo"):
        print(">>> Installing gdal-bin for NASA LOLA JP2 decoding...")
        subprocess.run(["apt-get", "-qq", "update"], check=True)
        subprocess.run(["apt-get", "-qq", "install", "-y", "gdal-bin"], check=True)
    print(">>> Extracting REAL NASA LOLA 20m/pixel Shackleton Crater Float32 elevation grid...")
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

bpy_path = f"{WORK}/blender_10families_v4.py"
bpy_src = r'''
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, noise as mnoise

ASSETS = "/content/blender_work/assets"
OUT_ROOT = os.environ.get("DC_OUT_ROOT", "/content/v5_local_out")
OUT_STILLS = f"{OUT_ROOT}/stills"
OUT_VIDEOS = f"{OUT_ROOT}/videos"
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "stills_v4_only"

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

def add_starfield_world(scene, density=380.0, strength=0.55):
    wn = scene.world.node_tree
    bg = wn.nodes.get("Background")
    tc = wn.nodes.new("ShaderNodeTexCoord")
    vor = wn.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = density
    wn.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
    cr = wn.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0;   cr.color_ramp.elements[0].color = (1, 1, 1, 1)
    cr.color_ramp.elements[1].position = 0.026; cr.color_ramp.elements[1].color = (0, 0, 0, 1)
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

def make_cam(scene, name, loc, target, lens=44.0, dof_dist=None, fstop=4.0, ortho_scale=None):
    cd = bpy.data.cameras.new(name)
    if ortho_scale is not None:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho_scale
    else:
        cd.lens = lens
    cd.clip_start = 0.05; cd.clip_end = 1800.0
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
    m_kapton = bpy.data.materials.new("M_NASA_GoldKapton_MLI")
    m_kapton.use_nodes = True
    kt = m_kapton.node_tree; kb = kt.nodes.get("Principled BSDF")
    kb.inputs["Base Color"].default_value = (0.86, 0.58, 0.11, 1.0)
    kb.inputs["Metallic"].default_value = 0.94; kb.inputs["Roughness"].default_value = 0.24
    kg = kt.nodes.new("ShaderNodeNewGeometry")
    kv = kt.nodes.new("ShaderNodeTexVoronoi"); kv.inputs["Scale"].default_value = 26.0
    kn = kt.nodes.new("ShaderNodeTexNoise");   kn.inputs["Scale"].default_value = 18.0; kn.inputs["Detail"].default_value = 8.0
    kt.links.new(kg.outputs["Position"], kv.inputs["Vector"])
    kt.links.new(kg.outputs["Position"], kn.inputs["Vector"])
    km = kt.nodes.new("ShaderNodeMath"); km.operation = 'MULTIPLY_ADD'; km.inputs[1].default_value = 0.55
    kt.links.new(kv.outputs["Distance"], km.inputs[0]); kt.links.new(kn.outputs["Fac"], km.inputs[2])
    kbp = kt.nodes.new("ShaderNodeBump"); kbp.inputs["Strength"].default_value = 0.34; kbp.inputs["Distance"].default_value = 0.015
    kt.links.new(km.outputs["Value"], kbp.inputs["Height"])
    kt.links.new(kbp.outputs["Normal"], kb.inputs["Normal"])

    m_solar = bpy.data.materials.new("M_NASA_SolarCellArray")
    m_solar.use_nodes = True
    st = m_solar.node_tree; sb = st.nodes.get("Principled BSDF")
    sb.inputs["Metallic"].default_value = 0.44; sb.inputs["Roughness"].default_value = 0.14
    sb.inputs["Coat Weight"].default_value = 0.65; sb.inputs["Coat Roughness"].default_value = 0.08
    sg = st.nodes.new("ShaderNodeTexCoord")
    brick = st.nodes.new("ShaderNodeTexBrick"); brick.offset = 0.0
    brick.inputs["Color1"].default_value = (0.015, 0.045, 0.14, 1.0)
    brick.inputs["Color2"].default_value = (0.022, 0.060, 0.19, 1.0)
    brick.inputs["Mortar"].default_value = (0.56,  0.62,  0.72, 1.0)
    brick.inputs["Scale"].default_value = 18.0; brick.inputs["Mortar Size"].default_value = 0.022
    brick.inputs["Brick Width"].default_value = 0.55; brick.inputs["Row Height"].default_value = 0.25
    st.links.new(sg.outputs["Generated"], brick.inputs["Vector"])
    st.links.new(brick.outputs["Color"], sb.inputs["Base Color"])
    sbp = st.nodes.new("ShaderNodeBump"); sbp.inputs["Strength"].default_value = 0.14; sbp.inputs["Distance"].default_value = 0.005
    st.links.new(brick.outputs["Fac"], sbp.inputs["Height"])
    st.links.new(sbp.outputs["Normal"], sb.inputs["Normal"])

    m_metal = bpy.data.materials.new("M_NASA_TitaniumAlloy")
    m_metal.use_nodes = True
    mb = m_metal.node_tree.nodes.get("Principled BSDF")
    mb.inputs["Base Color"].default_value = (0.74, 0.76, 0.80, 1.0)
    mb.inputs["Metallic"].default_value = 0.84; mb.inputs["Roughness"].default_value = 0.26
    return m_kapton, m_solar, m_metal

def import_normalized_glb(scene, filepath, target_extent, name_prefix, upgrade_pbr=True, prune_stray=False):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=filepath)
    new_objs = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new_objs if o.type == 'MESH']
    bpy.context.view_layer.update()

    # Optional: hide tiny detached stray calibration/nameplate meshes far from main spacecraft cluster (e.g. JWST glTF scrap)
    if prune_stray and len(meshes) > 3:
        centers = []
        sizes = []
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
            if sz < max_sz * 0.14 and (c - med_c).length > max_sz * 0.55:
                m.hide_render = True; m.hide_viewport = True
            else:
                kept.append(m)
        if kept:
            meshes = kept

    if upgrade_pbr:
        m_kapton, m_solar, m_metal = build_aerospace_pbr_pack()
        m_mirror = bpy.data.materials.new("M_JWST_GoldMirror")
        m_mirror.use_nodes = True
        mb = m_mirror.node_tree.nodes.get("Principled BSDF")
        mb.inputs["Base Color"].default_value = (0.96, 0.72, 0.14, 1.0)
        mb.inputs["Metallic"].default_value = 0.99
        mb.inputs["Roughness"].default_value = 0.08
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
                if ("mirror" in cname or "primary" in cname):
                    m.data.materials[idx] = m_mirror
                elif ("solar" in cname or "panel" in cname or (b > r + 0.04)):
                    m.data.materials[idx] = m_solar
                elif ("gold" in cname or "foil" in cname or "mli" in cname or (r > b + 0.10 and g > b + 0.05)):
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
# LOCKED 9.7 / 9.6 / 9.2 SLICES (A1, B1, C1 - run in videos / stills_all mode)
# ==============================================================================
def build_A1_moon_terminator(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 64)
    scene.cycles.feature_set = 'EXPERIMENTAL'; scene.cycles.dicing_rate = 1.0
    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=140, radius=2.6, location=(0,0,0))
    moon = bpy.context.active_object; moon.name = "SM_NASA_Moon_Cycles"; bpy.ops.object.shade_smooth()
    sub = moon.modifiers.new("AdaptiveSub", 'SUBSURF'); sub.subdivision_type = 'CATMULL_CLARK'; sub.levels = 2; sub.render_levels = 3
    if hasattr(moon.cycles, "use_adaptive_subdivision"):
        moon.cycles.use_adaptive_subdivision = True; moon.cycles.dicing_rate = 1.0
    mat = bpy.data.materials.new("M_NASA_LRO_LOLA_Moon"); mat.use_nodes = True; mat.cycles.displacement_method = 'BOTH'
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.96; bsdf.inputs["Specular IOR Level"].default_value = 0.06
    tex_col = nt.nodes.new("ShaderNodeTexImage"); img_col = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif"); img_col.colorspace_settings.name = 'sRGB'; tex_col.image = img_col
    nt.links.new(tex_col.outputs["Color"], bsdf.inputs["Base Color"])
    tex_dem = nt.nodes.new("ShaderNodeTexImage"); img_dem = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); img_dem.colorspace_settings.name = 'Non-Color'; tex_dem.image = img_dem
    disp = nt.nodes.new("ShaderNodeDisplacement"); disp.inputs["Midlevel"].default_value = 0.5; disp.inputs["Scale"].default_value = 0.085
    nt.links.new(tex_dem.outputs["Color"], disp.inputs["Height"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"]); nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
    moon.data.materials.append(mat)
    aim_sun(scene, "Sun_Solar", from_pos=(-14.0, -3.2, 2.2), to_pos=(0, 0, 0), energy=6.8, angle_deg=0.53)
    target = bpy.data.objects.new("CamTarget", None); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Moon", (0, -9.2, 0.0), (0, 0, 0), lens=44.0); track_to(cam, target)
    moon.rotation_euler = (math.radians(14), 0, math.radians(-110)); moon.keyframe_insert("rotation_euler", frame=1)
    moon.rotation_euler = (math.radians(24), 0, math.radians(-92));  moon.keyframe_insert("rotation_euler", frame=186); set_bezier(moon)
    cam.location = (0.0, -9.2, 0.0); cam.keyframe_insert("location", frame=1)
    cam.location = (1.3, -6.6, -0.45); cam.keyframe_insert("location", frame=90)
    cam.location = (1.6, -4.65, -1.25); cam.keyframe_insert("location", frame=186); set_bezier(cam)
    target.location = (0.0, 0.0, 0.0); target.keyframe_insert("location", frame=1)
    target.location = (-0.25, 0.0, -0.78); target.keyframe_insert("location", frame=186); set_bezier(target)
    render_shot(scene, "A1_cycles_moon_terminator", hero_frame=138, f_start=1, f_end=186, mode=mode)

def build_B1_nasa_lro_flyby(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=360.0, strength=0.42)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=110, radius=18.0, location=(0, 7.5, -19.8))
    moon = bpy.context.active_object; bpy.ops.object.shade_smooth()
    m_moon = bpy.data.materials.new("M_MoonLimb_V3"); m_moon.use_nodes = True; nt = m_moon.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.96; bsdf.inputs["Specular IOR Level"].default_value = 0.05
    tc = nt.nodes.new("ShaderNodeTexImage"); tc.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif")
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Bright"].default_value = -0.04; bc.inputs["Contrast"].default_value = 0.12
    nt.links.new(tc.outputs["Color"], bc.inputs["Color"]); nt.links.new(bc.outputs["Color"], bsdf.inputs["Base Color"])
    td = nt.nodes.new("ShaderNodeTexImage"); img_d = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); img_d.colorspace_settings.name = 'Non-Color'; td.image = img_d
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.85; bp.inputs["Distance"].default_value = 0.25
    nt.links.new(td.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"]); moon.data.materials.append(m_moon)
    lro_root = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 2.6, "LRO", upgrade_pbr=True)
    aim_sun(scene, "Sun_Space", from_pos=(-18.0, -5.5, 4.2), to_pos=(0, 0, -2.0), energy=7.6, angle_deg=0.53)
    rk = bpy.data.lights.new("Earthshine_Rim", type='AREA'); rk.energy = 28.0; rk.size = 4.0; rk.color = (0.58, 0.78, 1.0)
    rko = bpy.data.objects.new("Earthshine_Rim", rk); scene.collection.objects.link(rko); rko.location = (5.5, 2.5, 2.5)
    rko.rotation_euler = (Vector((0,0,0)) - rko.location).to_track_quat('-Z', 'Y').to_euler()
    target = bpy.data.objects.new("LRO_Target", None); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_LRO", (0.7, -5.6, 1.25), (0, 0, 0.25), lens=48.0, dof_dist=5.7, fstop=4.5); track_to(cam, target)
    lro_root.location = (-1.4, 0.4, 0.72); lro_root.keyframe_insert("location", frame=1)
    lro_root.location = (1.1, -0.3, 0.28); lro_root.keyframe_insert("location", frame=168)
    lro_root.rotation_euler = (math.radians(16), math.radians(-18), math.radians(28)); lro_root.keyframe_insert("rotation_euler", frame=1)
    lro_root.rotation_euler = (math.radians(24), math.radians(-8),  math.radians(52)); lro_root.keyframe_insert("rotation_euler", frame=168); set_bezier(lro_root)
    target.location = (-0.8, 0.2, 0.55); target.keyframe_insert("location", frame=1)
    target.location = (0.6, -0.1, 0.25); target.keyframe_insert("location", frame=168); set_bezier(target)
    render_shot(scene, "B1_cycles_nasa_lro_flyby", hero_frame=84, f_start=1, f_end=168, mode=mode)

def build_C1_europa_cutaway(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=380.0, strength=0.45)
    def make_cut_mat(name, col1, col2, rough, bump_str, noise_scale, emit_str=0.0, trans=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = rough
        if trans > 0: bs.inputs["Transmission Weight"].default_value = trans; bs.inputs["IOR"].default_value = 1.333
        gn = nt.nodes.new("ShaderNodeNewGeometry"); ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale; ns.inputs["Detail"].default_value = 10.0; ns.inputs["Roughness"].default_value = 0.65
        nt.links.new(gn.outputs["Position"], ns.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.28; cr.color_ramp.elements[0].color = (*col1, 1.0)
        cr.color_ramp.elements[1].position = 0.74; cr.color_ramp.elements[1].color = (*col2, 1.0)
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.04
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        if emit_str > 0: nt.links.new(cr.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emit_str
        return m
    m_ice_ext = bpy.data.materials.new("M_Europa_Ext4K"); m_ice_ext.use_nodes = True; nt = m_ice_ext.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.42; bs.inputs["Specular IOR Level"].default_value = 0.16
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg"); nt.links.new(ti.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.22; bp.inputs["Distance"].default_value = 0.015
    nt.links.new(ti.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    m_ice_cut = make_cut_mat("M_Cut_IceShell",   (0.68, 0.84, 0.96), (0.94, 0.98, 1.0),  0.25, 0.18, 12.0, emit_str=0.06)
    m_ocean   = make_cut_mat("M_Cut_SubOcean",   (0.015, 0.24, 0.62),(0.06, 0.56, 0.92), 0.08, 0.06,  6.5, emit_str=0.32, trans=0.35)
    m_mantle  = make_cut_mat("M_Cut_RockMantle", (0.14, 0.08, 0.05), (0.36, 0.20, 0.11), 0.88, 0.60,  8.5)
    m_core    = make_cut_mat("M_Cut_MagmaCore",  (0.75, 0.12, 0.02), (1.0,  0.76, 0.24), 0.35, 0.25,  4.8, emit_str=4.2)
    def make_cut_shell(name, rad, ext_mat, cut_mat, cut=True):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=140, ring_count=100, radius=rad, location=(0,0,0))
        ob = bpy.context.active_object; ob.name = name; bpy.ops.object.shade_smooth(); ob.data.materials.append(ext_mat)
        if cut:
            bpy.ops.mesh.primitive_cube_add(size=6.0, location=(3.0, -3.0, 3.0))
            cut_obj = bpy.context.active_object; cut_obj.name = name + "_Cutter"; cut_obj.data.materials.append(cut_mat)
            cut_obj.hide_render = True; cut_obj.hide_viewport = True; ob.data.materials.append(cut_mat)
            b = ob.modifiers.new("WedgeCut", 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.object = cut_obj
        return ob
    s_ice = make_cut_shell("Europa_IceCrust", 2.58, m_ice_ext, m_ice_cut, cut=True)
    s_ice.rotation_euler = (0, 0, math.radians(-55))
    make_cut_shell("Europa_SubOcean", 2.32, m_ocean, m_ocean, cut=True)
    make_cut_shell("Europa_RockyMantle", 1.72, m_mantle, m_mantle, cut=True)
    make_cut_shell("Europa_HotCore", 0.90, m_core, m_core, cut=False)
    aim_sun(scene, "Sun_Cut", from_pos=(-12.0, -9.0, 7.5), to_pos=(0, 0, 0), energy=6.5, angle_deg=0.8)
    fd = bpy.data.lights.new("Fill_Wedge", type='AREA'); fd.energy = 80.0; fd.size = 5.5; fd.color = (0.82, 0.92, 1.0)
    fo = bpy.data.objects.new("Fill_Wedge", fd); scene.collection.objects.link(fo); fo.location = (5.4, -5.8, 4.4)
    fo.rotation_euler = (Vector((0,0,0)) - fo.location).to_track_quat('-Z', 'Y').to_euler()
    cam = make_cam(scene, "Cam_Cutaway", (4.9, -7.2, 3.5), (0.05, 0.0, 0.0), lens=46.0)
    cam.location = (4.9, -7.2, 3.5); cam.keyframe_insert("location", frame=1)
    cam.location = (3.6, -6.1, 2.7); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "C1_cycles_europa_3d_cutaway", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V5 POLISH 1 (A2): REAL 20M/PX NASA SHACKLETON CRATER DEM - RADIAL BASIN CONTOUR CLAMP!
# ==============================================================================
def build_A2_shackleton_real_dem(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 64)
    scene.view_settings.exposure = 0.08
    terr, z_min, z_max = build_real_dem_mesh(scene, "SM_Real_NASA_Shackleton_DEM", f"{ASSETS}/shackleton_real_dem_400.npy", size=54.0, height_scale=7.4)

    mat = bpy.data.materials.new("M_RealDEM_Shackleton_V5"); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.95; bsdf.inputs["Specular IOR Level"].default_value = 0.06
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    n_macro = nt.nodes.new("ShaderNodeTexNoise"); n_macro.inputs["Scale"].default_value = 0.48; n_macro.inputs["Detail"].default_value = 12.0; n_macro.inputs["Roughness"].default_value = 0.70
    n_micro = nt.nodes.new("ShaderNodeTexNoise"); n_micro.inputs["Scale"].default_value = 7.5;  n_micro.inputs["Detail"].default_value = 10.0; n_micro.inputs["Roughness"].default_value = 0.74
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 2.2
    nt.links.new(geom.outputs["Position"], n_macro.inputs["Vector"])
    nt.links.new(geom.outputs["Position"], n_micro.inputs["Vector"])
    nt.links.new(geom.outputs["Position"], vor.inputs["Vector"])
    albedo = nt.nodes.new("ShaderNodeValToRGB")
    albedo.color_ramp.elements[0].position = 0.24; albedo.color_ramp.elements[0].color = (0.055, 0.058, 0.064, 1.0)
    albedo.color_ramp.elements[1].position = 0.78; albedo.color_ramp.elements[1].color = (0.25,  0.255, 0.265, 1.0)
    nt.links.new(n_macro.outputs["Fac"], albedo.inputs["Fac"]); nt.links.new(albedo.outputs["Color"], bsdf.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.26
    nt.links.new(vor.outputs["Distance"], mh.inputs[0]); nt.links.new(n_micro.outputs["Fac"], mh.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.78; bump.inputs["Distance"].default_value = 0.16
    nt.links.new(mh.outputs["Value"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Delicate scientific LOLA cyan elevation lines CLAMPED strictly inside Shackleton crater basin (zero corner bleed!)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
    mult = nt.nodes.new("ShaderNodeMath"); mult.operation = 'MULTIPLY'; mult.inputs[1].default_value = 2.6; nt.links.new(sep.outputs["Z"], mult.inputs[0])
    frac = nt.nodes.new("ShaderNodeMath"); frac.operation = 'FRACT'; nt.links.new(mult.outputs["Value"], frac.inputs[0])
    subh = nt.nodes.new("ShaderNodeMath"); subh.operation = 'SUBTRACT'; subh.inputs[1].default_value = 0.5; nt.links.new(frac.outputs["Value"], subh.inputs[0])
    absd = nt.nodes.new("ShaderNodeMath"); absd.operation = 'ABSOLUTE'; nt.links.new(subh.outputs["Value"], absd.inputs[0])
    lmask = nt.nodes.new("ShaderNodeMapRange"); lmask.interpolation_type = 'SMOOTHSTEP'; lmask.inputs["From Min"].default_value = 0.483; lmask.inputs["From Max"].default_value = 0.496
    nt.links.new(absd.outputs["Value"], lmask.inputs["Value"])
    pit_mask = nt.nodes.new("ShaderNodeMapRange"); pit_mask.interpolation_type = 'SMOOTHSTEP'
    pit_mask.inputs["From Min"].default_value = z_min + (z_max - z_min) * 0.52
    pit_mask.inputs["From Max"].default_value = z_min + (z_max - z_min) * 0.10
    pit_mask.inputs["To Min"].default_value = 0.0; pit_mask.inputs["To Max"].default_value = 0.88
    nt.links.new(sep.outputs["Z"], pit_mask.inputs["Value"])
    # Radial basin mask centered on Shackleton pit (x=3.5, y=6.5) so zero stray contours appear on outer rim corners
    xy_pos = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], xy_pos.inputs["X"]); nt.links.new(sep.outputs["Y"], xy_pos.inputs["Y"])
    rdist = nt.nodes.new("ShaderNodeVectorMath"); rdist.operation = 'DISTANCE'; rdist.inputs[1].default_value = (3.5, 6.5, 0.0)
    nt.links.new(xy_pos.outputs["Vector"], rdist.inputs[0])
    rmask = nt.nodes.new("ShaderNodeMapRange"); rmask.interpolation_type = 'SMOOTHSTEP'
    rmask.inputs["From Min"].default_value = 11.5; rmask.inputs["From Max"].default_value = 7.5
    rmask.inputs["To Min"].default_value = 0.0; rmask.inputs["To Max"].default_value = 1.0
    nt.links.new(rdist.outputs["Value"], rmask.inputs["Value"])
    em1 = nt.nodes.new("ShaderNodeMath"); em1.operation = 'MULTIPLY'
    nt.links.new(lmask.outputs["Result"], em1.inputs[0]); nt.links.new(pit_mask.outputs["Result"], em1.inputs[1])
    emit = nt.nodes.new("ShaderNodeMath"); emit.operation = 'MULTIPLY'
    nt.links.new(em1.outputs["Value"], emit.inputs[0]); nt.links.new(rmask.outputs["Result"], emit.inputs[1])
    bsdf.inputs["Emission Color"].default_value = (0.12, 0.72, 1.0, 1.0)
    nt.links.new(emit.outputs["Value"], bsdf.inputs["Emission Strength"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    terr.data.materials.append(mat)

    aim_sun(scene, "Sun_SouthPole_Graze", from_pos=(-34.0, -10.0, 6.4), to_pos=(1.0, 3.0, -1.0), energy=8.6, angle_deg=0.53)
    target = bpy.data.objects.new("CraterTarget", None); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Crater", (-3.5, -24.0, 16.5), (0.8, 3.2, -1.2), lens=36.0, dof_dist=27.0, fstop=6.3)
    track_to(cam, target)
    cam.location = (-5.0, -25.5, 17.5); cam.keyframe_insert("location", frame=1)
    cam.location = (-1.5, -16.5, 11.8); cam.keyframe_insert("location", frame=214); set_bezier(cam)
    target.location = (0.8, 3.2, -1.2); target.keyframe_insert("location", frame=1)
    target.location = (1.6, 5.2, -1.8); target.keyframe_insert("location", frame=214); set_bezier(target)
    render_shot(scene, "A2_cycles_shackleton_real_dem", hero_frame=105, f_start=1, f_end=214, mode=mode)

# ==============================================================================
# V5 REBUILD 2 (B2): 85MM TELEPHOTO JUPITER GREAT RED SPOT + RAZOR-ROUND EUROPA TRANSIT!
# Modeled directly against competitor 01_3D_jupiter_grs_moon_04.png (zero edge distortion, zero shadow bar!)
# ==============================================================================
def build_B2_jupiter_system(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=420.0, strength=0.65)
    sun_dir = Vector((22.0, -7.2, 3.6)).normalized()

    def planet(name, rad, loc, tex_path, rough=0.86, bump_path=None, bump_str=0.2, contrast=0.0, tint=None):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=rad, location=loc)
        ob = bpy.context.active_object; ob.name = name; bpy.ops.object.shade_smooth()
        m = bpy.data.materials.new("M_" + name); m.use_nodes = True
        nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Specular IOR Level"].default_value = 0.16 if name == "Europa" else 0.05
        ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(tex_path)
        prev = ti.outputs["Color"]
        if contrast != 0.0:
            bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Bright"].default_value = -0.02; bc.inputs["Contrast"].default_value = contrast
            nt.links.new(prev, bc.inputs["Color"]); prev = bc.outputs["Color"]
        if tint is not None:
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 0.38
            mx.inputs[7].default_value = (*tint, 1.0)
            nt.links.new(prev, mx.inputs[6]); prev = mx.outputs[2]
        nt.links.new(prev, bs.inputs["Base Color"])
        if bump_path:
            tb = nt.nodes.new("ShaderNodeTexImage"); ib = bpy.data.images.load(bump_path); ib.colorspace_settings.name = 'Non-Color'; tb.image = ib
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.018
            nt.links.new(tb.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        ob.data.materials.append(m)
        return ob

    # Massive sunlit Jupiter filling left 72% with curved right atmospheric limb & Great Red Spot clearly illuminated!
    jup = planet("Jupiter", 7.4, (-2.6, 5.5, -0.35), f"{ASSETS}/jupiter_2k.jpg", rough=0.84, contrast=0.14)
    # Subtle atmospheric limb haze around Jupiter (zero shadow casting!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=140, ring_count=96, radius=7.52, location=(-2.6, 5.5, -0.35))
    jatmo = bpy.context.active_object; jatmo.name = "Jupiter_Atmo"; bpy.ops.object.shade_smooth()
    jatmo.visible_shadow = False
    ja = bpy.data.materials.new("M_JupAtmo"); ja.use_nodes = True; jnt = ja.node_tree; jnt.nodes.clear()
    jout = jnt.nodes.new("ShaderNodeOutputMaterial")
    jtr = jnt.nodes.new("ShaderNodeBsdfTransparent")
    jem = jnt.nodes.new("ShaderNodeEmission"); jem.inputs["Color"].default_value = (0.92, 0.84, 0.72, 1.0); jem.inputs["Strength"].default_value = 1.65
    jmix = jnt.nodes.new("ShaderNodeMixShader")
    jlw = jnt.nodes.new("ShaderNodeLayerWeight"); jlw.inputs["Blend"].default_value = 0.24
    jcr = jnt.nodes.new("ShaderNodeValToRGB")
    jcr.color_ramp.elements[0].position = 0.56; jcr.color_ramp.elements[0].color = (0,0,0,1)
    jcr.color_ramp.elements[1].position = 0.98; jcr.color_ramp.elements[1].color = (0.75,0.75,0.75,1)
    jgn = jnt.nodes.new("ShaderNodeNewGeometry")
    jdot = jnt.nodes.new("ShaderNodeVectorMath"); jdot.operation = 'DOT_PRODUCT'; jdot.inputs[1].default_value = tuple(sun_dir)
    jnt.links.new(jgn.outputs["Normal"], jdot.inputs[0])
    jday = jnt.nodes.new("ShaderNodeMapRange"); jday.inputs["From Min"].default_value = -0.15; jday.inputs["From Max"].default_value = 0.45; jday.inputs["To Min"].default_value = 0.0; jday.inputs["To Max"].default_value = 1.0
    jnt.links.new(jdot.outputs["Value"], jday.inputs["Value"])
    jmul = jnt.nodes.new("ShaderNodeMath"); jmul.operation = 'MULTIPLY'
    jnt.links.new(jlw.outputs["Facing"], jcr.inputs["Fac"])
    jnt.links.new(jcr.outputs["Color"], jmul.inputs[0]); jnt.links.new(jday.outputs["Result"], jmul.inputs[1])
    jnt.links.new(jmul.outputs["Value"], jmix.inputs["Fac"]); jnt.links.new(jtr.outputs["BSDF"], jmix.inputs[1]); jnt.links.new(jem.outputs["Emission"], jmix.inputs[2])
    jnt.links.new(jmix.outputs["Shader"], jout.inputs["Surface"]); jatmo.data.materials.append(ja)

    # Crisp circular Europa in dramatic half-lit foreground transit (zero shadow cast across Jupiter!)
    eur = planet("Europa", 1.15, (0.95, -5.2, -1.05), f"{ASSETS}/europa_color_4k.jpg", rough=0.42, bump_path=f"{ASSETS}/europa_color_4k.jpg", bump_str=0.26, contrast=0.08)
    eur.visible_shadow = False
    # Distant sulfur-tinted Callisto/Io floating cleanly in right dark starfield for multi-moon scale!
    io_m = planet("IoDistant", 0.48, (6.2, -1.2, 1.65), f"{ASSETS}/lroc_color_8k.tif", rough=0.90, bump_path=f"{ASSETS}/ldem_16_uint.tif", bump_str=0.45, tint=(1.0, 0.82, 0.48))
    io_m.visible_shadow = False

    # Right-side hard solar key matching competitor 01_3D_jupiter_grs_moon_04.png (bright right limb, deep left terminator fade!)
    aim_sun(scene, "Sun_Jupiter", from_pos=(22.0, -7.2, 3.6), to_pos=(-1.0, 2.0, 0.0), energy=6.8, angle_deg=0.5)
    # 85mm telephoto cinema camera -> 100% RAZOR-ROUND MOONS with ZERO perspective oval warp!
    cam = make_cam(scene, "Cam_Jup", (0.5, -26.5, 0.25), (0.35, 1.0, -0.15), lens=85.0)
    cam.location = (0.5, -26.5, 0.25); cam.keyframe_insert("location", frame=1)
    cam.location = (1.1, -23.8, 0.05); cam.keyframe_insert("location", frame=168); set_bezier(cam)

    # Rotate Jupiter so Great Red Spot is squarely framed in the sunlit upper-center band!
    for ob, start_z, speed in [(jup, 28, 14), (eur, -65, 28), (io_m, -25, 22)]:
        ob.rotation_euler = (math.radians(-6) if ob == jup else 0, 0, math.radians(start_z)); ob.keyframe_insert("rotation_euler", frame=1)
        ob.rotation_euler = (math.radians(-6) if ob == jup else 0, 0, math.radians(start_z + speed)); ob.keyframe_insert("rotation_euler", frame=168); set_bezier(ob)
    render_shot(scene, "B2_cycles_jupiter_moons", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V5 CINEMA ARCHITECTURE REBUILD (C2): LUXURY HEX-LATTICE BIODOMES + REAL BLUE SOLAR WINGS + LUNAR ROVER!
# ==============================================================================
def build_C2_lunar_base_surface(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=460.0, strength=0.42)
    random.seed(42)

    # Real 20m/px NASA Shackleton crater terrain surrounding flat sintered base pad
    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy")
    ny, nx = dem.shape
    mesh = bpy.data.meshes.new("SM_LunarBaseGround")
    ground = bpy.data.objects.new("SM_LunarBaseGround", mesh); scene.collection.objects.link(ground)
    bm = bmesh.new(); size = 90.0; bmesh.ops.create_grid(bm, x_segments=260, y_segments=260, size=size * 0.5)
    half = size * 0.5
    for v in bm.verts:
        u = (v.co.x + half) / size; w = (v.co.y + half) / size
        ix = min(nx - 1, max(0, int(round(u * (nx - 1))))); iy = min(ny - 1, max(0, int(round(w * (ny - 1)))))
        d_pad = math.hypot(v.co.x - 0.8, v.co.y - 5.5)
        pad_blend = min(1.0, max(0.0, (d_pad - 8.5) / 9.0))
        ridge_boost = max(0.0, (v.co.y - 12.0) * 0.16)
        v.co.z = (float(dem[iy, ix]) - 0.44) * 6.4 * pad_blend + ridge_boost * (0.6 + 0.4 * float(dem[iy, ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()

    # Gritty charcoal lunar regolith with fine craters & specular dust sheen
    mg = bpy.data.materials.new("M_Regolith_V5"); mg.use_nodes = True; nt = mg.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.94; bs.inputs["Specular IOR Level"].default_value = 0.08
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 14.0; n1.inputs["Roughness"].default_value = 0.74
    n2 = nt.nodes.new("ShaderNodeTexVoronoi"); n2.inputs["Scale"].default_value = 3.8
    nt.links.new(gn.outputs["Position"], n1.inputs["Vector"]); nt.links.new(gn.outputs["Position"], n2.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.24; cr.color_ramp.elements[0].color = (0.055, 0.058, 0.065, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.165, 0.172, 0.184, 1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.30
    nt.links.new(n2.outputs["Distance"], mh.inputs[0]); nt.links.new(n1.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.76; bp.inputs["Distance"].default_value = 0.16
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    ground.data.materials.append(mg)

    def pbr_mat(name, col, met, rough, emit=0.0, trans=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1.0); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rough
        if trans > 0: b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = 1.52
        if emit > 0: b.inputs["Emission Color"].default_value = (*col, 1.0); b.inputs["Emission Strength"].default_value = emit
        return m

    m_bronze_hex = pbr_mat("M_DarkBronzeTitanium", (0.20, 0.17, 0.14), 0.94, 0.24)
    m_dark_steel = pbr_mat("M_DarkSteel",          (0.14, 0.15, 0.17), 0.88, 0.30)
    m_glass      = pbr_mat("M_SmokyDomeGlass",     (0.55, 0.68, 0.80), 0.04, 0.04, trans=0.88)
    m_floor      = pbr_mat("M_HabitatDeck",        (0.32, 0.31, 0.30), 0.20, 0.55)
    m_warm_led   = pbr_mat("M_WarmHabLED",         (1.0,  0.76, 0.42), 0.0,  0.10, emit=9.5)
    m_cool_led   = pbr_mat("M_CoolWorkLED",        (0.86, 0.94, 1.0),  0.0,  0.10, emit=14.0)
    m_amber_pad  = pbr_mat("M_AmberBeacon",        (1.0,  0.48, 0.08), 0.0,  0.10, emit=10.0)
    m_gold       = pbr_mat("M_KaptonGold",         (0.86, 0.58, 0.10), 0.96, 0.22)
    m_white_hab  = pbr_mat("M_SpaceWhite",         (0.78, 0.80, 0.83), 0.18, 0.36)
    m_visor      = pbr_mat("M_GoldVisor",          (0.88, 0.52, 0.06), 0.98, 0.06)
    m_tire       = pbr_mat("M_RoverMeshTire",      (0.10, 0.10, 0.11), 0.45, 0.72)

    # Organic variegated botanical foliage shader (ZERO plastic flat green!)
    m_foliage = bpy.data.materials.new("M_BotanicalCanopy"); m_foliage.use_nodes = True; fnt = m_foliage.node_tree; fb = fnt.nodes.get("Principled BSDF")
    fb.inputs["Roughness"].default_value = 0.62; fb.inputs["Subsurface Weight"].default_value = 0.28
    fgn = fnt.nodes.new("ShaderNodeNewGeometry"); fns = fnt.nodes.new("ShaderNodeTexNoise"); fns.inputs["Scale"].default_value = 9.0; fns.inputs["Detail"].default_value = 8.0
    fnt.links.new(fgn.outputs["Position"], fns.inputs["Vector"])
    fcr = fnt.nodes.new("ShaderNodeValToRGB")
    fcr.color_ramp.elements[0].position = 0.28; fcr.color_ramp.elements[0].color = (0.04, 0.14, 0.03, 1.0)
    fcr.color_ramp.elements[1].position = 0.76; fcr.color_ramp.elements[1].color = (0.18, 0.36, 0.07, 1.0)
    fnt.links.new(fns.outputs["Fac"], fcr.inputs["Fac"]); fnt.links.new(fcr.outputs["Color"], fb.inputs["Base Color"])

    # FIXED Deep-Navy Silicon Solar Cell Grid using (X, Z) coords so vertical panels show crisp cells, NEVER white mortar!
    m_solar = bpy.data.materials.new("M_TowerSolar_V5"); m_solar.use_nodes = True
    st = m_solar.node_tree; sb = st.nodes.get("Principled BSDF")
    sb.inputs["Metallic"].default_value = 0.52; sb.inputs["Roughness"].default_value = 0.12
    sb.inputs["Coat Weight"].default_value = 0.85; sb.inputs["Coat Roughness"].default_value = 0.05
    sg = st.nodes.new("ShaderNodeTexCoord")
    ssep = st.nodes.new("ShaderNodeSeparateXYZ"); st.links.new(sg.outputs["Generated"], ssep.inputs["Vector"])
    scomb = st.nodes.new("ShaderNodeCombineXYZ")
    st.links.new(ssep.outputs["X"], scomb.inputs["X"]); st.links.new(ssep.outputs["Z"], scomb.inputs["Y"])
    br = st.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Color1"].default_value = (0.008, 0.032, 0.12, 1.0)
    br.inputs["Color2"].default_value = (0.014, 0.048, 0.17, 1.0)
    br.inputs["Mortar"].default_value = (0.52,  0.60,  0.72, 1.0)
    br.inputs["Scale"].default_value = 10.0; br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Brick Width"].default_value = 0.45; br.inputs["Row Height"].default_value = 0.22
    st.links.new(scomb.outputs["Vector"], br.inputs["Vector"])
    st.links.new(br.outputs["Color"], sb.inputs["Base Color"])
    sbp = st.nodes.new("ShaderNodeBump"); sbp.inputs["Strength"].default_value = 0.15; sbp.inputs["Distance"].default_value = 0.004
    st.links.new(br.outputs["Fac"], sbp.inputs["Height"]); st.links.new(sbp.outputs["Normal"], sb.inputs["Normal"])

    # 3 Luxury High-Subdivision Hexagonal Honeycomb Geodesic Biodomes (matching & beating competitor 07 & 08!)
    dome_specs = [(2.6, 5.2, 2.75), (-2.8, 7.2, 1.95), (7.0, 8.6, 1.55)]
    for idx_d, (dx, dy, rad) in enumerate(dome_specs):
        # Stepped armored base collar + perimeter recessed floor deck
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=rad * 1.06, depth=0.45, location=(dx, dy, -0.08))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=rad * 0.94, depth=0.14, location=(dx, dy, 0.16))
        bpy.context.active_object.data.materials.append(m_floor)

        # Interior multi-level atrium: central structural core, tiered circular mezzanine walkways, warm linear LED strips
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=rad * 0.14, depth=rad * 0.72, location=(dx, dy, rad * 0.36))
        bpy.context.active_object.data.materials.append(m_white_hab)
        for lvl, r_frac, z_frac in [(0, 0.72, 0.22), (1, 0.50, 0.44)]:
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.055, location=(dx, dy, rad * z_frac))
            bpy.context.active_object.data.materials.append(m_dark_steel)
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.022, location=(dx, dy, rad * z_frac - 0.04))
            bpy.context.active_object.data.materials.append(m_warm_led)

        # Warm interior lighting casting rich amber-green shadows through hex lattice!
        pl = bpy.data.lights.new(f"HabCoreLight_{idx_d}", type='POINT'); pl.energy = 240.0 * rad; pl.color = (1.0, 0.78, 0.46); pl.shadow_soft_size = 0.55
        plo = bpy.data.objects.new(f"HabCoreLight_{idx_d}", pl); scene.collection.objects.link(plo); plo.location = (dx, dy, rad * 0.38)

        # Detailed organic hydroponic tree canopies (multi-tuft displaced organic leaf clusters on dark trunks - ZERO low-poly balls!)
        for k in range(7):
            ang = k * (math.tau / 7.0) + idx_d * 0.7
            dist = rad * random.uniform(0.32, 0.58)
            tx, ty = dx + math.cos(ang) * dist, dy + math.sin(ang) * dist
            th = rad * random.uniform(0.24, 0.38)
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.032, depth=th, location=(tx, ty, 0.18 + th * 0.5))
            bpy.context.active_object.data.materials.append(m_bronze_hex)
            for j in range(5):
                ox = tx + random.uniform(-0.18, 0.18) * rad * 0.45
                oy = ty + random.uniform(-0.18, 0.18) * rad * 0.45
                oz = 0.22 + th + random.uniform(-0.08, 0.14) * rad * 0.4
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rad * random.uniform(0.065, 0.105), location=(ox, oy, oz))
                lf = bpy.context.active_object; bpy.ops.object.shade_smooth()
                lbm = bmesh.new(); lbm.from_mesh(lf.data)
                for lv in lbm.verts:
                    lv.co *= (0.78 + 0.42 * abs(mnoise.noise(lv.co * 5.2 + Vector((k, j, idx_d)))))
                bmesh.ops.recalc_face_normals(lbm, faces=lbm.faces); lbm.to_mesh(lf.data); lbm.free()
                lf.data.materials.append(m_foliage)

        # Smoky curved reflective geodesic glass dome
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rad * 0.988, location=(dx, dy, 0.02))
        glass_dome = bpy.context.active_object; glass_dome.scale = (1.0, 1.0, 0.66); bpy.ops.object.shade_smooth()
        glass_dome.data.materials.append(m_glass)

        # HIGH-DENSITY Dual-Mesh Hexagonal Honeycomb Dark Bronze-Titanium Exoskeleton (subdivisions=4 -> museum-grade fine hex cells!)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rad, location=(dx, dy, 0.02))
        hex_frame = bpy.context.active_object; hex_frame.name = f"HexFrame_{idx_d}"; hex_frame.scale = (1.0, 1.0, 0.66)
        add_dual_hex_modifier(hex_frame)
        wf = hex_frame.modifiers.new("HexRibs", 'WIREFRAME'); wf.thickness = 0.024; wf.use_even_offset = True
        hex_frame.data.materials.append(m_bronze_hex)

        # Apex mast + amber aviation beacon
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.022, depth=0.68, location=(dx, dy, rad * 0.66 + 0.34))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.042, location=(dx, dy, rad * 0.66 + 0.68))
        bpy.context.active_object.data.materials.append(m_amber_pad)

    # Ribbed pressurized airlock corridor + Gold Kapton docking collars connecting Hero Dome to Dome 2
    p1, p2 = Vector((2.6, 5.2, 0.55)), Vector((-2.8, 7.2, 0.55))
    mid = (p1 + p2) * 0.5; dvec = p2 - p1
    qrot = dvec.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.46, depth=dvec.length * 0.68, location=mid, rotation=qrot)
    bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_white_hab)
    for frac_t in [0.32, 0.50, 0.68]:
        rp = p1.lerp(p2, frac_t)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.52, depth=0.22, location=rp, rotation=qrot)
        bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_gold if frac_t == 0.50 else m_dark_steel)

    # REAL NASA-STYLE VERTICAL SOLAR WING TOWERS (Deep Navy Cell Grid + Dark Steel Perimeter Frame + Gold Junction Box!)
    for (sx, sy, yaw) in [(-6.0, 9.6, -24), (-4.2, 11.4, -24), (-7.6, 7.8, -24), (8.6, 11.2, -32)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.48, depth=0.36, location=(sx, sy, 0.04))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.065, depth=4.6, location=(sx, sy, 2.3))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_cube_add(size=0.38, location=(sx, sy, 1.45))
        bpy.context.active_object.data.materials.append(m_gold)
        # Twin framed deep-navy silicon wings
        for side in [-0.78, 0.78]:
            wx = sx + math.cos(math.radians(yaw)) * side
            wy = sy + math.sin(math.radians(yaw)) * side
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(wx, wy, 3.35))
            frm = bpy.context.active_object; frm.scale = (1.36, 0.055, 2.55); frm.rotation_euler = (0, 0, math.radians(yaw))
            frm.data.materials.append(m_dark_steel)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(wx, wy, 3.35))
            pan = bpy.context.active_object; pan.scale = (1.26, 0.070, 2.42); pan.rotation_euler = (0, 0, math.radians(yaw))
            pan.data.materials.append(m_solar)

    # Pressurized NASA Lunar Rover parked in left-foreground with glowing headlights & gold panoramic visor!
    rv = bpy.data.objects.new("LunarRover_Rig", None); scene.collection.objects.link(rv)
    rv.location = (-2.1, 2.35, 0.0); rv.rotation_euler = (0, 0, math.radians(-28))
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.56))
    cab = bpy.context.active_object; cab.scale = (1.42, 0.88, 0.62); cab.modifiers.new("Bev", 'BEVEL').width = 0.08
    bpy.ops.object.shade_smooth(); cab.data.materials.append(m_white_hab); cab.parent = rv
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.66, 0, 0.64))
    vis = bpy.context.active_object; vis.scale = (0.18, 0.72, 0.34); vis.rotation_euler = (0, math.radians(18), 0)
    vis.data.materials.append(m_visor); vis.parent = rv
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.48, 0, 0.56))
    radb = bpy.context.active_object; radb.scale = (0.48, 0.76, 0.44); radb.data.materials.append(m_gold); radb.parent = rv
    for wx in [-0.52, 0.0, 0.52]:
        for wy in [-0.52, 0.52]:
            bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.22, depth=0.16, location=(wx, wy, 0.22), rotation=(math.radians(90), 0, 0))
            wh = bpy.context.active_object; bpy.ops.object.shade_smooth(); wh.data.materials.append(m_tire); wh.parent = rv
    for ly in [-0.26, 0.26]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.045, location=(0.74, ly, 0.42))
        hl = bpy.context.active_object; hl.data.materials.append(m_cool_led); hl.parent = rv
    sp_l = bpy.data.lights.new("RoverHeadlight", type='SPOT'); sp_l.energy = 160.0; sp_l.spot_size = math.radians(48); sp_l.spot_blend = 0.5; sp_l.color = (0.90, 0.95, 1.0)
    sp_o = bpy.data.objects.new("RoverHeadlight", sp_l); scene.collection.objects.link(sp_o); sp_o.parent = rv
    sp_o.location = (0.78, 0.0, 0.44); sp_o.rotation_euler = (0, math.radians(82), math.radians(-90))

    # HIGH-SUBDIVISION NOISE-DISPLACED ANGULAR LUNAR BOULDERS (zero faceted icospheres!)
    for idx_r in range(28):
        rx = random.uniform(-6.8, 7.8); ry = random.uniform(-1.5, 4.5)
        if math.hypot(rx - 2.6, ry - 5.2) < 3.4 or math.hypot(rx + 2.1, ry - 2.35) < 1.6: continue
        rr = random.uniform(0.06, 0.26)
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

    # Crescent Earth with clouds & subtle sapphire Rayleigh atmosphere floating cleanly in starry upper sky!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=2.5, location=(2.2, 46.0, 10.2))
    earth = bpy.context.active_object; earth.rotation_euler = (math.radians(14), 0, math.radians(-70)); bpy.ops.object.shade_smooth()
    me = bpy.data.materials.new("M_EarthSky_V5"); me.use_nodes = True; et = me.node_tree; bse = et.nodes.get("Principled BSDF")
    bse.inputs["Roughness"].default_value = 0.62
    tie = et.nodes.new("ShaderNodeTexImage"); tie.image = bpy.data.images.load(f"{ASSETS}/earth_2k.jpg")
    et.links.new(tie.outputs["Color"], bse.inputs["Base Color"])
    elw = et.nodes.new("ShaderNodeLayerWeight"); elw.inputs["Blend"].default_value = 0.28
    ecr = et.nodes.new("ShaderNodeValToRGB")
    ecr.color_ramp.elements[0].position = 0.55; ecr.color_ramp.elements[0].color = (0,0,0,1)
    ecr.color_ramp.elements[1].position = 0.95; ecr.color_ramp.elements[1].color = (0.22, 0.58, 1.0, 1)
    et.links.new(elw.outputs["Facing"], ecr.inputs["Fac"]); et.links.new(ecr.outputs["Color"], bse.inputs["Emission Color"])
    bse.inputs["Emission Strength"].default_value = 1.6; earth.data.materials.append(me)

    # Dramatic low-angle lunar terminator sunlight + cool earthshine fill
    aim_sun(scene, "Sun_Base", from_pos=(-28.0, -7.5, 4.6), to_pos=(1.0, 5.5, 0.4), energy=7.8, angle_deg=0.53)
    target = bpy.data.objects.new("BaseTarget", None); target.location = (0.8, 5.6, 1.55); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Base", (-3.2, -5.2, 2.35), (0.8, 5.6, 1.55), lens=38.0, dof_dist=11.5, fstop=5.6); track_to(cam, target)
    cam.location = (-3.2, -5.2, 2.35); cam.keyframe_insert("location", frame=1)
    cam.location = ( 0.4, -6.4, 3.15); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "C2_cycles_lunar_base_surface", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V5 REBUILD 4 (D1): FULL EARTH GLOBE + NON-SHADOW GLOWING MAGNETOSPHERE + AURORA OVALS + REAL NASA LRO IN LEO!
# ==============================================================================
def build_D1_earth_dipole_orbits(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=440.0, strength=0.62)
    sun_vec = Vector((-16.0, -5.5, 3.2)).normalized()

    # Earth surface sphere rotated cleanly away from UV seam, softened ocean glint, warm night city lights!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=2.75, location=(0, 0, 0))
    earth = bpy.context.active_object; earth.name = "SM_Earth_Surface"; bpy.ops.object.shade_smooth()
    me = bpy.data.materials.new("M_Earth_V5"); me.use_nodes = True; nt = me.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Specular IOR Level"].default_value = 0.24
    ti_col = nt.nodes.new("ShaderNodeTexImage"); ti_col.image = bpy.data.images.load(f"{ASSETS}/earth_2k.jpg")
    ti_spc = nt.nodes.new("ShaderNodeTexImage"); ispc = bpy.data.images.load(f"{ASSETS}/earth_spec_2k.jpg"); ispc.colorspace_settings.name = 'Non-Color'; ti_spc.image = ispc
    ti_lit = nt.nodes.new("ShaderNodeTexImage"); ti_lit.image = bpy.data.images.load(f"{ASSETS}/earth_lights_2k.png")
    nt.links.new(ti_col.outputs["Color"], bs.inputs["Base Color"])
    # Natural satin ocean roughness (0.38) vs matte land (0.88) -> eliminates harsh white glare dot!
    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.inputs["From Min"].default_value = 0.0; rmap.inputs["From Max"].default_value = 1.0
    rmap.inputs["To Min"].default_value = 0.88; rmap.inputs["To Max"].default_value = 0.38
    nt.links.new(ti_spc.outputs["Color"], rmap.inputs["Value"]); nt.links.new(rmap.outputs["Result"], bs.inputs["Roughness"])
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = tuple(sun_vec)
    nt.links.new(gn.outputs["Normal"], dot.inputs[0])
    nmask = nt.nodes.new("ShaderNodeMapRange"); nmask.interpolation_type = 'SMOOTHSTEP'
    nmask.inputs["From Min"].default_value = -0.14; nmask.inputs["From Max"].default_value = 0.08
    nmask.inputs["To Min"].default_value = 3.2;    nmask.inputs["To Max"].default_value = 0.0
    nt.links.new(dot.outputs["Value"], nmask.inputs["Value"])
    nt.links.new(ti_lit.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(nmask.outputs["Result"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); earth.data.materials.append(me)

    # Raised Earth Cloud Shell
    bpy.ops.mesh.primitive_uv_sphere_add(segments=140, ring_count=96, radius=2.785, location=(0, 0, 0))
    clouds = bpy.context.active_object; clouds.name = "SM_Earth_Clouds"; bpy.ops.object.shade_smooth()
    mc = bpy.data.materials.new("M_Earth_Clouds_V5"); mc.use_nodes = True; cnt = mc.node_tree; cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial"); cbs = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cbs.inputs["Base Color"].default_value = (0.96, 0.98, 1.0, 1.0); cbs.inputs["Roughness"].default_value = 0.92
    tic = cnt.nodes.new("ShaderNodeTexImage"); tic.image = bpy.data.images.load(f"{ASSETS}/earth_clouds_1k.png")
    cnt.links.new(tic.outputs["Alpha"], cbs.inputs["Alpha"])
    cnt.links.new(cbs.outputs["BSDF"], cout.inputs["Surface"]); clouds.data.materials.append(mc)

    # Crisp Rayleigh Sapphire Atmosphere Rim Shell (ZERO shadow casting!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=120, ring_count=80, radius=2.88, location=(0, 0, 0))
    atmo = bpy.context.active_object; atmo.name = "SM_Earth_Atmo"; bpy.ops.object.shade_smooth()
    atmo.visible_shadow = False
    ma = bpy.data.materials.new("M_Rayleigh_Atmo_V5"); ma.use_nodes = True; ant = ma.node_tree; ant.nodes.clear()
    aout = ant.nodes.new("ShaderNodeOutputMaterial")
    atr = ant.nodes.new("ShaderNodeBsdfTransparent")
    aem = ant.nodes.new("ShaderNodeEmission"); aem.inputs["Color"].default_value = (0.18, 0.58, 1.0, 1.0); aem.inputs["Strength"].default_value = 3.0
    amix = ant.nodes.new("ShaderNodeMixShader")
    lw = ant.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.28
    acr = ant.nodes.new("ShaderNodeValToRGB")
    acr.color_ramp.elements[0].position = 0.48; acr.color_ramp.elements[0].color = (0,0,0,1)
    acr.color_ramp.elements[1].position = 0.98; acr.color_ramp.elements[1].color = (0.85,0.85,0.85,1)
    agn = ant.nodes.new("ShaderNodeNewGeometry")
    adot = ant.nodes.new("ShaderNodeVectorMath"); adot.operation = 'DOT_PRODUCT'; adot.inputs[1].default_value = tuple(sun_vec)
    ant.links.new(agn.outputs["Normal"], adot.inputs[0])
    aday = ant.nodes.new("ShaderNodeMapRange"); aday.inputs["From Min"].default_value = -0.30; aday.inputs["From Max"].default_value = 0.35; aday.inputs["To Min"].default_value = 0.14; aday.inputs["To Max"].default_value = 1.0
    ant.links.new(adot.outputs["Value"], aday.inputs["Value"])
    amul = ant.nodes.new("ShaderNodeMath"); amul.operation = 'MULTIPLY'
    ant.links.new(lw.outputs["Facing"], acr.inputs["Fac"])
    ant.links.new(acr.outputs["Color"], amul.inputs[0]); ant.links.new(aday.outputs["Result"], amul.inputs[1])
    ant.links.new(amul.outputs["Value"], amix.inputs["Fac"]); ant.links.new(atr.outputs["BSDF"], amix.inputs[1]); ant.links.new(aem.outputs["Emission"], amix.inputs[2])
    ant.links.new(amix.outputs["Shader"], aout.inputs["Surface"]); atmo.data.materials.append(ma)

    # Translucent Luminous Plasma Dipole Magnetosphere (ZERO SHADOW CASTING! Tilted 11.5 deg geomagnetic axis!)
    mag_rig = bpy.data.objects.new("Magnetosphere_Rig", None); scene.collection.objects.link(mag_rig)
    mag_rig.rotation_euler = (math.radians(8), math.radians(-11.5), math.radians(18))

    m_dip = bpy.data.materials.new("M_PlasmaDipole"); m_dip.use_nodes = True; dnt = m_dip.node_tree; dnt.nodes.clear()
    dout = dnt.nodes.new("ShaderNodeOutputMaterial")
    dtr = dnt.nodes.new("ShaderNodeBsdfTransparent")
    dem = dnt.nodes.new("ShaderNodeEmission"); dem.inputs["Color"].default_value = (0.16, 0.72, 1.0, 1.0); dem.inputs["Strength"].default_value = 2.6
    dmix = dnt.nodes.new("ShaderNodeMixShader"); dmix.inputs["Fac"].default_value = 0.58
    dnt.links.new(dtr.outputs["BSDF"], dmix.inputs[1]); dnt.links.new(dem.outputs["Emission"], dmix.inputs[2])
    dnt.links.new(dmix.outputs["Shader"], dout.inputs["Surface"])

    # 10 offset azimuths (NO line edge-on down dead center of Africa!) + inner & outer Van Allen shells
    for i in range(10):
        az = math.radians(i * 36.0 + 18.0)
        for shell_idx, R_eq in enumerate([4.85, 6.25]):
            if shell_idx == 1 and (i % 2 == 1):
                continue
            cd = bpy.data.curves.new(f"Dipole_{i}_{shell_idx}", type='CURVE'); cd.dimensions = '3D'
            cd.bevel_depth = 0.011 if shell_idx == 0 else 0.008
            sp = cd.splines.new('POLY'); pts = 64; sp.points.add(pts - 1)
            for j in range(pts):
                lat = -math.radians(74) + (math.radians(148) * j / (pts - 1))
                r = max(R_eq * (math.cos(lat) ** 2), 2.72)
                sp.points[j].co = (r * math.cos(lat) * math.cos(az), r * math.cos(lat) * math.sin(az), r * math.sin(lat), 1.0)
            co = bpy.data.objects.new(f"Dipole_{i}_{shell_idx}", cd); scene.collection.objects.link(co)
            co.data.materials.append(m_dip); co.parent = mag_rig
            co.visible_shadow = False; co.visible_diffuse = False

    # Glowing Emerald-Cyan Polar Aurora Ovals hovering at North & South Magnetic Poles (ZERO shadow!)
    m_aur = bpy.data.materials.new("M_AuroraOval"); m_aur.use_nodes = True; rnt = m_aur.node_tree; rnt.nodes.clear()
    rout = rnt.nodes.new("ShaderNodeOutputMaterial"); rtr = rnt.nodes.new("ShaderNodeBsdfTransparent")
    rem = rnt.nodes.new("ShaderNodeEmission"); rem.inputs["Color"].default_value = (0.12, 1.0, 0.62, 1.0); rem.inputs["Strength"].default_value = 3.8
    rgn = rnt.nodes.new("ShaderNodeNewGeometry"); rns = rnt.nodes.new("ShaderNodeTexNoise"); rns.inputs["Scale"].default_value = 4.5; rns.inputs["Detail"].default_value = 6.0
    rnt.links.new(rgn.outputs["Position"], rns.inputs["Vector"])
    rmix = rnt.nodes.new("ShaderNodeMixShader")
    rnt.links.new(rns.outputs["Fac"], rmix.inputs["Fac"]); rnt.links.new(rtr.outputs["BSDF"], rmix.inputs[1]); rnt.links.new(rem.outputs["Emission"], rmix.inputs[2])
    rnt.links.new(rmix.outputs["Shader"], rout.inputs["Surface"])
    for sign_z in [1.0, -1.0]:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.82, minor_radius=0.045, location=(0, 0, sign_z * 2.66))
        au = bpy.context.active_object; au.scale = (1.0, 1.0, 2.2); au.data.materials.append(m_aur); au.parent = mag_rig
        au.visible_shadow = False; au.visible_diffuse = False

    # Inclined Glowing LEO Orbital Track + REAL NASA LRO .glb Satellite cruising in foreground-right!
    cd_orb = bpy.data.curves.new("LEO_Track", type='CURVE'); cd_orb.dimensions = '3D'; cd_orb.bevel_depth = 0.010
    sp_o = cd_orb.splines.new('POLY'); sp_o.use_cyclic_u = True; sp_o.points.add(95)
    for j in range(96):
        th = j * math.tau / 96.0
        sp_o.points[j].co = (3.65 * math.cos(th), 3.65 * math.sin(th), 0.0, 1.0)
    orb_obj = bpy.data.objects.new("LEO_Track", cd_orb); scene.collection.objects.link(orb_obj)
    orb_obj.rotation_euler = (math.radians(32), math.radians(-18), 0)
    orb_obj.visible_shadow = False; orb_obj.visible_diffuse = False
    m_orb = bpy.data.materials.new("M_OrbitGold"); m_orb.use_nodes = True; ont = m_orb.node_tree; ont.nodes.clear()
    oout = ont.nodes.new("ShaderNodeOutputMaterial"); otr = ont.nodes.new("ShaderNodeBsdfTransparent")
    oem = ont.nodes.new("ShaderNodeEmission"); oem.inputs["Color"].default_value = (1.0, 0.76, 0.24, 1.0); oem.inputs["Strength"].default_value = 3.2
    omix = ont.nodes.new("ShaderNodeMixShader"); omix.inputs["Fac"].default_value = 0.62
    ont.links.new(otr.outputs["BSDF"], omix.inputs[1]); ont.links.new(oem.outputs["Emission"], omix.inputs[2]); ont.links.new(omix.outputs["Shader"], oout.inputs["Surface"])
    orb_obj.data.materials.append(m_orb)

    sat_rig = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 1.15, "LEO_Sat", upgrade_pbr=True)
    sat_rig.location = (2.75, -2.55, -0.85); sat_rig.rotation_euler = (math.radians(22), math.radians(-18), math.radians(48))

    aim_sun(scene, "Sun_Earth", from_pos=(-16.0, -5.5, 3.2), to_pos=(0, 0, 0), energy=6.4, angle_deg=0.53)
    # Full globe + sweeping dipole field lines framed cleanly with generous breathing room!
    cam = make_cam(scene, "Cam_Earth", (0.5, -16.8, 2.6), (0.0, 0.0, 0.0), lens=50.0)
    cam.location = (0.5, -16.8, 2.6); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.8, -14.8, 1.9); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    # Start Earth at -55 deg so UV seam stays cleanly on back face while Europe/Africa/Atlantic shine!
    earth.rotation_euler = (0, 0, math.radians(-55)); earth.keyframe_insert("rotation_euler", frame=1)
    earth.rotation_euler = (0, 0, math.radians(-25)); earth.keyframe_insert("rotation_euler", frame=168); set_bezier(earth)
    clouds.rotation_euler = (0, 0, math.radians(-50)); clouds.keyframe_insert("rotation_euler", frame=1)
    clouds.rotation_euler = (0, 0, math.radians(-16)); clouds.keyframe_insert("rotation_euler", frame=168); set_bezier(clouds)
    render_shot(scene, "D1_cycles_earth_dipole_orbits", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V5 REBUILD 5 (D2): JAGGED RIDGED-FRACTAL INTERSTELLAR MONOLITH + ZERO-EDGE FEATHERED VOLUMETRIC PLUME + EQUATORIAL EARTH!
# ==============================================================================
def build_D2_interstellar_anomaly(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=460.0, strength=0.72)

    # True 3D Multi-Octave Ridged-Multifractal + Voronoi-Faceted Interstellar Monolith (ZERO sine-wave caterpillar lumps!)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1.0, location=(-0.15, 0.0, 0.65))
    rock = bpy.context.active_object; rock.name = "SM_Interstellar_3I_Atlas"
    bm = bmesh.new(); bm.from_mesh(rock.data)
    for v in bm.verts:
        p = v.co.copy()
        # Asymmetric tapered knife-blade cigar silhouette (like NASA/ESO Oumuamua)
        taper = 1.0 - 0.36 * (abs(p.x) ** 1.6)
        bend_z = 0.22 * (p.x ** 2) - 0.08 * p.x
        base = Vector((p.x * 2.85, p.y * 0.68 * taper, p.z * 0.50 * taper + bend_z))
        # True 3D geological ridged fractures + macro angular planes + sharp impact crater hollow
        rmf = mnoise.ridged_multi_fractal(p * 2.2 + Vector((1.4, -0.7, 2.1)), 0.9, 2.15, 5, 1.0, 1.0)
        f2  = mnoise.fractal(p * 6.5 + Vector((-2.3, 1.1, 0.8)), 0.75, 2.0, 4)
        crater1 = -0.22 * math.exp(-((p.x - 0.35)**2 + (p.y + 0.45)**2 + (p.z - 0.15)**2) * 8.0)
        crater2 = -0.15 * math.exp(-((p.x + 0.55)**2 + (p.y + 0.35)**2 + (p.z + 0.20)**2) * 11.0)
        nrm = p.normalized()
        disp = (rmf - 0.72) * 0.38 + f2 * 0.09 + crater1 + crater2
        v.co = base + Vector((nrm.x * disp * 0.45, nrm.y * disp * 0.75, nrm.z * disp * 0.75))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(rock.data); bm.free()
    bpy.ops.object.shade_smooth()

    # Cosmic-weathered dark charcoal-rust silicate regolith with crisp mineral specular edge glint
    mr = bpy.data.materials.new("M_InterstellarRock_V5"); mr.use_nodes = True; nt = mr.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.84; bs.inputs["Specular IOR Level"].default_value = 0.22
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 3.2; n1.inputs["Detail"].default_value = 14.0; n1.inputs["Roughness"].default_value = 0.76
    v1 = nt.nodes.new("ShaderNodeTexVoronoi"); v1.feature = 'DISTANCE_TO_EDGE'; v1.inputs["Scale"].default_value = 5.5
    nt.links.new(gn.outputs["Position"], n1.inputs["Vector"]); nt.links.new(gn.outputs["Position"], v1.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.26; cr.color_ramp.elements[0].color = (0.025, 0.020, 0.020, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.165, 0.095, 0.072, 1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.28
    nt.links.new(v1.outputs["Distance"], mh.inputs[0]); nt.links.new(n1.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.90; bp.inputs["Distance"].default_value = 0.14
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    rock.data.materials.append(mr)

    # TRUE ZERO-HARD-EDGE FEATHERED VOLUMETRIC SUBLIMATION ION TAIL (Gaussian radial + axial falloff strictly to 0.0 inside bounds!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(2.6, 0.45, 1.35), rotation=(math.radians(-12), math.radians(-22), math.radians(14)))
    plume = bpy.context.active_object; plume.name = "FX_SoftIonTail"; plume.scale = (5.2, 2.2, 2.2)
    plume.visible_shadow = False
    mp = bpy.data.materials.new("M_FeatheredIonTail"); mp.use_nodes = True; pnt = mp.node_tree; pnt.nodes.clear()
    pout = pnt.nodes.new("ShaderNodeOutputMaterial")
    pvol = pnt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.34, 0.86, 1.0, 1.0)
    pvol.inputs["Emission Color"].default_value = (0.20, 0.82, 1.0, 1.0)
    tc = pnt.nodes.new("ShaderNodeTexCoord")
    sep = pnt.nodes.new("ShaderNodeSeparateXYZ"); pnt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    # Axial profile along X (0 = rock vent -> 1 = dissipated into deep space): fades smoothly to 0 at BOTH ends!
    ax_in = pnt.nodes.new("ShaderNodeMapRange"); ax_in.interpolation_type = 'SMOOTHSTEP'
    ax_in.inputs["From Min"].default_value = 0.04; ax_in.inputs["From Max"].default_value = 0.22
    pnt.links.new(sep.outputs["X"], ax_in.inputs["Value"])
    ax_out = pnt.nodes.new("ShaderNodeMapRange"); ax_out.interpolation_type = 'SMOOTHSTEP'
    ax_out.inputs["From Min"].default_value = 0.92; ax_out.inputs["From Max"].default_value = 0.18
    pnt.links.new(sep.outputs["X"], ax_out.inputs["Value"])
    ax_env = pnt.nodes.new("ShaderNodeMath"); ax_env.operation = 'MULTIPLY'
    pnt.links.new(ax_in.outputs["Result"], ax_env.inputs[0]); pnt.links.new(ax_out.outputs["Result"], ax_env.inputs[1])
    # Radial distance from centerline (y=0.5, z=0.5), widening organically with X
    dy_n = pnt.nodes.new("ShaderNodeMath"); dy_n.operation = 'SUBTRACT'; dy_n.inputs[1].default_value = 0.5; pnt.links.new(sep.outputs["Y"], dy_n.inputs[0])
    dz_n = pnt.nodes.new("ShaderNodeMath"); dz_n.operation = 'SUBTRACT'; dz_n.inputs[1].default_value = 0.5; pnt.links.new(sep.outputs["Z"], dz_n.inputs[0])
    dy2 = pnt.nodes.new("ShaderNodeMath"); dy2.operation = 'MULTIPLY'; pnt.links.new(dy_n.outputs["Value"], dy2.inputs[0]); pnt.links.new(dy_n.outputs["Value"], dy2.inputs[1])
    dz2 = pnt.nodes.new("ShaderNodeMath"); dz2.operation = 'MULTIPLY'; pnt.links.new(dz_n.outputs["Value"], dz2.inputs[0]); pnt.links.new(dz_n.outputs["Value"], dz2.inputs[1])
    r2 = pnt.nodes.new("ShaderNodeMath"); r2.operation = 'ADD'; pnt.links.new(dy2.outputs["Value"], r2.inputs[0]); pnt.links.new(dz2.outputs["Value"], r2.inputs[1])
    r_dist = pnt.nodes.new("ShaderNodeMath"); r_dist.operation = 'SQRT'; pnt.links.new(r2.outputs["Value"], r_dist.inputs[0])
    # Expanding plume radius: 0.08 near vent -> 0.42 at far end (strictly < 0.50 box boundary so ZERO hard edge!)
    cone_r = pnt.nodes.new("ShaderNodeMapRange"); cone_r.inputs["From Min"].default_value = 0.0; cone_r.inputs["From Max"].default_value = 1.0
    cone_r.inputs["To Min"].default_value = 0.10; cone_r.inputs["To Max"].default_value = 0.42
    pnt.links.new(sep.outputs["X"], cone_r.inputs["Value"])
    r_norm = pnt.nodes.new("ShaderNodeMath"); r_norm.operation = 'DIVIDE'; pnt.links.new(r_dist.outputs["Value"], r_norm.inputs[0]); pnt.links.new(cone_r.outputs["Result"], r_norm.inputs[1])
    rad_env = pnt.nodes.new("ShaderNodeMapRange"); rad_env.interpolation_type = 'SMOOTHSTEP'
    rad_env.inputs["From Min"].default_value = 1.0; rad_env.inputs["From Max"].default_value = 0.0
    pnt.links.new(r_norm.outputs["Value"], rad_env.inputs["Value"])
    # Stretched wispy solar-wind turbulence
    map_n = pnt.nodes.new("ShaderNodeMapping"); map_n.inputs["Scale"].default_value = (1.6, 5.5, 5.5)
    pnt.links.new(tc.outputs["Generated"], map_n.inputs["Vector"])
    wisp = pnt.nodes.new("ShaderNodeTexNoise"); wisp.inputs["Scale"].default_value = 2.4; wisp.inputs["Detail"].default_value = 8.0
    pnt.links.new(map_n.outputs["Vector"], wisp.inputs["Vector"])
    wcr = pnt.nodes.new("ShaderNodeValToRGB")
    wcr.color_ramp.elements[0].position = 0.30; wcr.color_ramp.elements[0].color = (0.12,0.12,0.12,1)
    wcr.color_ramp.elements[1].position = 0.78; wcr.color_ramp.elements[1].color = (1.0,1.0,1.0,1)
    pnt.links.new(wisp.outputs["Fac"], wcr.inputs["Fac"])
    env1 = pnt.nodes.new("ShaderNodeMath"); env1.operation = 'MULTIPLY'; pnt.links.new(ax_env.outputs["Value"], env1.inputs[0]); pnt.links.new(rad_env.outputs["Result"], env1.inputs[1])
    env2 = pnt.nodes.new("ShaderNodeMath"); env2.operation = 'MULTIPLY'; pnt.links.new(env1.outputs["Value"], env2.inputs[0]); pnt.links.new(wcr.outputs["Color"], env2.inputs[1])
    dens = pnt.nodes.new("ShaderNodeMath"); dens.operation = 'MULTIPLY'; dens.inputs[1].default_value = 0.16; pnt.links.new(env2.outputs["Value"], dens.inputs[0])
    ems  = pnt.nodes.new("ShaderNodeMath"); ems.operation  = 'MULTIPLY'; ems.inputs[1].default_value = 0.72; pnt.links.new(env2.outputs["Value"], ems.inputs[0])
    pnt.links.new(dens.outputs["Value"], pvol.inputs["Density"])
    pnt.links.new(ems.outputs["Value"], pvol.inputs["Emission Strength"])
    pnt.links.new(pvol.outputs["Volume"], pout.inputs["Volume"]); plume.data.materials.append(mp)

    # EQUATORIAL Curved Deep-Blue Earth Horizon (rotated 82 deg X so ZERO polar UV pinch, balanced exposure + Rayleigh arc!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=110, radius=16.5, location=(0.0, 12.5, -18.2))
    eh = bpy.context.active_object; eh.rotation_euler = (math.radians(82), math.radians(-18), math.radians(34)); bpy.ops.object.shade_smooth()
    meh = bpy.data.materials.new("M_EarthHorizon_V5"); meh.use_nodes = True; ent = meh.node_tree; ebs = ent.nodes.get("Principled BSDF")
    ebs.inputs["Roughness"].default_value = 0.72; ebs.inputs["Specular IOR Level"].default_value = 0.12
    eti = ent.nodes.new("ShaderNodeTexImage"); eti.image = bpy.data.images.load(f"{ASSETS}/earth_2k.jpg")
    ebc = ent.nodes.new("ShaderNodeBrightContrast"); ebc.inputs["Bright"].default_value = -0.18; ebc.inputs["Contrast"].default_value = 0.10
    ent.links.new(eti.outputs["Color"], ebc.inputs["Color"]); ent.links.new(ebc.outputs["Color"], ebs.inputs["Base Color"])
    lw = ent.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.24
    ecr = ent.nodes.new("ShaderNodeValToRGB")
    ecr.color_ramp.elements[0].position = 0.62; ecr.color_ramp.elements[0].color = (0,0,0,1)
    ecr.color_ramp.elements[1].position = 0.97; ecr.color_ramp.elements[1].color = (0.16, 0.56, 1.0, 1)
    ent.links.new(lw.outputs["Facing"], ecr.inputs["Fac"]); ent.links.new(ecr.outputs["Color"], ebs.inputs["Emission Color"])
    ebs.inputs["Emission Strength"].default_value = 1.85; eh.data.materials.append(meh)

    # Harsh dramatic solar rim + oblique key carving knife-edge rock silhouette + gentle cool Earthshine under-bounce
    aim_sun(scene, "Sun_Rim", from_pos=(-12.0, 3.5, 8.5), to_pos=(0, 0, 0.6), energy=7.2, angle_deg=0.53)
    eb = bpy.data.lights.new("Earth_Bounce", type='AREA'); eb.energy = 85.0; eb.size = 10.0; eb.color = (0.28, 0.62, 1.0)
    ebo = bpy.data.objects.new("Earth_Bounce", eb); scene.collection.objects.link(ebo); ebo.location = (0, -1.5, -2.8)
    ebo.rotation_euler = (Vector((0, 0, 0.65)) - ebo.location).to_track_quat('-Z', 'Y').to_euler()

    cam = make_cam(scene, "Cam_Anomaly", (0.15, -8.4, 0.95), (0.35, 0.0, 0.45), lens=50.0)
    rock.rotation_euler = (math.radians(6), math.radians(-12), math.radians(-10)); rock.keyframe_insert("rotation_euler", frame=1)
    rock.rotation_euler = (math.radians(14), math.radians(4),  math.radians(14));  rock.keyframe_insert("rotation_euler", frame=168); set_bezier(rock)
    cam.location = (0.15, -8.4, 0.95); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.35, -7.2, 0.72); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D2_cycles_interstellar_anomaly", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V5 REBUILD 6 (D3): AEROSPACE SCALE SHOWCASE - JWST 18 GOLD HEX MIRRORS FACING CAMERA + TECHNICAL STUDIO STAGE!
# ==============================================================================
def build_D3_spacecraft_scale_lineup(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    scene.view_settings.exposure = 0.22

    voy  = import_normalized_glb(scene, f"{ASSETS}/voyager.glb",  2.3, "Voyager", upgrade_pbr=True, prune_stray=True)
    lro  = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 2.9, "LRO",     upgrade_pbr=True, prune_stray=True)
    jwst = import_normalized_glb(scene, f"{ASSETS}/jwst.glb",     5.4, "JWST",    upgrade_pbr=True, prune_stray=True)

    # Diagonal hero showcase formation; JWST rotated +208 deg Z so its 18 iconic golden hexagonal primary mirrors shine toward camera!
    voy.location  = (-3.3,  2.3, 0.35); voy.rotation_euler  = (math.radians(14), math.radians(-12), math.radians(38))
    lro.location  = (-0.4,  0.1, 0.25); lro.rotation_euler  = (math.radians(20), math.radians(-12), math.radians(34))
    jwst.location = ( 2.2, -2.0, 0.20); jwst.rotation_euler = (math.radians(-18), math.radians(12), math.radians(212))

    # Sleek obsidian aerospace showcase floor with delicate radial 1m slate-blue technical scale grid (fading to pure black!)
    bpy.ops.mesh.primitive_plane_add(size=42.0, location=(0.0, 0.0, -2.35))
    stage = bpy.context.active_object; stage.name = "SM_AerospaceScaleStage"
    ms = bpy.data.materials.new("M_ObsidianGridStage"); ms.use_nodes = True; nt = ms.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.008, 0.012, 0.020, 1.0)
    bs.inputs["Metallic"].default_value = 0.25; bs.inputs["Roughness"].default_value = 0.24
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gn.outputs["Position"], sep.inputs["Vector"])
    # Crisp thin technical gridlines along X and Y
    def axis_line(val_out):
        sc = nt.nodes.new("ShaderNodeMath"); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = 1.0; nt.links.new(val_out, sc.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = 'FRACT'; nt.links.new(sc.outputs["Value"], fr.inputs[0])
        sb = nt.nodes.new("ShaderNodeMath"); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = 0.5; nt.links.new(fr.outputs["Value"], sb.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = 'ABSOLUTE'; nt.links.new(sb.outputs["Value"], ab.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs["From Min"].default_value = 0.482; mr.inputs["From Max"].default_value = 0.496
        nt.links.new(ab.outputs["Value"], mr.inputs["Value"])
        return mr.outputs["Result"]
    gx = axis_line(sep.outputs["X"]); gy = axis_line(sep.outputs["Y"])
    gmax = nt.nodes.new("ShaderNodeMath"); gmax.operation = 'MAXIMUM'; nt.links.new(gx, gmax.inputs[0]); nt.links.new(gy, gmax.inputs[1])
    # Smooth radial vignette falloff so grid melts invisibly into obsidian void
    rdist = nt.nodes.new("ShaderNodeVectorMath"); rdist.operation = 'LENGTH'; nt.links.new(gn.outputs["Position"], rdist.inputs[0])
    rfade = nt.nodes.new("ShaderNodeMapRange"); rfade.interpolation_type = 'SMOOTHSTEP'
    rfade.inputs["From Min"].default_value = 9.5; rfade.inputs["From Max"].default_value = 2.0
    rfade.inputs["To Min"].default_value = 0.0; rfade.inputs["To Max"].default_value = 0.28
    nt.links.new(rdist.outputs["Value"], rfade.inputs["Value"])
    gmul = nt.nodes.new("ShaderNodeMath"); gmul.operation = 'MULTIPLY'
    nt.links.new(gmax.outputs["Value"], gmul.inputs[0]); nt.links.new(rfade.outputs["Result"], gmul.inputs[1])
    bs.inputs["Emission Color"].default_value = (0.18, 0.42, 0.72, 1.0)
    nt.links.new(gmul.outputs["Value"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); stage.data.materials.append(ms)

    # Museum-grade 3-point aerospace studio rig making gold MLI, JWST mirrors, and blue solar cells gleam!
    aim_sun(scene, "Key_Studio", from_pos=(-9.0, -11.0, 11.5), to_pos=(0, 0, 0), energy=5.4, angle_deg=3.0)
    rm = bpy.data.lights.new("Rim_Back", type='AREA'); rm.energy = 380.0; rm.size = 10.0; rm.color = (0.68, 0.84, 1.0)
    rmo = bpy.data.objects.new("Rim_Back", rm); scene.collection.objects.link(rmo); rmo.location = (6.5, 9.5, 7.0)
    rmo.rotation_euler = (Vector((0,0,0)) - rmo.location).to_track_quat('-Z', 'Y').to_euler()
    fl = bpy.data.lights.new("Fill_Warm", type='AREA'); fl.energy = 150.0; fl.size = 10.0; fl.color = (1.0, 0.94, 0.86)
    flo = bpy.data.objects.new("Fill_Warm", fl); scene.collection.objects.link(flo); flo.location = (-7.5, -8.0, 3.2)
    flo.rotation_euler = (Vector((0,0,0)) - flo.location).to_track_quat('-Z', 'Y').to_euler()

    # Tighter Orthographic Technical Showcase Camera (fills frame cleanly!)
    cam = make_cam(scene, "Cam_Scale", (-0.1, -12.0, 9.6), (0.0, -0.1, 0.1), ortho_scale=9.8)
    cam.location = (-0.6, -12.0, 9.6); cam.keyframe_insert("location", frame=1)
    cam.location = ( 0.5, -12.0, 9.6); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D3_cycles_spacecraft_scale_lineup", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V5 REBUILD 7 (D4): JAGGED RIDGED-FRACTAL BASALT CALDERA + DOMAIN-WARPED ORGANIC LAVA CRUST + HALF-LIT JUPITER!
# ==============================================================================
def build_D4_io_volcanic_caldera(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=440.0, strength=0.62)

    # High-res 280x280 Ridged-Multifractal Volcanic Basalt Caldera Cliffs (ZERO smooth Play-Doh sine hills!)
    mesh = bpy.data.meshes.new("SM_IoCaldera"); terr = bpy.data.objects.new("SM_IoCaldera", mesh); scene.collection.objects.link(terr)
    bm = bmesh.new(); size = 76.0; bmesh.ops.create_grid(bm, x_segments=280, y_segments=280, size=size * 0.5)
    for v in bm.verts:
        p = Vector((v.co.x, v.co.y, 0.0))
        # Asymmetric irregular caldera rim
        warp_r = 2.6 * mnoise.noise(Vector((v.co.x * 0.08, v.co.y * 0.08, 1.3)))
        r = math.hypot(v.co.x * 0.85, (v.co.y - 7.5)) + warp_r
        rim = max(0.0, (r - 9.2) / 10.5)
        if rim > 0.0:
            rmf1 = mnoise.ridged_multi_fractal(Vector((v.co.x * 0.085, v.co.y * 0.085, 0.4)), 0.92, 2.1, 6, 1.0, 1.0)
            rmf2 = mnoise.ridged_multi_fractal(Vector((v.co.x * 0.24,  v.co.y * 0.24,  2.7)), 0.85, 2.0, 4, 1.0, 1.0)
            raw_h = (rim ** 1.18) * (1.8 + 4.4 * rmf1 + 1.1 * rmf2)
            # Subtle basalt strata terracing for authentic planetary cliff realism
            terraced = raw_h - 0.18 * math.sin(raw_h * 2.2)
            v.co.z = max(0.05, terraced)
        else:
            # Dark wrinkled cooling lava lake crust with minor buckled basalt slabs
            v.co.z = 0.08 * mnoise.fractal(Vector((v.co.x * 0.45, v.co.y * 0.45, 0.2)), 0.8, 2.0, 4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()

    # Dark Volcanic Basalt Cliffs + Sulfur Streaks + DOMAIN-WARPED ORGANIC FRACTURED LAVA LAKE (85% dark crust, ZERO chicken-wire!)
    mi = bpy.data.materials.new("M_IoCalderaLava_V5"); mi.use_nodes = True; nt = mi.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gn.outputs["Position"], sep.inputs["Vector"])

    # Multi-scale basalt rock + sulfuric yellow mineral deposit mask
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.55; ns.inputs["Detail"].default_value = 14.0; ns.inputs["Roughness"].default_value = 0.78
    nt.links.new(gn.outputs["Position"], ns.inputs["Vector"])
    ns_fine = nt.nodes.new("ShaderNodeTexNoise"); ns_fine.inputs["Scale"].default_value = 3.8; ns_fine.inputs["Detail"].default_value = 10.0; ns_fine.inputs["Roughness"].default_value = 0.74
    nt.links.new(gn.outputs["Position"], ns_fine.inputs["Vector"])
    # Dark obsidian basalt crust on lake floor transitioning to charcoal-ochre volcanic cliff walls
    alb_cliff = nt.nodes.new("ShaderNodeValToRGB")
    alb_cliff.color_ramp.elements[0].position = 0.30; alb_cliff.color_ramp.elements[0].color = (0.022, 0.020, 0.019, 1.0)
    alb_cliff.color_ramp.elements[1].position = 0.78; alb_cliff.color_ramp.elements[1].color = (0.22,  0.17,  0.055, 1.0)
    e_mid_c = alb_cliff.color_ramp.elements.new(0.56); e_mid_c.color = (0.065, 0.052, 0.036, 1.0)
    nt.links.new(ns.outputs["Fac"], alb_cliff.inputs["Fac"])
    cliff_z = nt.nodes.new("ShaderNodeMapRange"); cliff_z.interpolation_type = 'SMOOTHSTEP'
    cliff_z.inputs["From Min"].default_value = 0.16; cliff_z.inputs["From Max"].default_value = 0.95
    nt.links.new(sep.outputs["Z"], cliff_z.inputs["Value"])
    alb_mix = nt.nodes.new("ShaderNodeMix"); alb_mix.data_type = 'RGBA'
    alb_mix.inputs[6].default_value = (0.014, 0.014, 0.015, 1.0)  # dark cooled basalt crust
    nt.links.new(cliff_z.outputs["Result"], alb_mix.inputs["Factor"])
    nt.links.new(alb_cliff.outputs["Color"], alb_mix.inputs[7])
    nt.links.new(alb_mix.outputs[2], bs.inputs["Base Color"])
    # Glossy cooled obsidian lava crust (roughness 0.42) vs matte rough cliffs (0.90)
    rmp = nt.nodes.new("ShaderNodeMapRange"); rmp.inputs["From Min"].default_value = 0.0; rmp.inputs["From Max"].default_value = 1.0
    rmp.inputs["To Min"].default_value = 0.42; rmp.inputs["To Max"].default_value = 0.90
    nt.links.new(cliff_z.outputs["Result"], rmp.inputs["Value"]); nt.links.new(rmp.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.28
    # Sharp craggy multi-scale bump
    bmix = nt.nodes.new("ShaderNodeMath"); bmix.operation = 'MULTIPLY_ADD'; bmix.inputs[1].default_value = 0.45
    nt.links.new(ns_fine.outputs["Fac"], bmix.inputs[0]); nt.links.new(ns.outputs["Fac"], bmix.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.92; bp.inputs["Distance"].default_value = 0.24
    nt.links.new(bmix.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # DOMAIN-WARPED ORGANIC LAVA CRUST FRACTURES (true VectorMath ADD distortion BEFORE Voronoi + macro activity mask -> ZERO uniform grid!)
    n_warp = nt.nodes.new("ShaderNodeTexNoise"); n_warp.inputs["Scale"].default_value = 0.28; n_warp.inputs["Detail"].default_value = 9.0; n_warp.inputs["Roughness"].default_value = 0.68
    nt.links.new(gn.outputs["Position"], n_warp.inputs["Vector"])
    w_sub = nt.nodes.new("ShaderNodeVectorMath"); w_sub.operation = 'SUBTRACT'; w_sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    nt.links.new(n_warp.outputs["Color"], w_sub.inputs[0])
    w_amp = nt.nodes.new("ShaderNodeVectorMath"); w_amp.operation = 'SCALE'; w_amp.inputs["Scale"].default_value = 4.6
    nt.links.new(w_sub.outputs["Vector"], w_amp.inputs[0])
    w_add = nt.nodes.new("ShaderNodeVectorMath"); w_add.operation = 'ADD'
    nt.links.new(gn.outputs["Position"], w_add.inputs[0]); nt.links.new(w_amp.outputs["Vector"], w_add.inputs[1])
    w_sc = nt.nodes.new("ShaderNodeVectorMath"); w_sc.operation = 'SCALE'; w_sc.inputs["Scale"].default_value = 0.34
    nt.links.new(w_add.outputs["Vector"], w_sc.inputs[0])
    ve = nt.nodes.new("ShaderNodeTexVoronoi"); ve.feature = 'DISTANCE_TO_EDGE'; ve.inputs["Scale"].default_value = 1.0
    nt.links.new(w_sc.outputs["Vector"], ve.inputs["Vector"])
    # Razor-narrow organic cracks (0.0 = white-hot center -> 0.014 = deep lava orange -> 0.036 = dark red -> 0.05 = cooled black crust!)
    crack = nt.nodes.new("ShaderNodeValToRGB")
    crack.color_ramp.elements[0].position = 0.0;    crack.color_ramp.elements[0].color = (1.0, 0.92, 0.42, 1.0)
    crack.color_ramp.elements[1].position = 0.048;  crack.color_ramp.elements[1].color = (0.0, 0.0,  0.0,  1.0)
    e1 = crack.color_ramp.elements.new(0.012); e1.color = (1.0, 0.30, 0.015, 1.0)
    e2 = crack.color_ramp.elements.new(0.028); e2.color = (0.48, 0.03, 0.002, 1.0)
    nt.links.new(ve.outputs["Distance"], crack.inputs["Fac"])
    # Macro breakup mask so SOME regions are dark cooled basalt slabs while active rifts blaze bright!
    n_act = nt.nodes.new("ShaderNodeTexNoise"); n_act.inputs["Scale"].default_value = 0.16; n_act.inputs["Detail"].default_value = 5.0
    nt.links.new(gn.outputs["Position"], n_act.inputs["Vector"])
    act_rng = nt.nodes.new("ShaderNodeMapRange"); act_rng.interpolation_type = 'SMOOTHSTEP'
    act_rng.inputs["From Min"].default_value = 0.36; act_rng.inputs["From Max"].default_value = 0.68
    act_rng.inputs["To Min"].default_value = 0.04; act_rng.inputs["To Max"].default_value = 1.0
    nt.links.new(n_act.outputs["Fac"], act_rng.inputs["Value"])

    floor_mask = nt.nodes.new("ShaderNodeMapRange"); floor_mask.interpolation_type = 'SMOOTHSTEP'
    floor_mask.inputs["From Min"].default_value = 0.32; floor_mask.inputs["From Max"].default_value = 0.10
    floor_mask.inputs["To Min"].default_value = 0.0;    floor_mask.inputs["To Max"].default_value = 26.0
    nt.links.new(sep.outputs["Z"], floor_mask.inputs["Value"])
    em_str = nt.nodes.new("ShaderNodeMath"); em_str.operation = 'MULTIPLY'
    nt.links.new(floor_mask.outputs["Result"], em_str.inputs[0]); nt.links.new(act_rng.outputs["Result"], em_str.inputs[1])
    nt.links.new(crack.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(em_str.outputs["Value"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); terr.data.materials.append(mi)

    # Warm fiery magma uplights illuminating the dark jagged basalt cliffs from below!
    for lx, ly, eng in [(-2.5, 4.5, 420.0), (3.5, 8.0, 520.0), (-5.5, 10.5, 340.0)]:
        ll = bpy.data.lights.new(f"LavaGlow_{lx}", type='POINT'); ll.energy = eng; ll.color = (1.0, 0.28, 0.04); ll.shadow_soft_size = 2.8
        lo = bpy.data.objects.new(f"LavaGlow_{lx}", ll); scene.collection.objects.link(lo); lo.location = (lx, ly, 1.2)

    # Massive Dramatic Half-Lit Jupiter Looming Over Caldera Ridge (Great Red Spot bands + crisp left terminator!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=110, radius=24.0, location=(7.5, 68.0, 14.5))
    jup = bpy.context.active_object; jup.rotation_euler = (math.radians(-8), 0, math.radians(32)); bpy.ops.object.shade_smooth()
    mj = bpy.data.materials.new("M_JupiterSky_V5"); mj.use_nodes = True; jnt = mj.node_tree; jbs = jnt.nodes.get("Principled BSDF")
    jbs.inputs["Roughness"].default_value = 0.85
    jti = jnt.nodes.new("ShaderNodeTexImage"); jti.image = bpy.data.images.load(f"{ASSETS}/jupiter_2k.jpg")
    jbc = jnt.nodes.new("ShaderNodeBrightContrast"); jbc.inputs["Bright"].default_value = -0.04; jbc.inputs["Contrast"].default_value = 0.14
    jnt.links.new(jti.outputs["Color"], jbc.inputs["Color"]); jnt.links.new(jbc.outputs["Color"], jbs.inputs["Base Color"]); jup.data.materials.append(mj)

    # Raking side sunlight carving Jupiter's terminator + dramatic rim highlights on jagged basalt caldera cliffs!
    aim_sun(scene, "Sun_Io", from_pos=(42.0, -14.0, 9.5), to_pos=(0.0, 14.0, 0.0), energy=6.4, angle_deg=0.53)
    target = bpy.data.objects.new("IoTarget", None); target.location = (1.2, 16.0, 4.4); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Io", (-4.8, -12.5, 3.8), (1.2, 16.0, 4.4), lens=38.0, dof_dist=18.0, fstop=5.6); track_to(cam, target)
    cam.location = (-4.8, -12.5, 3.8); cam.keyframe_insert("location", frame=1)
    cam.location = ( 1.4, -10.5, 3.2); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D4_cycles_io_volcanic_caldera", hero_frame=84, f_start=1, f_end=168, mode=mode)

print(f"=== RUNNING 10-FAMILY BLENDER CYCLES V4 GPU PIPELINE ({MODE}) ===")
if MODE != "stills_v4_only":
    build_A1_moon_terminator(MODE)
    build_B1_nasa_lro_flyby(MODE)
    build_C1_europa_cutaway(MODE)
build_A2_shackleton_real_dem(MODE)
build_B2_jupiter_system(MODE)
build_C2_lunar_base_surface(MODE)
build_D1_earth_dipole_orbits(MODE)
build_D2_interstellar_anomaly(MODE)
build_D3_spacecraft_scale_lineup(MODE)
build_D4_io_volcanic_caldera(MODE)
print(f"=== 10-FAMILY BLENDER CYCLES V4 ({MODE}) COMPLETE! ===")
'''

with open(bpy_path, "w") as f:
    f.write(bpy_src)

subprocess.run([BLENDER_BIN, "-b", "-P", bpy_path, "--", MODE], check=True)

# 3. Built-in Automated blender-asset-qa Pixel Telemetry Gate (checks zero magenta, zero black frames, luma, size!)
if MODE != "videos":
    print("\n=== AUTOMATED BLENDER-ASSET-QA PIXEL TELEMETRY ===")
    qa = {}
    for fn in sorted(os.listdir(OUT_STILLS)):
        if not fn.endswith(".png"):
            continue
        p = os.path.join(OUT_STILLS, fn)
        im = np.array(Image.open(p).convert("RGB"), dtype=np.float32)
        h, w, _ = im.shape
        luma = 0.2126 * im[:, :, 0] + 0.7152 * im[:, :, 1] + 0.0722 * im[:, :, 2]
        # Detect Blender missing-texture magenta (R>180, G<40, B>180)
        mag = np.mean((im[:, :, 0] > 180) & (im[:, :, 1] < 45) & (im[:, :, 2] > 180)) * 100.0
        mean_l = float(np.mean(luma))
        p95_l = float(np.percentile(luma, 95))
        status = "PASS" if (w == 1920 and h == 1080 and mag < 0.05 and p95_l > 28.0) else "FAIL"
        qa[fn] = {"dims": f"{w}x{h}", "mean_luma": round(mean_l, 1), "p95_luma": round(p95_l, 1), "magenta_pct": round(mag, 3), "status": status}
        print(f"  [{status}] {fn}: {w}x{h} | mean={mean_l:.1f} p95={p95_l:.1f} | magenta={mag:.3f}%")
    with open(f"{OUT_STILLS}/qa_telemetry_v4.json", "w") as qf:
        json.dump(qa, qf, indent=2)
print("=== V4 RUN COMPLETE ===")
