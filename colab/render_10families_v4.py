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
    ("perseverance.glb",     "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Mars%202020%20Perseverance%20Rover/Mars%202020%20Perseverance%20Rover.glb"),
    ("apollo_lm.glb",        "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Apollo%20Lunar%20Module/Apollo%20Lunar%20Module.glb"),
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

def import_normalized_glb(scene, filepath, target_extent, name_prefix, upgrade_pbr=True, prune_stray=False, ground_z=False):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=filepath)
    new_objs = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new_objs if o.type == 'MESH']
    bpy.context.view_layer.update()

    # Optional: hide detached stray calibration/flap meshes far from main spacecraft cluster (e.g. JWST detached rear wing)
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
            if sz < max_sz * 0.30 and (c - med_c).length > max_sz * 0.40:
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
# V6 CINEMA POLISH 2 (B2): 85MM JUPITER GREAT RED SPOT + DRAMATIC TERMINATOR + RAZOR-ROUND EUROPA!
# Pixel-calibrated GRS longitude (u=0.374 -> rot_z=-27 deg) + side sun (zero double-outline shell!)
# ==============================================================================
def build_B2_jupiter_system(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=440.0, strength=0.72)
    sun_dir = Vector((26.0, 9.5, 4.2)).normalized()

    def planet(name, rad, loc, tex_path, rough=0.86, bump_path=None, bump_str=0.2, contrast=0.0, limb_glow=False):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=rad, location=loc)
        ob = bpy.context.active_object; ob.name = name; bpy.ops.object.shade_smooth()
        m = bpy.data.materials.new("M_" + name); m.use_nodes = True
        nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Specular IOR Level"].default_value = 0.16 if name == "Europa" else 0.05
        ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(tex_path)
        prev = ti.outputs["Color"]
        if contrast != 0.0:
            bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Bright"].default_value = -0.05; bc.inputs["Contrast"].default_value = contrast
            nt.links.new(prev, bc.inputs["Color"]); prev = bc.outputs["Color"]
        nt.links.new(prev, bs.inputs["Base Color"])
        if limb_glow:
            # Integrated sunlit Fresnel atmospheric glow directly on Jupiter (ZERO double-shell seam!)
            lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.18
            lcr = nt.nodes.new("ShaderNodeValToRGB")
            lcr.color_ramp.elements[0].position = 0.62; lcr.color_ramp.elements[0].color = (0,0,0,1)
            lcr.color_ramp.elements[1].position = 0.98; lcr.color_ramp.elements[1].color = (0.78, 0.86, 1.0, 1)
            gn = nt.nodes.new("ShaderNodeNewGeometry")
            dt = nt.nodes.new("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = tuple(sun_dir)
            nt.links.new(gn.outputs["Normal"], dt.inputs[0])
            dm = nt.nodes.new("ShaderNodeMapRange"); dm.inputs["From Min"].default_value = 0.0; dm.inputs["From Max"].default_value = 0.55; dm.inputs["To Min"].default_value = 0.0; dm.inputs["To Max"].default_value = 0.85
            nt.links.new(dt.outputs["Value"], dm.inputs["Value"])
            nt.links.new(lw.outputs["Facing"], lcr.inputs["Fac"])
            nt.links.new(lcr.outputs["Color"], bs.inputs["Emission Color"])
            nt.links.new(dm.outputs["Result"], bs.inputs["Emission Strength"])
        if bump_path:
            tb = nt.nodes.new("ShaderNodeTexImage"); ib = bpy.data.images.load(bump_path); ib.colorspace_settings.name = 'Non-Color'; tb.image = ib
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.018
            nt.links.new(tb.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        ob.data.materials.append(m)
        return ob

    # Massive sunlit Jupiter filling left 74% with crisp dark-left space terminator & pixel-exact Great Red Spot!
    jup = planet("Jupiter", 7.4, (-2.6, 5.5, 0.25), f"{ASSETS}/jupiter_2k.jpg", rough=0.84, contrast=0.20, limb_glow=True)

    # Crisp circular Europa in dramatic half-lit foreground transit right beneath the Great Red Spot!
    eur = planet("Europa", 1.12, (0.35, -5.2, -1.25), f"{ASSETS}/europa_color_4k.jpg", rough=0.42, bump_path=f"{ASSETS}/europa_color_4k.jpg", bump_str=0.28, contrast=0.10)
    eur.visible_shadow = False

    # Dramatic raking right-side solar key -> deep black left terminator + gleaming right limb arc!
    aim_sun(scene, "Sun_Jupiter", from_pos=(26.0, 9.5, 4.2), to_pos=(-1.0, 2.0, 0.0), energy=8.4, angle_deg=0.5)
    # 85mm telephoto cinema camera -> 100% RAZOR-ROUND EUROPA with ZERO perspective oval warp!
    cam = make_cam(scene, "Cam_Jup", (0.5, -26.5, 0.20), (0.25, 1.0, -0.10), lens=85.0)
    cam.location = (0.5, -26.5, 0.20); cam.keyframe_insert("location", frame=1)
    cam.location = (1.0, -23.8, 0.05); cam.keyframe_insert("location", frame=168); set_bezier(cam)

    # Pixel-measured GRS longitude (u=0.374 -> rot_z=-27 deg at hero frame 84!) + +14 deg X tilt lifts GRS prominently above Europa!
    jup.rotation_euler = (math.radians(14), 0, math.radians(-34)); jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (math.radians(14), 0, math.radians(-20)); jup.keyframe_insert("rotation_euler", frame=168); set_bezier(jup)
    eur.rotation_euler = (0, 0, math.radians(-65)); eur.keyframe_insert("rotation_euler", frame=1)
    eur.rotation_euler = (0, 0, math.radians(-37)); eur.keyframe_insert("rotation_euler", frame=168); set_bezier(eur)
    render_shot(scene, "B2_cycles_jupiter_moons", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V6 CINEMA ARCHITECTURE POLISH (C2): MOODY GLOWING HEX BIODOMES + REAL NASA PERSEVERANCE ROVER & APOLLO LM .GLBS!
# ==============================================================================
def build_C2_lunar_base_surface(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=460.0, strength=0.48)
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

    # Gritty dark charcoal lunar regolith matching dramatic terminator contrast
    mg = bpy.data.materials.new("M_Regolith_V6"); mg.use_nodes = True; nt = mg.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.94; bs.inputs["Specular IOR Level"].default_value = 0.08
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 14.0; n1.inputs["Roughness"].default_value = 0.74
    n2 = nt.nodes.new("ShaderNodeTexVoronoi"); n2.inputs["Scale"].default_value = 3.8
    nt.links.new(gn.outputs["Position"], n1.inputs["Vector"]); nt.links.new(gn.outputs["Position"], n2.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.24; cr.color_ramp.elements[0].color = (0.032, 0.035, 0.040, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.125, 0.132, 0.142, 1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.30
    nt.links.new(n2.outputs["Distance"], mh.inputs[0]); nt.links.new(n1.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.80; bp.inputs["Distance"].default_value = 0.16
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    ground.data.materials.append(mg)

    def pbr_mat(name, col, met, rough, emit=0.0, trans=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1.0); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rough
        if trans > 0: b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = 1.52
        if emit > 0: b.inputs["Emission Color"].default_value = (*col, 1.0); b.inputs["Emission Strength"].default_value = emit
        return m

    m_bronze_hex = pbr_mat("M_DarkBronzeTitanium", (0.12, 0.10, 0.085), 0.96, 0.20)
    m_dark_steel = pbr_mat("M_DarkSteel",          (0.10, 0.11, 0.13),  0.90, 0.28)
    m_glass      = pbr_mat("M_SmokyDomeGlass",     (0.28, 0.36, 0.44),  0.04, 0.03, trans=0.92)
    m_floor      = pbr_mat("M_HabitatDeck",        (0.055, 0.055, 0.06), 0.25, 0.48)
    m_warm_led   = pbr_mat("M_WarmHabLED",         (1.0,  0.70, 0.32),  0.0,  0.10, emit=12.0)
    m_amber_pad  = pbr_mat("M_AmberBeacon",        (1.0,  0.46, 0.06),  0.0,  0.10, emit=12.0)
    m_gold       = pbr_mat("M_KaptonGold",         (0.86, 0.58, 0.10),  0.96, 0.22)
    m_white_hab  = pbr_mat("M_SpaceTitanium",      (0.42, 0.45, 0.49),  0.65, 0.32)

    m_foliage = bpy.data.materials.new("M_BotanicalCanopy"); m_foliage.use_nodes = True; fnt = m_foliage.node_tree; fb = fnt.nodes.get("Principled BSDF")
    fb.inputs["Roughness"].default_value = 0.58; fb.inputs["Subsurface Weight"].default_value = 0.32
    fgn = fnt.nodes.new("ShaderNodeNewGeometry"); fns = fnt.nodes.new("ShaderNodeTexNoise"); fns.inputs["Scale"].default_value = 10.0; fns.inputs["Detail"].default_value = 8.0
    fnt.links.new(fgn.outputs["Position"], fns.inputs["Vector"])
    fcr = fnt.nodes.new("ShaderNodeValToRGB")
    fcr.color_ramp.elements[0].position = 0.26; fcr.color_ramp.elements[0].color = (0.03, 0.13, 0.02, 1.0)
    fcr.color_ramp.elements[1].position = 0.74; fcr.color_ramp.elements[1].color = (0.18, 0.42, 0.06, 1.0)
    fnt.links.new(fns.outputs["Fac"], fcr.inputs["Fac"]); fnt.links.new(fcr.outputs["Color"], fb.inputs["Base Color"])

    m_solar = bpy.data.materials.new("M_TowerSolar_V6"); m_solar.use_nodes = True
    st = m_solar.node_tree; sb = st.nodes.get("Principled BSDF")
    sb.inputs["Metallic"].default_value = 0.52; sb.inputs["Roughness"].default_value = 0.12
    sb.inputs["Coat Weight"].default_value = 0.85; sb.inputs["Coat Roughness"].default_value = 0.05
    sg = st.nodes.new("ShaderNodeTexCoord")
    ssep = st.nodes.new("ShaderNodeSeparateXYZ"); st.links.new(sg.outputs["Generated"], ssep.inputs["Vector"])
    scomb = st.nodes.new("ShaderNodeCombineXYZ")
    st.links.new(ssep.outputs["X"], scomb.inputs["X"]); st.links.new(ssep.outputs["Z"], scomb.inputs["Y"])
    br = st.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Color1"].default_value = (0.008, 0.030, 0.11, 1.0)
    br.inputs["Color2"].default_value = (0.014, 0.046, 0.16, 1.0)
    br.inputs["Mortar"].default_value = (0.48,  0.56,  0.68, 1.0)
    br.inputs["Scale"].default_value = 10.0; br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Brick Width"].default_value = 0.45; br.inputs["Row Height"].default_value = 0.22
    st.links.new(scomb.outputs["Vector"], br.inputs["Vector"])
    st.links.new(br.outputs["Color"], sb.inputs["Base Color"])
    sbp = st.nodes.new("ShaderNodeBump"); sbp.inputs["Strength"].default_value = 0.15; sbp.inputs["Distance"].default_value = 0.004
    st.links.new(br.outputs["Fac"], sbp.inputs["Height"]); st.links.new(sbp.outputs["Normal"], sb.inputs["Normal"])

    # 3 Luxury Moody Night-Glow Dual-Mesh Hexagonal Biodomes (ZERO poking core cap, rich glowing emerald interiors!)
    dome_specs = [(2.6, 5.2, 2.75), (-2.9, 7.2, 1.95), (7.0, 8.6, 1.55)]
    for idx_d, (dx, dy, rad) in enumerate(dome_specs):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=rad * 1.05, depth=0.38, location=(dx, dy, -0.06))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=rad * 0.94, depth=0.10, location=(dx, dy, 0.14))
        bpy.context.active_object.data.materials.append(m_floor)

        # Interior central core shortened cleanly to rad*0.48 so NOTHING pokes through the curved glass top!
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=rad * 0.11, depth=rad * 0.46, location=(dx, dy, 0.14 + rad * 0.23))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        for lvl, r_frac, z_frac in [(0, 0.72, 0.20), (1, 0.48, 0.39)]:
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.042, location=(dx, dy, rad * z_frac))
            bpy.context.active_object.data.materials.append(m_dark_steel)
            bpy.ops.mesh.primitive_torus_add(major_radius=rad * r_frac, minor_radius=0.018, location=(dx, dy, rad * z_frac - 0.032))
            bpy.context.active_object.data.materials.append(m_warm_led)

        # Warm golden interior spotlights illuminating emerald canopies through the dark bronze honeycomb!
        pl = bpy.data.lights.new(f"HabCoreLight_{idx_d}", type='POINT'); pl.energy = 380.0 * rad; pl.color = (1.0, 0.74, 0.38); pl.shadow_soft_size = 0.50
        plo = bpy.data.objects.new(f"HabCoreLight_{idx_d}", pl); scene.collection.objects.link(plo); plo.location = (dx, dy, rad * 0.36)

        # Dense organic hydroponic tree canopies inside each dome
        for k in range(9):
            ang = k * (math.tau / 9.0) + idx_d * 0.7
            dist = rad * random.uniform(0.28, 0.58)
            tx, ty = dx + math.cos(ang) * dist, dy + math.sin(ang) * dist
            th = rad * random.uniform(0.20, 0.34)
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.026, depth=th, location=(tx, ty, 0.15 + th * 0.5))
            bpy.context.active_object.data.materials.append(m_bronze_hex)
            for j in range(6):
                ox = tx + random.uniform(-0.18, 0.18) * rad * 0.42
                oy = ty + random.uniform(-0.18, 0.18) * rad * 0.42
                oz = 0.18 + th + random.uniform(-0.07, 0.12) * rad * 0.36
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rad * random.uniform(0.055, 0.095), location=(ox, oy, oz))
                lf = bpy.context.active_object; bpy.ops.object.shade_smooth()
                lbm = bmesh.new(); lbm.from_mesh(lf.data)
                for lv in lbm.verts:
                    lv.co *= (0.76 + 0.44 * abs(mnoise.noise(lv.co * 5.8 + Vector((k, j, idx_d)))))
                bmesh.ops.recalc_face_normals(lbm, faces=lbm.faces); lbm.to_mesh(lf.data); lbm.free()
                lf.data.materials.append(m_foliage)

        # Smoky dark-tinted curved reflective geodesic glass dome
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rad * 0.988, location=(dx, dy, 0.02))
        glass_dome = bpy.context.active_object; glass_dome.scale = (1.0, 1.0, 0.66); bpy.ops.object.shade_smooth()
        glass_dome.data.materials.append(m_glass)

        # Dark Gunmetal-Bronze Dual-Mesh Hexagonal Honeycomb Exoskeleton
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rad, location=(dx, dy, 0.02))
        hex_frame = bpy.context.active_object; hex_frame.name = f"HexFrame_{idx_d}"; hex_frame.scale = (1.0, 1.0, 0.66)
        add_dual_hex_modifier(hex_frame)
        wf = hex_frame.modifiers.new("HexRibs", 'WIREFRAME'); wf.thickness = 0.024; wf.use_even_offset = True
        hex_frame.data.materials.append(m_bronze_hex)

        # Sleek thin comms needle + amber aviation beacon sitting cleanly on apex
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.018, depth=0.58, location=(dx, dy, rad * 0.66 + 0.29))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.036, location=(dx, dy, rad * 0.66 + 0.58))
        bpy.context.active_object.data.materials.append(m_amber_pad)

    # Ribbed corrugated titanium pressurized airlock corridor + Gold Kapton bellows between Domes 1 & 2
    p1, p2 = Vector((2.6, 5.2, 0.54)), Vector((-2.9, 7.2, 0.54))
    mid = (p1 + p2) * 0.5; dvec = p2 - p1
    qrot = dvec.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.44, depth=dvec.length * 0.66, location=mid, rotation=qrot)
    bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_white_hab)
    for frac_t in [0.28, 0.35, 0.42, 0.50, 0.58, 0.65, 0.72]:
        rp = p1.lerp(p2, frac_t)
        is_gold = (abs(frac_t - 0.50) < 0.02)
        bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.50 if is_gold else 0.48, depth=0.28 if is_gold else 0.08, location=rp, rotation=qrot)
        bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_gold if is_gold else m_dark_steel)

    # NASA-STYLE VERTICAL SOLAR WING TOWERS (Deep Navy Silicon Cell Grid + Dark Steel Frame + Gold Hub!)
    for (sx, sy, yaw) in [(-6.2, 9.8, -24), (-4.4, 11.8, -24), (8.6, 11.4, -32)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.46, depth=0.34, location=(sx, sy, 0.04))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.06, depth=4.6, location=(sx, sy, 2.3))
        bpy.context.active_object.data.materials.append(m_dark_steel)
        bpy.ops.mesh.primitive_cube_add(size=0.36, location=(sx, sy, 1.45))
        bpy.context.active_object.data.materials.append(m_gold)
        for side in [-0.76, 0.76]:
            wx = sx + math.cos(math.radians(yaw)) * side
            wy = sy + math.sin(math.radians(yaw)) * side
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(wx, wy, 3.35))
            frm = bpy.context.active_object; frm.scale = (1.34, 0.055, 2.52); frm.rotation_euler = (0, 0, math.radians(yaw))
            frm.data.materials.append(m_dark_steel)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(wx, wy, 3.35))
            pan = bpy.context.active_object; pan.scale = (1.24, 0.070, 2.38); pan.rotation_euler = (0, 0, math.radians(yaw))
            pan.data.materials.append(m_solar)

    # REAL OFFICIAL NASA PERSEVERANCE ROVER .GLB grounded cleanly on foreground apron (ZERO toy box rover!)
    rover = import_normalized_glb(scene, f"{ASSETS}/perseverance.glb", 2.15, "NASA_Perseverance", upgrade_pbr=False, ground_z=True)
    rover.location = (-1.65, 2.25, 0.02); rover.rotation_euler = (0, 0, math.radians(-38))

    # REAL OFFICIAL NASA APOLLO LUNAR MODULE .GLB stationed on distant rear sunlit landing pad!
    lander = import_normalized_glb(scene, f"{ASSETS}/apollo_lm.glb", 3.1, "NASA_ApolloLM", upgrade_pbr=True, ground_z=True)
    lander.location = (0.8, 12.6, 0.10); lander.rotation_euler = (0, 0, math.radians(24))

    # HIGH-SUBDIVISION NOISE-DISPLACED ANGULAR LUNAR BOULDERS
    for idx_r in range(28):
        rx = random.uniform(-6.8, 7.8); ry = random.uniform(-1.5, 4.4)
        if math.hypot(rx - 2.6, ry - 5.2) < 3.4 or math.hypot(rx + 1.65, ry - 2.25) < 1.9: continue
        rr = random.uniform(0.06, 0.25)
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

    # Full UNCLIPPED Crescent Earth hovering cleanly with starry sky above it (z=7.8 instead of clipped 10.2!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=2.1, location=(1.8, 46.0, 7.8))
    earth = bpy.context.active_object; earth.rotation_euler = (math.radians(14), 0, math.radians(-70)); bpy.ops.object.shade_smooth()
    me = bpy.data.materials.new("M_EarthSky_V6"); me.use_nodes = True; et = me.node_tree; bse = et.nodes.get("Principled BSDF")
    bse.inputs["Roughness"].default_value = 0.62
    tie = et.nodes.new("ShaderNodeTexImage"); tie.image = bpy.data.images.load(f"{ASSETS}/earth_2k.jpg")
    et.links.new(tie.outputs["Color"], bse.inputs["Base Color"])
    elw = et.nodes.new("ShaderNodeLayerWeight"); elw.inputs["Blend"].default_value = 0.24
    ecr = et.nodes.new("ShaderNodeValToRGB")
    ecr.color_ramp.elements[0].position = 0.62; ecr.color_ramp.elements[0].color = (0,0,0,1)
    ecr.color_ramp.elements[1].position = 0.96; ecr.color_ramp.elements[1].color = (0.20, 0.56, 1.0, 1)
    et.links.new(elw.outputs["Facing"], ecr.inputs["Fac"]); et.links.new(ecr.outputs["Color"], bse.inputs["Emission Color"])
    bse.inputs["Emission Strength"].default_value = 1.4; earth.data.materials.append(me)

    # Low grazing lunar terminator sun so dark bronze domes glow dramatically with warm golden light!
    aim_sun(scene, "Sun_Base", from_pos=(-28.0, -7.5, 4.0), to_pos=(1.0, 5.5, 0.4), energy=6.2, angle_deg=0.53)
    target = bpy.data.objects.new("BaseTarget", None); target.location = (0.8, 5.6, 1.45); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Base", (-3.1, -5.0, 2.25), (0.8, 5.6, 1.45), lens=38.0, dof_dist=11.0, fstop=5.6); track_to(cam, target)
    cam.location = (-3.1, -5.0, 2.25); cam.keyframe_insert("location", frame=1)
    cam.location = ( 0.4, -6.2, 3.00); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "C2_cycles_lunar_base_surface", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V6 POLISH 4 (D1): FULL EARTH GLOBE + SLEEK TRANSLUCENT DIPOLE + WISPY AURORA CURTAIN + NASA LRO ON TRACK!
# ==============================================================================
def build_D1_earth_dipole_orbits(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=440.0, strength=0.65)
    sun_vec = Vector((-16.0, -5.5, 3.2)).normalized()

    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=2.75, location=(0, 0, 0))
    earth = bpy.context.active_object; earth.name = "SM_Earth_Surface"; bpy.ops.object.shade_smooth()
    me = bpy.data.materials.new("M_Earth_V6"); me.use_nodes = True; nt = me.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Specular IOR Level"].default_value = 0.22
    ti_col = nt.nodes.new("ShaderNodeTexImage"); ti_col.image = bpy.data.images.load(f"{ASSETS}/earth_2k.jpg")
    ti_spc = nt.nodes.new("ShaderNodeTexImage"); ispc = bpy.data.images.load(f"{ASSETS}/earth_spec_2k.jpg"); ispc.colorspace_settings.name = 'Non-Color'; ti_spc.image = ispc
    ti_lit = nt.nodes.new("ShaderNodeTexImage"); ti_lit.image = bpy.data.images.load(f"{ASSETS}/earth_lights_2k.png")
    nt.links.new(ti_col.outputs["Color"], bs.inputs["Base Color"])
    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.inputs["From Min"].default_value = 0.0; rmap.inputs["From Max"].default_value = 1.0
    rmap.inputs["To Min"].default_value = 0.88; rmap.inputs["To Max"].default_value = 0.42
    nt.links.new(ti_spc.outputs["Color"], rmap.inputs["Value"]); nt.links.new(rmap.outputs["Result"], bs.inputs["Roughness"])
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = tuple(sun_vec)
    nt.links.new(gn.outputs["Normal"], dot.inputs[0])
    nmask = nt.nodes.new("ShaderNodeMapRange"); nmask.interpolation_type = 'SMOOTHSTEP'
    nmask.inputs["From Min"].default_value = -0.14; nmask.inputs["From Max"].default_value = 0.08
    nmask.inputs["To Min"].default_value = 3.4;    nmask.inputs["To Max"].default_value = 0.0
    nt.links.new(dot.outputs["Value"], nmask.inputs["Value"])
    nt.links.new(ti_lit.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(nmask.outputs["Result"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); earth.data.materials.append(me)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=140, ring_count=96, radius=2.782, location=(0, 0, 0))
    clouds = bpy.context.active_object; clouds.name = "SM_Earth_Clouds"; bpy.ops.object.shade_smooth()
    mc = bpy.data.materials.new("M_Earth_Clouds_V6"); mc.use_nodes = True; cnt = mc.node_tree; cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial"); cbs = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cbs.inputs["Base Color"].default_value = (0.96, 0.98, 1.0, 1.0); cbs.inputs["Roughness"].default_value = 0.92
    tic = cnt.nodes.new("ShaderNodeTexImage"); tic.image = bpy.data.images.load(f"{ASSETS}/earth_clouds_1k.png")
    cnt.links.new(tic.outputs["Alpha"], cbs.inputs["Alpha"])
    cnt.links.new(cbs.outputs["BSDF"], cout.inputs["Surface"]); clouds.data.materials.append(mc)

    # Tighter, softer Rayleigh Sapphire Atmosphere Rim Shell (ZERO thick outer pipe ring!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=120, ring_count=80, radius=2.825, location=(0, 0, 0))
    atmo = bpy.context.active_object; atmo.name = "SM_Earth_Atmo"; bpy.ops.object.shade_smooth()
    atmo.visible_shadow = False
    ma = bpy.data.materials.new("M_Rayleigh_Atmo_V6"); ma.use_nodes = True; ant = ma.node_tree; ant.nodes.clear()
    aout = ant.nodes.new("ShaderNodeOutputMaterial")
    atr = ant.nodes.new("ShaderNodeBsdfTransparent")
    aem = ant.nodes.new("ShaderNodeEmission"); aem.inputs["Color"].default_value = (0.16, 0.56, 1.0, 1.0); aem.inputs["Strength"].default_value = 2.6
    amix = ant.nodes.new("ShaderNodeMixShader")
    lw = ant.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.36
    acr = ant.nodes.new("ShaderNodeValToRGB")
    acr.color_ramp.elements[0].position = 0.62; acr.color_ramp.elements[0].color = (0,0,0,1)
    acr.color_ramp.elements[1].position = 0.98; acr.color_ramp.elements[1].color = (0.68,0.68,0.68,1)
    agn = ant.nodes.new("ShaderNodeNewGeometry")
    adot = ant.nodes.new("ShaderNodeVectorMath"); adot.operation = 'DOT_PRODUCT'; adot.inputs[1].default_value = tuple(sun_vec)
    ant.links.new(agn.outputs["Normal"], adot.inputs[0])
    aday = ant.nodes.new("ShaderNodeMapRange"); aday.inputs["From Min"].default_value = -0.25; aday.inputs["From Max"].default_value = 0.40; aday.inputs["To Min"].default_value = 0.12; aday.inputs["To Max"].default_value = 1.0
    ant.links.new(adot.outputs["Value"], aday.inputs["Value"])
    amul = ant.nodes.new("ShaderNodeMath"); amul.operation = 'MULTIPLY'
    ant.links.new(lw.outputs["Facing"], acr.inputs["Fac"])
    ant.links.new(acr.outputs["Color"], amul.inputs[0]); ant.links.new(aday.outputs["Result"], amul.inputs[1])
    ant.links.new(amul.outputs["Value"], amix.inputs["Fac"]); ant.links.new(atr.outputs["BSDF"], amix.inputs[1]); ant.links.new(aem.outputs["Emission"], amix.inputs[2])
    ant.links.new(amix.outputs["Shader"], aout.inputs["Surface"]); atmo.data.materials.append(ma)

    # Razor-Delicate Translucent Plasma Dipole Magnetosphere (ZERO shadows!)
    mag_rig = bpy.data.objects.new("Magnetosphere_Rig", None); scene.collection.objects.link(mag_rig)
    mag_rig.rotation_euler = (math.radians(8), math.radians(-11.5), math.radians(18))

    m_dip = bpy.data.materials.new("M_PlasmaDipole_V6"); m_dip.use_nodes = True; dnt = m_dip.node_tree; dnt.nodes.clear()
    dout = dnt.nodes.new("ShaderNodeOutputMaterial")
    dtr = dnt.nodes.new("ShaderNodeBsdfTransparent")
    dem = dnt.nodes.new("ShaderNodeEmission"); dem.inputs["Color"].default_value = (0.14, 0.72, 1.0, 1.0); dem.inputs["Strength"].default_value = 2.4
    dmix = dnt.nodes.new("ShaderNodeMixShader"); dmix.inputs["Fac"].default_value = 0.42
    dnt.links.new(dtr.outputs["BSDF"], dmix.inputs[1]); dnt.links.new(dem.outputs["Emission"], dmix.inputs[2])
    dnt.links.new(dmix.outputs["Shader"], dout.inputs["Surface"])

    for i in range(10):
        az = math.radians(i * 36.0 + 18.0)
        for shell_idx, R_eq in enumerate([4.85, 6.25]):
            if shell_idx == 1 and (i % 2 == 1):
                continue
            cd = bpy.data.curves.new(f"Dipole_{i}_{shell_idx}", type='CURVE'); cd.dimensions = '3D'
            cd.bevel_depth = 0.008 if shell_idx == 0 else 0.006
            sp = cd.splines.new('POLY'); pts = 64; sp.points.add(pts - 1)
            for j in range(pts):
                lat = -math.radians(74) + (math.radians(148) * j / (pts - 1))
                r = max(R_eq * (math.cos(lat) ** 2), 2.72)
                sp.points[j].co = (r * math.cos(lat) * math.cos(az), r * math.cos(lat) * math.sin(az), r * math.sin(lat), 1.0)
            co = bpy.data.objects.new(f"Dipole_{i}_{shell_idx}", cd); scene.collection.objects.link(co)
            co.data.materials.append(m_dip); co.parent = mag_rig
            co.visible_shadow = False; co.visible_diffuse = False

    # Wispy Vertical Feathered Emerald Aurora Curtain (ZERO solid mint donut ring!)
    m_aur = bpy.data.materials.new("M_AuroraCurtain_V6"); m_aur.use_nodes = True; rnt = m_aur.node_tree; rnt.nodes.clear()
    rout = rnt.nodes.new("ShaderNodeOutputMaterial"); rtr = rnt.nodes.new("ShaderNodeBsdfTransparent")
    rem = rnt.nodes.new("ShaderNodeEmission"); rem.inputs["Color"].default_value = (0.08, 1.0, 0.56, 1.0); rem.inputs["Strength"].default_value = 3.0
    rtc = rnt.nodes.new("ShaderNodeTexCoord"); rsep = rnt.nodes.new("ShaderNodeSeparateXYZ"); rnt.links.new(rtc.outputs["Generated"], rsep.inputs["Vector"])
    # Vertical smoothstep fade to 0 at both top & bottom edges of open cylinder!
    v_lo = rnt.nodes.new("ShaderNodeMapRange"); v_lo.interpolation_type = 'SMOOTHSTEP'; v_lo.inputs["From Min"].default_value = 0.0; v_lo.inputs["From Max"].default_value = 0.35
    v_hi = rnt.nodes.new("ShaderNodeMapRange"); v_hi.interpolation_type = 'SMOOTHSTEP'; v_hi.inputs["From Min"].default_value = 1.0; v_hi.inputs["From Max"].default_value = 0.45
    rnt.links.new(rsep.outputs["Z"], v_lo.inputs["Value"]); rnt.links.new(rsep.outputs["Z"], v_hi.inputs["Value"])
    v_env = rnt.nodes.new("ShaderNodeMath"); v_env.operation = 'MULTIPLY'
    rnt.links.new(v_lo.outputs["Result"], v_env.inputs[0]); rnt.links.new(v_hi.outputs["Result"], v_env.inputs[1])
    rmap = rnt.nodes.new("ShaderNodeMapping"); rmap.inputs["Scale"].default_value = (12.0, 12.0, 1.2)
    rnt.links.new(rtc.outputs["Generated"], rmap.inputs["Vector"])
    rns = rnt.nodes.new("ShaderNodeTexNoise"); rns.inputs["Scale"].default_value = 1.6; rns.inputs["Detail"].default_value = 6.0
    rnt.links.new(rmap.outputs["Vector"], rns.inputs["Vector"])
    rcr = rnt.nodes.new("ShaderNodeValToRGB")
    rcr.color_ramp.elements[0].position = 0.40; rcr.color_ramp.elements[0].color = (0,0,0,1)
    rcr.color_ramp.elements[1].position = 0.80; rcr.color_ramp.elements[1].color = (0.42,0.42,0.42,1)
    rnt.links.new(rns.outputs["Fac"], rcr.inputs["Fac"])
    raf = rnt.nodes.new("ShaderNodeMath"); raf.operation = 'MULTIPLY'
    rnt.links.new(v_env.outputs["Value"], raf.inputs[0]); rnt.links.new(rcr.outputs["Color"], raf.inputs[1])
    rmix = rnt.nodes.new("ShaderNodeMixShader")
    rnt.links.new(raf.outputs["Value"], rmix.inputs["Fac"]); rnt.links.new(rtr.outputs["BSDF"], rmix.inputs[1]); rnt.links.new(rem.outputs["Emission"], rmix.inputs[2])
    rnt.links.new(rmix.outputs["Shader"], rout.inputs["Surface"])
    for sign_z in [1.0, -1.0]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=0.78, depth=0.36, end_fill_type='NOTHING', location=(0, 0, sign_z * 2.70))
        au = bpy.context.active_object; bpy.ops.object.shade_smooth(); au.data.materials.append(m_aur); au.parent = mag_rig
        au.visible_shadow = False; au.visible_diffuse = False

    # Inclined Glowing LEO Orbital Track + REAL NASA LRO .glb mounted DIRECTLY ON THE ORBITAL RING!
    orb_rig = bpy.data.objects.new("LEO_Orbit_Rig", None); scene.collection.objects.link(orb_rig)
    orb_rig.rotation_euler = (math.radians(32), math.radians(-18), 0)
    cd_orb = bpy.data.curves.new("LEO_Track", type='CURVE'); cd_orb.dimensions = '3D'; cd_orb.bevel_depth = 0.008
    sp_o = cd_orb.splines.new('POLY'); sp_o.use_cyclic_u = True; sp_o.points.add(95)
    for j in range(96):
        th = j * math.tau / 96.0
        sp_o.points[j].co = (3.65 * math.cos(th), 3.65 * math.sin(th), 0.0, 1.0)
    orb_obj = bpy.data.objects.new("LEO_Track", cd_orb); scene.collection.objects.link(orb_obj)
    orb_obj.parent = orb_rig; orb_obj.visible_shadow = False; orb_obj.visible_diffuse = False
    m_orb = bpy.data.materials.new("M_OrbitGold_V6"); m_orb.use_nodes = True; ont = m_orb.node_tree; ont.nodes.clear()
    oout = ont.nodes.new("ShaderNodeOutputMaterial"); otr = ont.nodes.new("ShaderNodeBsdfTransparent")
    oem = ont.nodes.new("ShaderNodeEmission"); oem.inputs["Color"].default_value = (1.0, 0.76, 0.24, 1.0); oem.inputs["Strength"].default_value = 3.0
    omix = ont.nodes.new("ShaderNodeMixShader"); omix.inputs["Fac"].default_value = 0.52
    ont.links.new(otr.outputs["BSDF"], omix.inputs[1]); ont.links.new(oem.outputs["Emission"], omix.inputs[2]); ont.links.new(omix.outputs["Shader"], oout.inputs["Surface"])
    orb_obj.data.materials.append(m_orb)

    sat_rig = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 1.15, "LEO_Sat", upgrade_pbr=True)
    sat_rig.parent = orb_rig
    sat_ang = math.radians(-42)
    sat_rig.location = (3.65 * math.cos(sat_ang), 3.65 * math.sin(sat_ang), 0.0)
    sat_rig.rotation_euler = (math.radians(15), math.radians(-12), math.radians(40))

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
# V6 POLISH 5 (D2): JAGGED RIDGED-FRACTAL MONOLITH + EARTHSHINE UPLIGHT + CLOUDY BLUE EARTH HORIZON!
# ==============================================================================
def build_D2_interstellar_anomaly(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=460.0, strength=0.75)

    # Raised cleanly (+0.40 Z) above Earth's glowing blue horizon so full silhouette floats cleanly in space!
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1.0, location=(-0.15, 0.0, 1.05))
    rock = bpy.context.active_object; rock.name = "SM_Interstellar_3I_Atlas"
    bm = bmesh.new(); bm.from_mesh(rock.data)
    for v in bm.verts:
        p = v.co.copy()
        taper = 1.0 - 0.36 * (abs(p.x) ** 1.6)
        bend_z = 0.22 * (p.x ** 2) - 0.08 * p.x
        base = Vector((p.x * 2.75, p.y * 0.66 * taper, p.z * 0.48 * taper + bend_z))
        rmf = mnoise.ridged_multi_fractal(p * 2.2 + Vector((1.4, -0.7, 2.1)), 0.9, 2.15, 5, 1.0, 1.0)
        f2  = mnoise.fractal(p * 6.5 + Vector((-2.3, 1.1, 0.8)), 0.75, 2.0, 4)
        crater1 = -0.22 * math.exp(-((p.x - 0.35)**2 + (p.y + 0.45)**2 + (p.z - 0.15)**2) * 8.0)
        crater2 = -0.15 * math.exp(-((p.x + 0.55)**2 + (p.y + 0.35)**2 + (p.z + 0.20)**2) * 11.0)
        nrm = p.normalized()
        disp = (rmf - 0.72) * 0.38 + f2 * 0.09 + crater1 + crater2
        v.co = base + Vector((nrm.x * disp * 0.45, nrm.y * disp * 0.75, nrm.z * disp * 0.75))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(rock.data); bm.free()
    bpy.ops.object.shade_smooth()

    mr = bpy.data.materials.new("M_InterstellarRock_V6"); mr.use_nodes = True; nt = mr.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.82; bs.inputs["Specular IOR Level"].default_value = 0.24
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 3.2; n1.inputs["Detail"].default_value = 14.0; n1.inputs["Roughness"].default_value = 0.76
    v1 = nt.nodes.new("ShaderNodeTexVoronoi"); v1.feature = 'DISTANCE_TO_EDGE'; v1.inputs["Scale"].default_value = 5.5
    nt.links.new(gn.outputs["Position"], n1.inputs["Vector"]); nt.links.new(gn.outputs["Position"], v1.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.24; cr.color_ramp.elements[0].color = (0.042, 0.032, 0.030, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.21,  0.125, 0.092, 1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.28
    nt.links.new(v1.outputs["Distance"], mh.inputs[0]); nt.links.new(n1.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.90; bp.inputs["Distance"].default_value = 0.14
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    rock.data.materials.append(mr)

    # Zero-Hard-Edge Feathered Volumetric Cyan Sublimation Ion Tail
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(2.6, 0.45, 1.75), rotation=(math.radians(-12), math.radians(-22), math.radians(14)))
    plume = bpy.context.active_object; plume.name = "FX_SoftIonTail"; plume.scale = (5.2, 2.2, 2.2)
    plume.visible_shadow = False
    mp = bpy.data.materials.new("M_FeatheredIonTail_V6"); mp.use_nodes = True; pnt = mp.node_tree; pnt.nodes.clear()
    pout = pnt.nodes.new("ShaderNodeOutputMaterial")
    pvol = pnt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.34, 0.88, 1.0, 1.0)
    pvol.inputs["Emission Color"].default_value = (0.20, 0.84, 1.0, 1.0)
    tc = pnt.nodes.new("ShaderNodeTexCoord")
    sep = pnt.nodes.new("ShaderNodeSeparateXYZ"); pnt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    ax_in = pnt.nodes.new("ShaderNodeMapRange"); ax_in.interpolation_type = 'SMOOTHSTEP'
    ax_in.inputs["From Min"].default_value = 0.04; ax_in.inputs["From Max"].default_value = 0.22
    pnt.links.new(sep.outputs["X"], ax_in.inputs["Value"])
    ax_out = pnt.nodes.new("ShaderNodeMapRange"); ax_out.interpolation_type = 'SMOOTHSTEP'
    ax_out.inputs["From Min"].default_value = 0.92; ax_out.inputs["From Max"].default_value = 0.18
    pnt.links.new(sep.outputs["X"], ax_out.inputs["Value"])
    ax_env = pnt.nodes.new("ShaderNodeMath"); ax_env.operation = 'MULTIPLY'
    pnt.links.new(ax_in.outputs["Result"], ax_env.inputs[0]); pnt.links.new(ax_out.outputs["Result"], ax_env.inputs[1])
    dy_n = pnt.nodes.new("ShaderNodeMath"); dy_n.operation = 'SUBTRACT'; dy_n.inputs[1].default_value = 0.5; pnt.links.new(sep.outputs["Y"], dy_n.inputs[0])
    dz_n = pnt.nodes.new("ShaderNodeMath"); dz_n.operation = 'SUBTRACT'; dz_n.inputs[1].default_value = 0.5; pnt.links.new(sep.outputs["Z"], dz_n.inputs[0])
    dy2 = pnt.nodes.new("ShaderNodeMath"); dy2.operation = 'MULTIPLY'; pnt.links.new(dy_n.outputs["Value"], dy2.inputs[0]); pnt.links.new(dy_n.outputs["Value"], dy2.inputs[1])
    dz2 = pnt.nodes.new("ShaderNodeMath"); dz2.operation = 'MULTIPLY'; pnt.links.new(dz_n.outputs["Value"], dz2.inputs[0]); pnt.links.new(dz_n.outputs["Value"], dz2.inputs[1])
    r2 = pnt.nodes.new("ShaderNodeMath"); r2.operation = 'ADD'; pnt.links.new(dy2.outputs["Value"], r2.inputs[0]); pnt.links.new(dz2.outputs["Value"], r2.inputs[1])
    r_dist = pnt.nodes.new("ShaderNodeMath"); r_dist.operation = 'SQRT'; pnt.links.new(r2.outputs["Value"], r_dist.inputs[0])
    cone_r = pnt.nodes.new("ShaderNodeMapRange"); cone_r.inputs["From Min"].default_value = 0.0; cone_r.inputs["From Max"].default_value = 1.0
    cone_r.inputs["To Min"].default_value = 0.10; cone_r.inputs["To Max"].default_value = 0.42
    pnt.links.new(sep.outputs["X"], cone_r.inputs["Value"])
    r_norm = pnt.nodes.new("ShaderNodeMath"); r_norm.operation = 'DIVIDE'; pnt.links.new(r_dist.outputs["Value"], r_norm.inputs[0]); pnt.links.new(cone_r.outputs["Result"], r_norm.inputs[1])
    rad_env = pnt.nodes.new("ShaderNodeMapRange"); rad_env.interpolation_type = 'SMOOTHSTEP'
    rad_env.inputs["From Min"].default_value = 1.0; rad_env.inputs["From Max"].default_value = 0.0
    pnt.links.new(r_norm.outputs["Value"], rad_env.inputs["Value"])
    map_n = pnt.nodes.new("ShaderNodeMapping"); map_n.inputs["Scale"].default_value = (1.6, 5.5, 5.5)
    pnt.links.new(tc.outputs["Generated"], map_n.inputs["Vector"])
    wisp = pnt.nodes.new("ShaderNodeTexNoise"); wisp.inputs["Scale"].default_value = 2.4; wisp.inputs["Detail"].default_value = 8.0
    pnt.links.new(map_n.outputs["Vector"], wisp.inputs["Vector"])
    wcr = pnt.nodes.new("ShaderNodeValToRGB")
    wcr.color_ramp.elements[0].position = 0.30; wcr.color_ramp.elements[0].color = (0.14,0.14,0.14,1)
    wcr.color_ramp.elements[1].position = 0.78; wcr.color_ramp.elements[1].color = (1.0,1.0,1.0,1)
    pnt.links.new(wisp.outputs["Fac"], wcr.inputs["Fac"])
    env1 = pnt.nodes.new("ShaderNodeMath"); env1.operation = 'MULTIPLY'; pnt.links.new(ax_env.outputs["Value"], env1.inputs[0]); pnt.links.new(rad_env.outputs["Result"], env1.inputs[1])
    env2 = pnt.nodes.new("ShaderNodeMath"); env2.operation = 'MULTIPLY'; pnt.links.new(env1.outputs["Value"], env2.inputs[0]); pnt.links.new(wcr.outputs["Color"], env2.inputs[1])
    dens = pnt.nodes.new("ShaderNodeMath"); dens.operation = 'MULTIPLY'; dens.inputs[1].default_value = 0.18; pnt.links.new(env2.outputs["Value"], dens.inputs[0])
    ems  = pnt.nodes.new("ShaderNodeMath"); ems.operation  = 'MULTIPLY'; ems.inputs[1].default_value = 0.85; pnt.links.new(env2.outputs["Value"], ems.inputs[0])
    pnt.links.new(dens.outputs["Value"], pvol.inputs["Density"])
    pnt.links.new(ems.outputs["Value"], pvol.inputs["Emission Strength"])
    pnt.links.new(pvol.outputs["Volume"], pout.inputs["Volume"]); plume.data.materials.append(mp)

    # Equatorial Curved Blue Earth Horizon + Raised Cloud Layer
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=110, radius=16.5, location=(0.0, 12.5, -18.5))
    eh = bpy.context.active_object; eh.rotation_euler = (math.radians(82), math.radians(-18), math.radians(34)); bpy.ops.object.shade_smooth()
    meh = bpy.data.materials.new("M_EarthHorizon_V6"); meh.use_nodes = True; ent = meh.node_tree; ebs = ent.nodes.get("Principled BSDF")
    ebs.inputs["Roughness"].default_value = 0.72; ebs.inputs["Specular IOR Level"].default_value = 0.12
    eti = ent.nodes.new("ShaderNodeTexImage"); eti.image = bpy.data.images.load(f"{ASSETS}/earth_2k.jpg")
    ent.links.new(eti.outputs["Color"], ebs.inputs["Base Color"])
    lw = ent.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.24
    ecr = ent.nodes.new("ShaderNodeValToRGB")
    ecr.color_ramp.elements[0].position = 0.62; ecr.color_ramp.elements[0].color = (0,0,0,1)
    ecr.color_ramp.elements[1].position = 0.97; ecr.color_ramp.elements[1].color = (0.18, 0.60, 1.0, 1)
    ent.links.new(lw.outputs["Facing"], ecr.inputs["Fac"]); ent.links.new(ecr.outputs["Color"], ebs.inputs["Emission Color"])
    ebs.inputs["Emission Strength"].default_value = 2.0; eh.data.materials.append(meh)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=140, ring_count=96, radius=16.58, location=(0.0, 12.5, -18.5))
    ehc = bpy.context.active_object; ehc.rotation_euler = (math.radians(82), math.radians(-18), math.radians(38)); bpy.ops.object.shade_smooth()
    mhc = bpy.data.materials.new("M_EarthHorizonClouds_V6"); mhc.use_nodes = True; cnt = mhc.node_tree; cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial"); cbs = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cbs.inputs["Base Color"].default_value = (0.94, 0.97, 1.0, 1.0); cbs.inputs["Roughness"].default_value = 0.92
    tic = cnt.nodes.new("ShaderNodeTexImage"); tic.image = bpy.data.images.load(f"{ASSETS}/earth_clouds_1k.png")
    cnt.links.new(tic.outputs["Alpha"], cbs.inputs["Alpha"])
    cnt.links.new(cbs.outputs["BSDF"], cout.inputs["Surface"]); ehc.data.materials.append(mhc)

    # Strong solar rim + rich sapphire Earthshine uplight revealing rocky underside fractures!
    aim_sun(scene, "Sun_Rim", from_pos=(-12.0, 2.5, 9.5), to_pos=(0, 0, 1.0), energy=8.0, angle_deg=0.53)
    eb = bpy.data.lights.new("Earth_Bounce", type='AREA'); eb.energy = 280.0; eb.size = 11.0; eb.color = (0.28, 0.66, 1.0)
    ebo = bpy.data.objects.new("Earth_Bounce", eb); scene.collection.objects.link(ebo); ebo.location = (0, -2.2, -2.5)
    ebo.rotation_euler = (Vector((0, 0, 1.05)) - ebo.location).to_track_quat('-Z', 'Y').to_euler()

    cam = make_cam(scene, "Cam_Anomaly", (0.15, -8.6, 1.15), (0.35, 0.0, 0.72), lens=50.0)
    rock.rotation_euler = (math.radians(6), math.radians(-12), math.radians(-10)); rock.keyframe_insert("rotation_euler", frame=1)
    rock.rotation_euler = (math.radians(14), math.radians(4),  math.radians(14));  rock.keyframe_insert("rotation_euler", frame=168); set_bezier(rock)
    cam.location = (0.15, -8.6, 1.15); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.35, -7.4, 0.92); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D2_cycles_interstellar_anomaly", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V6 POLISH 6 (D3): AEROSPACE SCALE SHOWCASE - 100% UNCLIPPED JWST MIRRORS + ZERO STRAY BAR + DEEP OBSIDIAN GRID!
# ==============================================================================
def build_D3_spacecraft_scale_lineup(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    scene.view_settings.exposure = 0.24

    voy  = import_normalized_glb(scene, f"{ASSETS}/voyager.glb",  2.3, "Voyager", upgrade_pbr=True, prune_stray=True)
    lro  = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 2.9, "LRO",     upgrade_pbr=True, prune_stray=True)
    jwst = import_normalized_glb(scene, f"{ASSETS}/jwst.glb",     5.2, "JWST",    upgrade_pbr=True, prune_stray=True)

    # Diagonal hero formation with 100% unclipped JWST + 18 iconic golden hexagonal primary mirrors shining toward camera!
    voy.location  = (-3.45,  2.35, 0.40); voy.rotation_euler  = (math.radians(14), math.radians(-12), math.radians(38))
    lro.location  = (-0.55,  0.25, 0.30); lro.rotation_euler  = (math.radians(20), math.radians(-12), math.radians(34))
    jwst.location = ( 1.85, -1.55, 0.25); jwst.rotation_euler = (math.radians(-18), math.radians(12), math.radians(212))

    # Deep matte obsidian studio stage (ZERO bright grey glare wash in corners!) with crisp dark-sapphire blueprint grid
    bpy.ops.mesh.primitive_plane_add(size=48.0, location=(0.0, 0.0, -2.55))
    stage = bpy.context.active_object; stage.name = "SM_AerospaceScaleStage"
    stage.visible_shadow = False
    ms = bpy.data.materials.new("M_ObsidianGridStage_V6"); ms.use_nodes = True; nt = ms.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.001, 0.002, 0.004, 1.0)
    bs.inputs["Metallic"].default_value = 0.0; bs.inputs["Roughness"].default_value = 0.88; bs.inputs["Specular IOR Level"].default_value = 0.03
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gn.outputs["Position"], sep.inputs["Vector"])
    def axis_line(val_out):
        sc = nt.nodes.new("ShaderNodeMath"); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = 1.0; nt.links.new(val_out, sc.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = 'FRACT'; nt.links.new(sc.outputs["Value"], fr.inputs[0])
        sb = nt.nodes.new("ShaderNodeMath"); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = 0.5; nt.links.new(fr.outputs["Value"], sb.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = 'ABSOLUTE'; nt.links.new(sb.outputs["Value"], ab.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs["From Min"].default_value = 0.484; mr.inputs["From Max"].default_value = 0.496
        nt.links.new(ab.outputs["Value"], mr.inputs["Value"])
        return mr.outputs["Result"]
    gx = axis_line(sep.outputs["X"]); gy = axis_line(sep.outputs["Y"])
    gmax = nt.nodes.new("ShaderNodeMath"); gmax.operation = 'MAXIMUM'; nt.links.new(gx, gmax.inputs[0]); nt.links.new(gy, gmax.inputs[1])
    rdist = nt.nodes.new("ShaderNodeVectorMath"); rdist.operation = 'LENGTH'; nt.links.new(gn.outputs["Position"], rdist.inputs[0])
    rfade = nt.nodes.new("ShaderNodeMapRange"); rfade.interpolation_type = 'SMOOTHSTEP'
    rfade.inputs["From Min"].default_value = 10.5; rfade.inputs["From Max"].default_value = 2.0
    rfade.inputs["To Min"].default_value = 0.0; rfade.inputs["To Max"].default_value = 0.18
    nt.links.new(rdist.outputs["Value"], rfade.inputs["Value"])
    gmul = nt.nodes.new("ShaderNodeMath"); gmul.operation = 'MULTIPLY'
    nt.links.new(gmax.outputs["Value"], gmul.inputs[0]); nt.links.new(rfade.outputs["Result"], gmul.inputs[1])
    bs.inputs["Emission Color"].default_value = (0.14, 0.38, 0.72, 1.0)
    nt.links.new(gmul.outputs["Value"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); stage.data.materials.append(ms)

    aim_sun(scene, "Key_Studio", from_pos=(-9.0, -11.0, 11.5), to_pos=(0, 0, 0), energy=5.6, angle_deg=3.0)
    rm = bpy.data.lights.new("Rim_Back", type='AREA'); rm.energy = 360.0; rm.size = 10.0; rm.color = (0.68, 0.86, 1.0)
    rmo = bpy.data.objects.new("Rim_Back", rm); scene.collection.objects.link(rmo); rmo.location = (6.5, 9.5, 7.0)
    rmo.rotation_euler = (Vector((0,0,0)) - rmo.location).to_track_quat('-Z', 'Y').to_euler()
    fl = bpy.data.lights.new("Fill_Warm", type='AREA'); fl.energy = 150.0; fl.size = 10.0; fl.color = (1.0, 0.94, 0.86)
    flo = bpy.data.objects.new("Fill_Warm", fl); scene.collection.objects.link(flo); flo.location = (-7.5, -8.0, 3.2)
    flo.rotation_euler = (Vector((0,0,0)) - flo.location).to_track_quat('-Z', 'Y').to_euler()

    # Balanced Orthographic Camera framing ALL 3 spacecraft with generous breathing room!
    cam = make_cam(scene, "Cam_Scale", (-0.1, -12.0, 9.8), (-0.1, 0.1, 0.2), ortho_scale=11.2)
    cam.location = (-0.5, -12.0, 9.8); cam.keyframe_insert("location", frame=1)
    cam.location = ( 0.4, -12.0, 9.8); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D3_cycles_spacecraft_scale_lineup", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V6 FIX 7 (D4): OPEN-FOREGROUND JAGGED BASALT CALDERA + ORGANIC WARPED LAVA LAKE + HALF-LIT JUPITER!
# Fixed V5 camera-inside-wall occlusion: southern view corridor is 100% open looking north across blazing fissures!
# ==============================================================================
def build_D4_io_volcanic_caldera(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=440.0, strength=0.68)

    mesh = bpy.data.meshes.new("SM_IoCaldera"); terr = bpy.data.objects.new("SM_IoCaldera", mesh); scene.collection.objects.link(terr)
    bm = bmesh.new(); size = 84.0; bmesh.ops.create_grid(bm, x_segments=280, y_segments=280, size=size * 0.5)
    for v in bm.verts:
        warp_r = 2.4 * mnoise.noise(Vector((v.co.x * 0.08, v.co.y * 0.08, 1.3)))
        # Open southern foreground corridor (y < 2) + CLAMPED rim height so jagged volcanic cliffs crest cleanly below Jupiter!
        r = math.hypot(v.co.x * 0.80, max(0.0, v.co.y - 3.5) * 0.92) + warp_r
        south_open = min(1.0, max(0.0, (v.co.y + 5.0) / 8.0))
        # Bell-shaped ridge crest peaking cleanly around r=14..24 and dropping off behind so Jupiter fills upper 55% of frame!
        rim_rise = min(1.0, max(0.0, (r - 8.2) / 9.0))
        rim_fall = min(1.0, max(0.0, (34.0 - r) / 14.0))
        rim = rim_rise * (0.45 + 0.55 * rim_fall) * south_open
        # Flanking basalt peaks on left & right with lower dramatic central saddle framing Jupiter!
        saddle = 1.0 - 0.52 * math.exp(-((v.co.x - 1.2) ** 2) / 85.0)
        if rim > 0.02:
            rmf1 = mnoise.ridged_multi_fractal(Vector((v.co.x * 0.09, v.co.y * 0.09, 0.4)), 0.92, 2.1, 6, 1.0, 1.0)
            rmf2 = mnoise.ridged_multi_fractal(Vector((v.co.x * 0.26, v.co.y * 0.26, 2.7)), 0.85, 2.0, 4, 1.0, 1.0)
            raw_h = rim * saddle * (1.2 + 3.8 * rmf1 + 1.0 * rmf2)
            terraced = raw_h - 0.14 * math.sin(raw_h * 2.4)
            v.co.z = max(0.06, min(7.2, terraced))
        else:
            v.co.z = 0.07 * mnoise.fractal(Vector((v.co.x * 0.45, v.co.y * 0.45, 0.2)), 0.8, 2.0, 4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()

    # Dark Volcanic Basalt Cliffs + Sulfur Fumarole Streaks + Organic Domain-Warped Fractured Lava Lake (85% dark basalt crust!)
    mi = bpy.data.materials.new("M_IoCalderaLava_V6"); mi.use_nodes = True; nt = mi.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gn.outputs["Position"], sep.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.55; ns.inputs["Detail"].default_value = 14.0; ns.inputs["Roughness"].default_value = 0.78
    nt.links.new(gn.outputs["Position"], ns.inputs["Vector"])
    ns_fine = nt.nodes.new("ShaderNodeTexNoise"); ns_fine.inputs["Scale"].default_value = 3.8; ns_fine.inputs["Detail"].default_value = 10.0; ns_fine.inputs["Roughness"].default_value = 0.74
    nt.links.new(gn.outputs["Position"], ns_fine.inputs["Vector"])

    alb_cliff = nt.nodes.new("ShaderNodeValToRGB")
    alb_cliff.color_ramp.elements[0].position = 0.30; alb_cliff.color_ramp.elements[0].color = (0.024, 0.022, 0.020, 1.0)
    alb_cliff.color_ramp.elements[1].position = 0.78; alb_cliff.color_ramp.elements[1].color = (0.24,  0.18,  0.055, 1.0)
    e_mid_c = alb_cliff.color_ramp.elements.new(0.56); e_mid_c.color = (0.072, 0.056, 0.038, 1.0)
    nt.links.new(ns.outputs["Fac"], alb_cliff.inputs["Fac"])
    cliff_z = nt.nodes.new("ShaderNodeMapRange"); cliff_z.interpolation_type = 'SMOOTHSTEP'
    cliff_z.inputs["From Min"].default_value = 0.16; cliff_z.inputs["From Max"].default_value = 0.95
    nt.links.new(sep.outputs["Z"], cliff_z.inputs["Value"])
    alb_mix = nt.nodes.new("ShaderNodeMix"); alb_mix.data_type = 'RGBA'
    alb_mix.inputs[6].default_value = (0.015, 0.015, 0.016, 1.0)
    nt.links.new(cliff_z.outputs["Result"], alb_mix.inputs["Factor"])
    nt.links.new(alb_cliff.outputs["Color"], alb_mix.inputs[7])
    nt.links.new(alb_mix.outputs[2], bs.inputs["Base Color"])

    rmp = nt.nodes.new("ShaderNodeMapRange"); rmp.inputs["From Min"].default_value = 0.0; rmp.inputs["From Max"].default_value = 1.0
    rmp.inputs["To Min"].default_value = 0.38; rmp.inputs["To Max"].default_value = 0.88
    nt.links.new(cliff_z.outputs["Result"], rmp.inputs["Value"]); nt.links.new(rmp.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.30

    bmix = nt.nodes.new("ShaderNodeMath"); bmix.operation = 'MULTIPLY_ADD'; bmix.inputs[1].default_value = 0.45
    nt.links.new(ns_fine.outputs["Fac"], bmix.inputs[0]); nt.links.new(ns.outputs["Fac"], bmix.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.92; bp.inputs["Distance"].default_value = 0.24
    nt.links.new(bmix.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # Heavy domain-warped organic basalt plate cracks (ZERO uniform hexagon wireframe!)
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

    crack = nt.nodes.new("ShaderNodeValToRGB")
    crack.color_ramp.elements[0].position = 0.0;    crack.color_ramp.elements[0].color = (1.0, 0.92, 0.42, 1.0)
    crack.color_ramp.elements[1].position = 0.052;  crack.color_ramp.elements[1].color = (0.0, 0.0,  0.0,  1.0)
    e1 = crack.color_ramp.elements.new(0.014); e1.color = (1.0, 0.30, 0.015, 1.0)
    e2 = crack.color_ramp.elements.new(0.032); e2.color = (0.52, 0.03, 0.002, 1.0)
    nt.links.new(ve.outputs["Distance"], crack.inputs["Fac"])

    n_act = nt.nodes.new("ShaderNodeTexNoise"); n_act.inputs["Scale"].default_value = 0.16; n_act.inputs["Detail"].default_value = 5.0
    nt.links.new(gn.outputs["Position"], n_act.inputs["Vector"])
    act_rng = nt.nodes.new("ShaderNodeMapRange"); act_rng.interpolation_type = 'SMOOTHSTEP'
    act_rng.inputs["From Min"].default_value = 0.34; act_rng.inputs["From Max"].default_value = 0.66
    act_rng.inputs["To Min"].default_value = 0.08; act_rng.inputs["To Max"].default_value = 1.0
    nt.links.new(n_act.outputs["Fac"], act_rng.inputs["Value"])

    floor_mask = nt.nodes.new("ShaderNodeMapRange"); floor_mask.interpolation_type = 'SMOOTHSTEP'
    floor_mask.inputs["From Min"].default_value = 0.34; floor_mask.inputs["From Max"].default_value = 0.10
    floor_mask.inputs["To Min"].default_value = 0.0;    floor_mask.inputs["To Max"].default_value = 28.0
    nt.links.new(sep.outputs["Z"], floor_mask.inputs["Value"])
    em_str = nt.nodes.new("ShaderNodeMath"); em_str.operation = 'MULTIPLY'
    nt.links.new(floor_mask.outputs["Result"], em_str.inputs[0]); nt.links.new(act_rng.outputs["Result"], em_str.inputs[1])
    nt.links.new(crack.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(em_str.outputs["Value"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); terr.data.materials.append(mi)

    # Fiery orange magma bounce uplights washing up the jagged basalt canyon walls!
    for lx, ly, eng in [(-3.0, 2.0, 680.0), (2.5, 6.5, 780.0), (-5.5, 11.5, 620.0), (6.5, 10.5, 580.0)]:
        ll = bpy.data.lights.new(f"LavaGlow_{lx}", type='POINT'); ll.energy = eng; ll.color = (1.0, 0.32, 0.04); ll.shadow_soft_size = 2.8
        lo = bpy.data.objects.new(f"LavaGlow_{lx}", ll); scene.collection.objects.link(lo); lo.location = (lx, ly, 1.65)

    # Massive Dramatic Half-Lit Jupiter (Great Red Spot oriented cleanly!) filling upper sky above jagged basalt ridge!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=110, radius=24.0, location=(4.5, 66.0, 16.5))
    jup = bpy.context.active_object; jup.rotation_euler = (math.radians(14), 0, math.radians(-26)); bpy.ops.object.shade_smooth()
    mj = bpy.data.materials.new("M_JupiterSky_V6"); mj.use_nodes = True; jnt = mj.node_tree; jbs = jnt.nodes.get("Principled BSDF")
    jbs.inputs["Roughness"].default_value = 0.85
    jti = jnt.nodes.new("ShaderNodeTexImage"); jti.image = bpy.data.images.load(f"{ASSETS}/jupiter_2k.jpg")
    jbc = jnt.nodes.new("ShaderNodeBrightContrast"); jbc.inputs["Bright"].default_value = -0.02; jbc.inputs["Contrast"].default_value = 0.18
    jnt.links.new(jti.outputs["Color"], jbc.inputs["Color"]); jnt.links.new(jbc.outputs["Color"], jbs.inputs["Base Color"]); jup.data.materials.append(mj)

    # Grazing side-elevated sunlight illuminating jagged sulfur-streaked basalt ridges + half-lit Jupiter terminator!
    aim_sun(scene, "Sun_Io", from_pos=(42.0, -8.0, 18.0), to_pos=(0.0, 14.0, 0.0), energy=8.4, angle_deg=0.53)
    target = bpy.data.objects.new("IoTarget", None); target.location = (1.0, 16.0, 4.6); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Io", (-2.2, -9.2, 4.2), (1.0, 16.0, 4.6), lens=34.0, dof_dist=18.0, fstop=5.6); track_to(cam, target)
    cam.location = (-2.2, -9.2, 4.2); cam.keyframe_insert("location", frame=1)
    cam.location = ( 1.8, -7.2, 3.6); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D4_cycles_io_volcanic_caldera", hero_frame=84, f_start=1, f_end=168, mode=mode)

print(f"=== RUNNING 10-FAMILY BLENDER CYCLES V6 GPU PIPELINE ({MODE}) ===")
if MODE == "stills_d4_only":
    build_D4_io_volcanic_caldera(MODE)
else:
    if MODE not in ("stills_v4_only", "stills_v6_only"):
        build_A1_moon_terminator(MODE)
        build_B1_nasa_lro_flyby(MODE)
        build_C1_europa_cutaway(MODE)
    if MODE != "stills_v6_only":
        build_A2_shackleton_real_dem(MODE)
    build_B2_jupiter_system(MODE)
    build_C2_lunar_base_surface(MODE)
    build_D1_earth_dipole_orbits(MODE)
    build_D2_interstellar_anomaly(MODE)
    build_D3_spacecraft_scale_lineup(MODE)
    build_D4_io_volcanic_caldera(MODE)
print(f"=== 10-FAMILY BLENDER CYCLES V6 ({MODE}) COMPLETE! ===")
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
