import os, sys, subprocess, re, json
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
MODE = sys.argv[1] if len(sys.argv) > 1 else "stills_v4_only"
WORK = "/content/blender_work"
ASSETS = f"{WORK}/assets"
BLENDER_BIN = "/content/blender-4.3.2-linux-x64/blender"
OUT_STILLS = "/content/drive/MyDrive/DizzyCosmos_Cycles_Out/stills"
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
from mathutils import Vector

ASSETS = "/content/blender_work/assets"
OUT_STILLS = "/content/drive/MyDrive/DizzyCosmos_Cycles_Out/stills"
OUT_VIDEOS = "/content/drive/MyDrive/DizzyCosmos_Cycles_Out/videos"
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

def import_normalized_glb(scene, filepath, target_extent, name_prefix, upgrade_pbr=True):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=filepath)
    new_objs = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new_objs if o.type == 'MESH']
    bpy.context.view_layer.update()

    if upgrade_pbr:
        m_kapton, m_solar, m_metal = build_aerospace_pbr_pack()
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
                if ("solar" in cname or "panel" in cname or (b > r + 0.04)):
                    m.data.materials[idx] = m_solar
                elif ("gold" in cname or "foil" in cname or "mli" in cname or "mirror" in cname or (r > b + 0.10 and g > b + 0.05)):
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
# V4 POLISH 1 (A2): REAL 20M/PX NASA SHACKLETON CRATER DEM - CENTER-FRAMED BOWL!
# ==============================================================================
def build_A2_shackleton_real_dem(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 64)
    scene.view_settings.exposure = 0.08
    terr, z_min, z_max = build_real_dem_mesh(scene, "SM_Real_NASA_Shackleton_DEM", f"{ASSETS}/shackleton_real_dem_400.npy", size=54.0, height_scale=7.4)

    mat = bpy.data.materials.new("M_RealDEM_Shackleton_V4"); mat.use_nodes = True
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

    # Delicate scientific LOLA cyan elevation lines ONLY inside the deep shadowed Shackleton pit!
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
    mult = nt.nodes.new("ShaderNodeMath"); mult.operation = 'MULTIPLY'; mult.inputs[1].default_value = 2.6; nt.links.new(sep.outputs["Z"], mult.inputs[0])
    frac = nt.nodes.new("ShaderNodeMath"); frac.operation = 'FRACT'; nt.links.new(mult.outputs["Value"], frac.inputs[0])
    subh = nt.nodes.new("ShaderNodeMath"); subh.operation = 'SUBTRACT'; subh.inputs[1].default_value = 0.5; nt.links.new(frac.outputs["Value"], subh.inputs[0])
    absd = nt.nodes.new("ShaderNodeMath"); absd.operation = 'ABSOLUTE'; nt.links.new(subh.outputs["Value"], absd.inputs[0])
    lmask = nt.nodes.new("ShaderNodeMapRange"); lmask.interpolation_type = 'SMOOTHSTEP'; lmask.inputs["From Min"].default_value = 0.483; lmask.inputs["From Max"].default_value = 0.496
    nt.links.new(absd.outputs["Value"], lmask.inputs["Value"])
    pit_mask = nt.nodes.new("ShaderNodeMapRange"); pit_mask.interpolation_type = 'SMOOTHSTEP'
    pit_mask.inputs["From Min"].default_value = z_min + (z_max - z_min) * 0.55
    pit_mask.inputs["From Max"].default_value = z_min + (z_max - z_min) * 0.10
    pit_mask.inputs["To Min"].default_value = 0.0; pit_mask.inputs["To Max"].default_value = 0.82
    nt.links.new(sep.outputs["Z"], pit_mask.inputs["Value"])
    emit = nt.nodes.new("ShaderNodeMath"); emit.operation = 'MULTIPLY'
    nt.links.new(lmask.outputs["Result"], emit.inputs[0]); nt.links.new(pit_mask.outputs["Result"], emit.inputs[1])
    bsdf.inputs["Emission Color"].default_value = (0.12, 0.72, 1.0, 1.0)
    nt.links.new(emit.outputs["Value"], bsdf.inputs["Emission Strength"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    terr.data.materials.append(mat)

    # Low-angle raking lunar sun casting long shadows across foreground terraces while keeping deep bowl pitch-black!
    aim_sun(scene, "Sun_SouthPole_Graze", from_pos=(-34.0, -10.0, 6.4), to_pos=(1.0, 3.0, -1.0), energy=8.6, angle_deg=0.53)

    target = bpy.data.objects.new("CraterTarget", None); scene.collection.objects.link(target)
    # High oblique cinema framing placing full circular crater pit dead-center in frame!
    cam = make_cam(scene, "Cam_Crater", (-3.5, -24.0, 16.5), (0.8, 3.2, -1.2), lens=36.0, dof_dist=27.0, fstop=6.3)
    track_to(cam, target)
    cam.location = (-5.0, -25.5, 17.5); cam.keyframe_insert("location", frame=1)
    cam.location = (-1.5, -16.5, 11.8); cam.keyframe_insert("location", frame=214); set_bezier(cam)
    target.location = (0.8, 3.2, -1.2); target.keyframe_insert("location", frame=1)
    target.location = (1.6, 5.2, -1.8); target.keyframe_insert("location", frame=214); set_bezier(target)
    render_shot(scene, "A2_cycles_shackleton_real_dem", hero_frame=105, f_start=1, f_end=214, mode=mode)

# ==============================================================================
# V4 POLISH 2 (B2): JUPITER + SEAMLESS 4K EUROPA + GANYMEDE (PURE BLACK NIGHT SIDE!)
# ==============================================================================
def build_B2_jupiter_system(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=380.0, strength=0.60)

    def planet(name, rad, loc, tex_path, rough=0.88, bump_path=None, bump_str=0.2):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=110, radius=rad, location=loc)
        ob = bpy.context.active_object; ob.name = name; bpy.ops.object.shade_smooth()
        m = bpy.data.materials.new("M_" + name); m.use_nodes = True
        nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Specular IOR Level"].default_value = 0.14 if name == "Europa" else 0.06
        ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(tex_path)
        nt.links.new(ti.outputs["Color"], bs.inputs["Base Color"])
        if bump_path:
            tb = nt.nodes.new("ShaderNodeTexImage"); ib = bpy.data.images.load(bump_path); ib.colorspace_settings.name = 'Non-Color'; tb.image = ib
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.02
            nt.links.new(tb.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        ob.data.materials.append(m)
        return ob

    jup = planet("Jupiter",  5.2, (-3.1,  5.2,  1.7), f"{ASSETS}/jupiter_2k.jpg",      rough=0.84)
    eur = planet("Europa",   1.38,( 2.25,-1.8, -0.15),f"{ASSETS}/europa_color_4k.jpg", rough=0.44, bump_path=f"{ASSETS}/europa_color_4k.jpg", bump_str=0.22)
    gan = planet("Ganymede", 1.12,(-2.45,-2.4, -0.75),f"{ASSETS}/lroc_color_8k.tif",   rough=0.94, bump_path=f"{ASSETS}/ldem_16_uint.tif",    bump_str=0.45)

    aim_sun(scene, "Sun_Jupiter", from_pos=(-15.0, -5.8, 2.5), to_pos=(0, 0, 0), energy=6.8, angle_deg=0.5)
    cam = make_cam(scene, "Cam_Jup", (0.0, -11.4, 0.12), (-0.1, 0.0, 0.1), lens=44.0)
    cam.location = (0.0, -11.4, 0.12); cam.keyframe_insert("location", frame=1)
    cam.location = (0.38, -9.8, 0.0);  cam.keyframe_insert("location", frame=168); set_bezier(cam)

    # Rotate Europa 180 deg away from UV seam (-65 deg) so ONLY dense criss-crossing ice lineae face camera!
    for ob, start_z, speed in [(jup, -15, 16), (eur, -65, 28), (gan, -40, 24)]:
        ob.rotation_euler = (0, 0, math.radians(start_z)); ob.keyframe_insert("rotation_euler", frame=1)
        ob.rotation_euler = (0, 0, math.radians(start_z + speed)); ob.keyframe_insert("rotation_euler", frame=168); set_bezier(ob)
    render_shot(scene, "B2_cycles_jupiter_moons", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# V4 MAJOR ARCHITECTURAL UPGRADE (C2): DUAL-MESH HEXAGONAL GLASS DOMES + INTERIOR FOLIAGE/GLOW + NAVY SOLAR TOWERS
# Modeled directly from 1080p master stills 07 & 08!
# ==============================================================================
def build_C2_lunar_base_surface(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=440.0, strength=0.38)
    random.seed(42)

    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy")
    ny, nx = dem.shape
    mesh = bpy.data.meshes.new("SM_LunarBaseGround")
    ground = bpy.data.objects.new("SM_LunarBaseGround", mesh); scene.collection.objects.link(ground)
    bm = bmesh.new(); size = 82.0; bmesh.ops.create_grid(bm, x_segments=220, y_segments=220, size=size * 0.5)
    half = size * 0.5
    for v in bm.verts:
        u = (v.co.x + half) / size; w = (v.co.y + half) / size
        ix = min(nx - 1, max(0, int(round(u * (nx - 1))))); iy = min(ny - 1, max(0, int(round(w * (ny - 1)))))
        d_pad = math.hypot(v.co.x - 1.0, v.co.y - 6.0)
        pad_blend = min(1.0, max(0.0, (d_pad - 7.5) / 8.0))
        v.co.z = (float(dem[iy, ix]) - 0.46) * 5.8 * pad_blend
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()

    # Pure cool charcoal lunar regolith with subtle Voronoi regolith tile variation
    mg = bpy.data.materials.new("M_Regolith_V4"); mg.use_nodes = True; nt = mg.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.96; bs.inputs["Specular IOR Level"].default_value = 0.05
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.4; n1.inputs["Detail"].default_value = 12.0; n1.inputs["Roughness"].default_value = 0.72
    n2 = nt.nodes.new("ShaderNodeTexVoronoi"); n2.inputs["Scale"].default_value = 3.2
    nt.links.new(gn.outputs["Position"], n1.inputs["Vector"]); nt.links.new(gn.outputs["Position"], n2.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = (0.085, 0.090, 0.098, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.20,  0.205, 0.215, 1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.28
    nt.links.new(n2.outputs["Distance"], mh.inputs[0]); nt.links.new(n1.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.68; bp.inputs["Distance"].default_value = 0.14
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    ground.data.materials.append(mg)

    def pbr_mat(name, col, met, rough, emit=0.0, trans=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1.0); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rough
        if trans > 0: b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = 1.48
        if emit > 0: b.inputs["Emission Color"].default_value = (*col, 1.0); b.inputs["Emission Strength"].default_value = emit
        return m

    m_hex_frame = pbr_mat("M_ChromeTitaniumHex", (0.24, 0.26, 0.30), 0.92, 0.22)
    m_glass     = pbr_mat("M_DomeGlass",         (0.76, 0.85, 0.94), 0.05, 0.06, trans=0.84)
    m_floor     = pbr_mat("M_HabitatDeck",       (0.66, 0.64, 0.60), 0.12, 0.65)
    m_foliage   = pbr_mat("M_HydroFoliage",      (0.24, 0.58, 0.14), 0.0,  0.72)
    m_warm_ring = pbr_mat("M_InteriorWarmRing",  (1.0,  0.78, 0.44), 0.0,  0.15, emit=6.0)
    m_gold      = pbr_mat("M_KaptonGold",        (0.86, 0.60, 0.12), 0.94, 0.24)
    m_aluminum  = pbr_mat("M_BrushedAlum",       (0.70, 0.72, 0.76), 0.90, 0.24)
    m_beacon    = pbr_mat("M_RedBeacon",         (1.0,  0.14, 0.08), 0.0,  0.10, emit=7.0)

    # FIXED Solar Cell Grid Shader (Generated coords so panels show crisp deep navy cells, NOT white mortar!)
    m_solar = bpy.data.materials.new("M_TowerSolar_V4"); m_solar.use_nodes = True
    st = m_solar.node_tree; sb = st.nodes.get("Principled BSDF")
    sb.inputs["Metallic"].default_value = 0.46; sb.inputs["Roughness"].default_value = 0.14
    sb.inputs["Coat Weight"].default_value = 0.7; sb.inputs["Coat Roughness"].default_value = 0.06
    sg = st.nodes.new("ShaderNodeTexCoord")
    mp = st.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 2.0)
    st.links.new(sg.outputs["Generated"], mp.inputs["Vector"])
    br = st.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Color1"].default_value = (0.012, 0.042, 0.14, 1.0)
    br.inputs["Color2"].default_value = (0.018, 0.058, 0.19, 1.0)
    br.inputs["Mortar"].default_value = (0.58,  0.65,  0.76, 1.0)
    br.inputs["Scale"].default_value = 8.0; br.inputs["Mortar Size"].default_value = 0.022
    st.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    st.links.new(br.outputs["Color"], sb.inputs["Base Color"])

    # 3 Luxury Dual-Mesh Hexagonal Honeycomb Glass Geodesic Domes (1080p stills 07 & 08 architecture!)
    for (dx, dy, rad) in [(-3.0, 5.5, 1.85), (1.9, 6.9, 2.45), (6.0, 4.7, 1.55)]:
        # Sintered foundation base ring sunk -0.25m into regolith
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=rad * 1.08, depth=0.55, location=(dx, dy, -0.14))
        bpy.context.active_object.data.materials.append(m_hex_frame)

        # Interior warm illuminated habitat deck + glowing ceiling ring + hydroponic greenery canopy visible through glass!
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=rad * 0.86, depth=0.14, location=(dx, dy, 0.18))
        bpy.context.active_object.data.materials.append(m_floor)
        bpy.ops.mesh.primitive_torus_add(major_radius=rad * 0.56, minor_radius=0.05, location=(dx, dy, rad * 0.36))
        bpy.context.active_object.data.materials.append(m_warm_ring)
        # Interior point light illuminating greenery & metallic ribs from inside!
        pl = bpy.data.lights.new(f"HabLight_{dx}", type='POINT'); pl.energy = 110.0 * rad; pl.color = (1.0, 0.84, 0.58); pl.shadow_soft_size = 0.6
        plo = bpy.data.objects.new(f"HabLight_{dx}", pl); scene.collection.objects.link(plo); plo.location = (dx, dy, rad * 0.42)
        # Hydroponic green plant clusters inside dome
        for k in range(5):
            ang = k * 1.25 + dx
            gx = dx + math.cos(ang) * rad * 0.38; gy = dy + math.sin(ang) * rad * 0.38
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rad * 0.19, location=(gx, gy, 0.32 + rad * 0.14))
            tr = bpy.context.active_object; tr.scale = (1.1, 0.9, 1.25); tr.data.materials.append(m_foliage)

        # Inner curved pressurized glass dome shell
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rad * 0.985, location=(dx, dy, 0.04))
        glass_dome = bpy.context.active_object; glass_dome.scale = (1.0, 1.0, 0.68); bpy.ops.object.shade_smooth()
        glass_dome.data.materials.append(m_glass)

        # Outer Dual-Mesh HEXAGONAL Honeycomb Titanium Exo-Frame (Geometry Nodes DualMesh -> Wireframe!)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rad, location=(dx, dy, 0.04))
        hex_frame = bpy.context.active_object; hex_frame.name = f"HexFrame_{dx}"; hex_frame.scale = (1.0, 1.0, 0.68)
        add_dual_hex_modifier(hex_frame)
        wf = hex_frame.modifiers.new("HexRibs", 'WIREFRAME'); wf.thickness = 0.042; wf.use_even_offset = True
        hex_frame.data.materials.append(m_hex_frame)

        # Apex comms mast + beacon
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.028, depth=0.78, location=(dx, dy, rad*0.68 + 0.38))
        bpy.context.active_object.data.materials.append(m_aluminum)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.05, location=(dx, dy, rad*0.68 + 0.78))
        bpy.context.active_object.data.materials.append(m_beacon)

    # Pressurized corridor + Gold Kapton airlock collar between Domes 1 & 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.44, depth=4.7, location=(-0.55, 6.2, 0.56), rotation=(math.radians(90), 0, math.radians(-73)))
    bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_aluminum)
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.52, depth=0.88, location=(-0.55, 6.2, 0.56), rotation=(math.radians(90), 0, math.radians(-73)))
    bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_gold)

    # Grounded South Pole Vertical Solar Towers (Deep Navy Cell Grid + Silver Truss Frame!)
    for (sx, sy) in [(-6.2, 9.2), (-4.5, 10.6), (8.2, 8.8), (9.8, 7.6)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.42, depth=0.45, location=(sx, sy, 0.02))
        bpy.context.active_object.data.materials.append(m_hex_frame)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.065, depth=4.8, location=(sx, sy, 2.3))
        bpy.context.active_object.data.materials.append(m_aluminum)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, sy, 3.65))
        pan = bpy.context.active_object; pan.scale = (1.35, 0.05, 2.25); pan.rotation_euler = (0, 0, math.radians(-34))
        pan.data.materials.append(m_solar)

    # Scattered realistic angular lunar boulders seated cleanly into regolith
    for _ in range(22):
        rx = random.uniform(-6.5, 8.5); ry = random.uniform(-2.0, 4.2)
        if math.hypot(rx + 3.0, ry - 5.5) < 2.6 or math.hypot(rx - 1.9, ry - 6.9) < 3.2: continue
        rr = random.uniform(0.08, 0.28)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rr, location=(rx, ry, rr * 0.40))
        rock = bpy.context.active_object
        rock.scale = (random.uniform(0.7, 1.4), random.uniform(0.7, 1.4), random.uniform(0.45, 0.85))
        rock.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
        rock.data.materials.append(mg)

    # Blue Marble Earth cleanly inside upper sky (not clipped by top edge!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=2.3, location=(8.5, 42.0, 8.6))
    earth = bpy.context.active_object; bpy.ops.object.shade_smooth()
    me = bpy.data.materials.new("M_EarthSky_V4"); me.use_nodes = True; et = me.node_tree; bse = et.nodes.get("Principled BSDF")
    bse.inputs["Roughness"].default_value = 0.65
    tie = et.nodes.new("ShaderNodeTexImage"); tie.image = bpy.data.images.load(f"{ASSETS}/earth_2k.jpg")
    et.links.new(tie.outputs["Color"], bse.inputs["Base Color"]); earth.data.materials.append(me)

    aim_sun(scene, "Sun_Base", from_pos=(-26.0, -9.0, 5.8), to_pos=(1.0, 6.2, 0.5), energy=8.2, angle_deg=0.53)
    target = bpy.data.objects.new("BaseTarget", None); target.location = (1.4, 6.0, 1.45); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Base", (-1.8, -6.2, 2.7), (1.4, 6.0, 1.45), lens=34.0, dof_dist=13.0, fstop=5.0); track_to(cam, target)
    cam.location = (-1.8, -6.2, 2.7); cam.keyframe_insert("location", frame=1)
    cam.location = (2.4,  -8.2, 4.1); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "C2_cycles_lunar_base_surface", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# NEW 3D FAMILY D1 (3D-07): CURVED BLUE EARTH + CLOUDS + NIGHT CITY LIGHTS + RAYLEIGH LIMB + MAGNETIC DIPOLE & SATELLITES
# ==============================================================================
def build_D1_earth_dipole_orbits(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=420.0, strength=0.60)
    sun_vec = Vector((-14.0, -4.5, 3.0)).normalized()

    # Earth surface sphere with specular ocean mask + Cycles night-side city lights!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=120, radius=3.0, location=(0, 0, 0))
    earth = bpy.context.active_object; earth.name = "SM_Earth_Surface"; bpy.ops.object.shade_smooth()
    me = bpy.data.materials.new("M_Earth_V4"); me.use_nodes = True; nt = me.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    ti_col = nt.nodes.new("ShaderNodeTexImage"); ti_col.image = bpy.data.images.load(f"{ASSETS}/earth_2k.jpg")
    ti_spc = nt.nodes.new("ShaderNodeTexImage"); ispc = bpy.data.images.load(f"{ASSETS}/earth_spec_2k.jpg"); ispc.colorspace_settings.name = 'Non-Color'; ti_spc.image = ispc
    ti_lit = nt.nodes.new("ShaderNodeTexImage"); ti_lit.image = bpy.data.images.load(f"{ASSETS}/earth_lights_2k.png")
    nt.links.new(ti_col.outputs["Color"], bs.inputs["Base Color"])
    # Invert ocean specular map into roughness (oceans glossy 0.22, land matte 0.85!)
    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.inputs["From Min"].default_value = 0.0; rmap.inputs["From Max"].default_value = 1.0
    rmap.inputs["To Min"].default_value = 0.86; rmap.inputs["To Max"].default_value = 0.22
    nt.links.new(ti_spc.outputs["Color"], rmap.inputs["Value"]); nt.links.new(rmap.outputs["Result"], bs.inputs["Roughness"])
    # Night-side mask via world normal dot sun_vec
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = tuple(sun_vec)
    nt.links.new(gn.outputs["Normal"], dot.inputs[0])
    nmask = nt.nodes.new("ShaderNodeMapRange"); nmask.interpolation_type = 'SMOOTHSTEP'
    nmask.inputs["From Min"].default_value = -0.15; nmask.inputs["From Max"].default_value = 0.08
    nmask.inputs["To Min"].default_value = 2.8;    nmask.inputs["To Max"].default_value = 0.0
    nt.links.new(dot.outputs["Value"], nmask.inputs["Value"])
    nt.links.new(ti_lit.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(nmask.outputs["Result"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); earth.data.materials.append(me)

    # Raised Earth Volumetric-feel Cloud Shell
    bpy.ops.mesh.primitive_uv_sphere_add(segments=140, ring_count=96, radius=3.035, location=(0, 0, 0))
    clouds = bpy.context.active_object; clouds.name = "SM_Earth_Clouds"; bpy.ops.object.shade_smooth()
    mc = bpy.data.materials.new("M_Earth_Clouds"); mc.use_nodes = True; cnt = mc.node_tree; cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial"); cbs = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cbs.inputs["Base Color"].default_value = (0.96, 0.98, 1.0, 1.0); cbs.inputs["Roughness"].default_value = 0.92
    tic = cnt.nodes.new("ShaderNodeTexImage"); tic.image = bpy.data.images.load(f"{ASSETS}/earth_clouds_1k.png")
    cnt.links.new(tic.outputs["Alpha"], cbs.inputs["Alpha"])
    cnt.links.new(cbs.outputs["BSDF"], cout.inputs["Surface"]); clouds.data.materials.append(mc)

    # Subtle Rayleigh Sapphire Atmosphere Rim Shell (transparent interior, crisp blue Fresnel rim!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=120, ring_count=80, radius=3.14, location=(0, 0, 0))
    atmo = bpy.context.active_object; atmo.name = "SM_Earth_Atmo"; bpy.ops.object.shade_smooth()
    ma = bpy.data.materials.new("M_Rayleigh_Atmo"); ma.use_nodes = True; ant = ma.node_tree; ant.nodes.clear()
    aout = ant.nodes.new("ShaderNodeOutputMaterial")
    atr = ant.nodes.new("ShaderNodeBsdfTransparent")
    aem = ant.nodes.new("ShaderNodeEmission"); aem.inputs["Color"].default_value = (0.18, 0.56, 1.0, 1.0); aem.inputs["Strength"].default_value = 3.2
    amix = ant.nodes.new("ShaderNodeMixShader")
    lw = ant.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.30
    acr = ant.nodes.new("ShaderNodeValToRGB")
    acr.color_ramp.elements[0].position = 0.45; acr.color_ramp.elements[0].color = (0,0,0,1)
    acr.color_ramp.elements[1].position = 0.98; acr.color_ramp.elements[1].color = (0.85,0.85,0.85,1)
    # Mask atmosphere rim gently toward sunlit side too so dark rim is subtle
    agn = ant.nodes.new("ShaderNodeNewGeometry")
    adot = ant.nodes.new("ShaderNodeVectorMath"); adot.operation = 'DOT_PRODUCT'; adot.inputs[1].default_value = tuple(sun_vec)
    ant.links.new(agn.outputs["Normal"], adot.inputs[0])
    aday = ant.nodes.new("ShaderNodeMapRange"); aday.inputs["From Min"].default_value = -0.35; aday.inputs["From Max"].default_value = 0.35; aday.inputs["To Min"].default_value = 0.14; aday.inputs["To Max"].default_value = 1.0
    ant.links.new(adot.outputs["Value"], aday.inputs["Value"])
    amul = ant.nodes.new("ShaderNodeMath"); amul.operation = 'MULTIPLY'
    ant.links.new(lw.outputs["Facing"], acr.inputs["Fac"])
    ant.links.new(acr.outputs["Color"], amul.inputs[0]); ant.links.new(aday.outputs["Result"], amul.inputs[1])
    ant.links.new(amul.outputs["Value"], amix.inputs["Fac"]); ant.links.new(atr.outputs["BSDF"], amix.inputs[1]); ant.links.new(aem.outputs["Emission"], amix.inputs[2])
    ant.links.new(amix.outputs["Shader"], aout.inputs["Surface"]); atmo.data.materials.append(ma)

    # 12 Luminous Magnetic Dipole Field Lines (Exact #11 Nuked Space 02:44 benchmark!)
    m_dip = bpy.data.materials.new("M_DipoleLines"); m_dip.use_nodes = True; dnt = m_dip.node_tree; dbs = dnt.nodes.get("Principled BSDF")
    dbs.inputs["Base Color"].default_value = (0.12, 0.72, 1.0, 1.0)
    dbs.inputs["Emission Color"].default_value = (0.28, 0.54, 1.0, 1.0); dbs.inputs["Emission Strength"].default_value = 4.2
    for i in range(12):
        az = math.radians(i * 30.0)
        R_eq = 5.4 if (i % 2 == 0) else 6.8
        cd = bpy.data.curves.new(f"Dipole_{i}", type='CURVE'); cd.dimensions = '3D'; cd.bevel_depth = 0.016
        sp = cd.splines.new('POLY')
        pts = 48
        sp.points.add(pts - 1)
        for j in range(pts):
            lat = -math.radians(72) + (math.radians(144) * j / (pts - 1))
            r = R_eq * (math.cos(lat) ** 2)
            r = max(r, 2.95)
            x = r * math.cos(lat) * math.cos(az)
            y = r * math.cos(lat) * math.sin(az)
            z = r * math.sin(lat)
            sp.points[j].co = (x, y, z, 1.0)
        co = bpy.data.objects.new(f"Dipole_{i}", cd); scene.collection.objects.link(co); co.data.materials.append(m_dip)

    # 3 Orbiting Satellite Shells along LEO Ring
    _, m_sol, m_met = build_aerospace_pbr_pack()
    for k, ang in enumerate([-0.6, 0.25, 1.15]):
        sx, sy, sz = 3.85 * math.cos(ang), -3.85 * math.sin(ang) - 0.5, 1.25 - k * 0.7
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, sy, sz))
        sat = bpy.context.active_object; sat.scale = (0.42, 0.06, 0.14); sat.rotation_euler = (0.2, 0.3, ang); sat.data.materials.append(m_sol)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, sy, sz))
        bus = bpy.context.active_object; bus.scale = (0.10, 0.10, 0.10); bus.data.materials.append(m_met)

    aim_sun(scene, "Sun_Earth", from_pos=(-14.0, -4.5, 3.0), to_pos=(0, 0, 0), energy=6.8, angle_deg=0.53)
    cam = make_cam(scene, "Cam_Earth", (0.8, -11.8, 2.2), (0.0, 0.0, 0.0), lens=42.0)
    cam.location = (0.8, -11.8, 2.2); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.8, -10.2, 1.6); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    earth.rotation_euler = (0, 0, math.radians(-115)); earth.keyframe_insert("rotation_euler", frame=1)
    earth.rotation_euler = (0, 0, math.radians(-85));  earth.keyframe_insert("rotation_euler", frame=168); set_bezier(earth)
    clouds.rotation_euler = (0, 0, math.radians(-112)); clouds.keyframe_insert("rotation_euler", frame=1)
    clouds.rotation_euler = (0, 0, math.radians(-78));  clouds.keyframe_insert("rotation_euler", frame=168); set_bezier(clouds)
    render_shot(scene, "D1_cycles_earth_dipole_orbits", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# NEW 3D FAMILY D2 (3D-08): INTERSTELLAR ANOMALY (3I/ATLAS ELONGATED MONOLITH + CYAN OUTGASSING JET + EARTH HORIZON)
# Exact match to Top-12 outlier thumbnail & #06 / #12 6.4M hero cinema!
# ==============================================================================
def build_D2_interstellar_anomaly(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=420.0, strength=0.68)

    # Sculpted Craggy Elongated Interstellar Rock (3I/ATLAS / Oumuamua knife-edge geometry!)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0, location=(0, 0, 0.45))
    rock = bpy.context.active_object; rock.name = "SM_Interstellar_3I_Atlas"
    bm = bmesh.new(); bm.from_mesh(rock.data)
    for v in bm.verts:
        x, y, z = v.co.x * 3.1, v.co.y * 0.78, v.co.z * 0.56
        # Multi-frequency geological crags & impact facets
        d1 = 0.22 * math.sin(x * 2.1 + y * 3.4) * math.cos(z * 4.2)
        d2 = 0.14 * math.sin(x * 5.7 - z * 6.1) + 0.08 * math.cos(y * 8.3 + x * 4.9)
        d3 = -0.18 * math.exp(-((x - 0.8)**2 + (z - 0.2)**2) * 3.5)  # impact hollow
        v.co = Vector((x + d1*0.4, y + (d1 + d2)*0.45, z + (d1 + d2 + d3)*0.48))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(rock.data); bm.free()
    bpy.ops.object.shade_smooth()

    mr = bpy.data.materials.new("M_InterstellarRock"); mr.use_nodes = True; nt = mr.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.90; bs.inputs["Specular IOR Level"].default_value = 0.14
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 3.6; n1.inputs["Detail"].default_value = 12.0; n1.inputs["Roughness"].default_value = 0.72
    v1 = nt.nodes.new("ShaderNodeTexVoronoi"); v1.inputs["Scale"].default_value = 6.5
    nt.links.new(gn.outputs["Position"], n1.inputs["Vector"]); nt.links.new(gn.outputs["Position"], v1.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.24; cr.color_ramp.elements[0].color = (0.045, 0.036, 0.034, 1.0)
    cr.color_ramp.elements[1].position = 0.80; cr.color_ramp.elements[1].color = (0.24,  0.17,  0.14,  1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.35
    nt.links.new(v1.outputs["Distance"], mh.inputs[0]); nt.links.new(n1.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.85; bp.inputs["Distance"].default_value = 0.12
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    rock.data.materials.append(mr)

    # Volumetric Cyan CO2 Sublimation Outgassing Plume streaming from sunlit ridge!
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.08, radius2=1.45, depth=4.6, location=(2.6, 0.3, 1.1), rotation=(math.radians(-18), math.radians(74), math.radians(12)))
    plume = bpy.context.active_object; plume.name = "FX_SublimationPlume"; bpy.ops.object.shade_smooth()
    mp = bpy.data.materials.new("M_CyanPlume"); mp.use_nodes = True; pnt = mp.node_tree; pnt.nodes.clear()
    pout = pnt.nodes.new("ShaderNodeOutputMaterial")
    pvol = pnt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.22, 0.86, 1.0, 1.0)
    pvol.inputs["Emission Color"].default_value = (0.16, 0.78, 1.0, 1.0)
    pvol.inputs["Emission Strength"].default_value = 0.65
    pvol.inputs["Density"].default_value = 0.28
    pgn = pnt.nodes.new("ShaderNodeTexCoord")
    pns = pnt.nodes.new("ShaderNodeTexNoise"); pns.inputs["Scale"].default_value = 4.5; pns.inputs["Detail"].default_value = 8.0
    pnt.links.new(pgn.outputs["Object"], pns.inputs["Vector"])
    pgr = pnt.nodes.new("ShaderNodeValToRGB")
    pgr.color_ramp.elements[0].position = 0.38; pgr.color_ramp.elements[0].color = (0,0,0,1)
    pgr.color_ramp.elements[1].position = 0.78; pgr.color_ramp.elements[1].color = (0.45,0.45,0.45,1)
    pnt.links.new(pns.outputs["Fac"], pgr.inputs["Fac"])
    pnt.links.new(pgr.outputs["Color"], pvol.inputs["Density"])
    pnt.links.new(pvol.outputs["Volume"], pout.inputs["Volume"]); plume.data.materials.append(mp)

    # Distant Blue Curved Earth Horizon Glowing Across Lower Frame (matching 3I/ATLAS 6.4M hero framing!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=140, ring_count=96, radius=14.5, location=(0.0, 10.5, -16.2))
    eh = bpy.context.active_object; bpy.ops.object.shade_smooth()
    meh = bpy.data.materials.new("M_EarthHorizon"); meh.use_nodes = True; ent = meh.node_tree; ebs = ent.nodes.get("Principled BSDF")
    ebs.inputs["Roughness"].default_value = 0.65
    eti = ent.nodes.new("ShaderNodeTexImage"); eti.image = bpy.data.images.load(f"{ASSETS}/earth_2k.jpg")
    ent.links.new(eti.outputs["Color"], ebs.inputs["Base Color"])
    lw = ent.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.32
    ecr = ent.nodes.new("ShaderNodeValToRGB")
    ecr.color_ramp.elements[0].position = 0.55; ecr.color_ramp.elements[0].color = (0,0,0,1)
    ecr.color_ramp.elements[1].position = 0.96; ecr.color_ramp.elements[1].color = (0.28, 0.72, 1.0, 1)
    ent.links.new(lw.outputs["Facing"], ecr.inputs["Fac"]); ent.links.new(ecr.outputs["Color"], ebs.inputs["Emission Color"])
    ebs.inputs["Emission Strength"].default_value = 1.4; eh.data.materials.append(meh)

    # Harsh solar top-back-left rim light carving dramatic knife-edge silhouette!
    aim_sun(scene, "Sun_Rim", from_pos=(-9.0, 4.5, 9.5), to_pos=(0, 0, 0), energy=8.5, angle_deg=0.53)
    # Soft blue Earthshine bounce from below
    eb = bpy.data.lights.new("Earth_Bounce", type='AREA'); eb.energy = 60.0; eb.size = 10.0; eb.color = (0.38, 0.68, 1.0)
    ebo = bpy.data.objects.new("Earth_Bounce", eb); scene.collection.objects.link(ebo); ebo.location = (0, -1.0, -3.5)
    ebo.rotation_euler = (Vector((0,0,0.4)) - ebo.location).to_track_quat('-Z', 'Y').to_euler()

    cam = make_cam(scene, "Cam_Anomaly", (0.2, -7.8, 0.7), (0.2, 0.0, 0.15), lens=45.0)
    rock.rotation_euler = (math.radians(8), math.radians(-10), math.radians(-12)); rock.keyframe_insert("rotation_euler", frame=1)
    rock.rotation_euler = (math.radians(16), math.radians(6),  math.radians(18));  rock.keyframe_insert("rotation_euler", frame=168); set_bezier(rock)
    cam.location = (0.2, -7.8, 0.7); cam.keyframe_insert("location", frame=1)
    cam.location = (-0.4, -6.5, 0.5); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D2_cycles_interstellar_anomaly", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# NEW 3D FAMILY D3 (3D-09): ORTHOGRAPHIC 3D SPACECRAFT SCALE LINEUP ON PURE BLACK VOID (1080p Still 10!)
# Official NASA Voyager + LRO + JWST .glbs arranged in sleek angled formation with crisp studio aerospace rim light!
# ==============================================================================
def build_D3_spacecraft_scale_lineup(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)

    voy = import_normalized_glb(scene, f"{ASSETS}/voyager.glb", 2.0, "Voyager", upgrade_pbr=True)
    lro = import_normalized_glb(scene, f"{ASSETS}/nasa_lro.glb", 2.6, "LRO", upgrade_pbr=True)
    jwst = import_normalized_glb(scene, f"{ASSETS}/jwst.glb", 5.2, "JWST", upgrade_pbr=True)

    voy.location = (-3.6,  2.6,  0.0); voy.rotation_euler = (math.radians(12), math.radians(-8),  math.radians(32))
    lro.location = (-0.6,  0.2,  0.0); lro.rotation_euler = (math.radians(18), math.radians(-10), math.radians(32))
    jwst.location= ( 2.5, -2.5,  0.0); jwst.rotation_euler= (math.radians(10), math.radians(-6),  math.radians(32))

    # Crisp 3-point aerospace studio lighting (matching 1080p still 10 black-void specular elegance!)
    aim_sun(scene, "Key_Studio", from_pos=(-10.0, -8.0, 12.0), to_pos=(0, 0, 0), energy=4.8, angle_deg=2.0)
    rm = bpy.data.lights.new("Rim_Back", type='AREA'); rm.energy = 260.0; rm.size = 9.0; rm.color = (0.76, 0.88, 1.0)
    rmo = bpy.data.objects.new("Rim_Back", rm); scene.collection.objects.link(rmo); rmo.location = (6.0, 9.0, 6.5)
    rmo.rotation_euler = (Vector((0,0,0)) - rmo.location).to_track_quat('-Z', 'Y').to_euler()
    fl = bpy.data.lights.new("Fill_Soft", type='AREA'); fl.energy = 75.0; fl.size = 10.0; fl.color = (0.90, 0.94, 1.0)
    flo = bpy.data.objects.new("Fill_Soft", fl); scene.collection.objects.link(flo); flo.location = (-7.0, -6.0, 2.0)
    flo.rotation_euler = (Vector((0,0,0)) - flo.location).to_track_quat('-Z', 'Y').to_euler()

    # Angled Orthographic Camera (zero perspective distortion - crisp technical scale lineup!)
    cam = make_cam(scene, "Cam_Scale", (-0.2, -12.0, 10.8), (0.0, -0.2, 0.0), ortho_scale=12.4)
    cam.location = (-0.8, -12.0, 10.8); cam.keyframe_insert("location", frame=1)
    cam.location = ( 0.6, -12.0, 10.8); cam.keyframe_insert("location", frame=168); set_bezier(cam)
    render_shot(scene, "D3_cycles_spacecraft_scale_lineup", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# NEW 3D FAMILY D4 (3D-10): EXTREME VOLCANIC SURFACE - IO LAVA CALDERA & LOOMING JUPITER HORIZON (#07 Io 02:16!)
# ==============================================================================
def build_D4_io_volcanic_caldera(mode):
    scene = setup_cycles_gpu(samples=128 if mode != "videos" else 56)
    add_starfield_world(scene, density=420.0, strength=0.55)

    # Displaced Volcanic Caldera Terrain (flat molten lake floor + jagged craggy outer sulfur cliffs!)
    mesh = bpy.data.meshes.new("SM_IoCaldera"); terr = bpy.data.objects.new("SM_IoCaldera", mesh); scene.collection.objects.link(terr)
    bm = bmesh.new(); size = 68.0; bmesh.ops.create_grid(bm, x_segments=220, y_segments=220, size=size * 0.5)
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y - 6.0)
        rim = max(0.0, (r - 8.5) / 10.0)
        crags = (
            1.6 * math.sin(v.co.x * 0.28 + v.co.y * 0.22)
            + 0.85 * math.cos(v.co.x * 0.65 - v.co.y * 0.58)
            + 0.35 * math.sin(v.co.x * 1.9 + v.co.y * 1.7)
        )
        v.co.z = (rim ** 1.35) * (2.6 + crags * 0.9) + (0.06 * math.sin(v.co.x * 2.5) * math.cos(v.co.y * 2.5))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons)); mesh.update()

    # Sulfurous Basalt Rock + Glowing Molten Voronoi Lava Fissures ONLY on Low Caldera Floor (z < 0.38)!
    mi = bpy.data.materials.new("M_IoCalderaLava"); mi.use_nodes = True; nt = mi.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.90; bs.inputs["Specular IOR Level"].default_value = 0.12
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gn.outputs["Position"], sep.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.65; ns.inputs["Detail"].default_value = 12.0; ns.inputs["Roughness"].default_value = 0.72
    nt.links.new(gn.outputs["Position"], ns.inputs["Vector"])
    # Sulfur-ochre dark volcanic basalt albedo
    alb = nt.nodes.new("ShaderNodeValToRGB")
    alb.color_ramp.elements[0].position = 0.25; alb.color_ramp.elements[0].color = (0.04, 0.032, 0.024, 1.0)
    alb.color_ramp.elements[1].position = 0.78; alb.color_ramp.elements[1].color = (0.34, 0.27,  0.09,  1.0)
    nt.links.new(ns.outputs["Fac"], alb.inputs["Fac"]); nt.links.new(alb.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.80; bp.inputs["Distance"].default_value = 0.18
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # Voronoi DISTANCE_TO_EDGE glowing lava veins inside the caldera floor!
    ve = nt.nodes.new("ShaderNodeTexVoronoi"); ve.feature = 'DISTANCE_TO_EDGE'; ve.inputs["Scale"].default_value = 0.55
    nt.links.new(gn.outputs["Position"], ve.inputs["Vector"])
    crack = nt.nodes.new("ShaderNodeValToRGB")
    crack.color_ramp.elements[0].position = 0.0;   crack.color_ramp.elements[0].color = (1.0, 0.85, 0.25, 1.0)
    crack.color_ramp.elements[1].position = 0.085; crack.color_ramp.elements[1].color = (0.0, 0.0,  0.0,  1.0)
    e_mid = crack.color_ramp.elements.new(0.032);  e_mid.color = (1.0, 0.24, 0.02, 1.0)
    nt.links.new(ve.outputs["Distance"], crack.inputs["Fac"])

    floor_mask = nt.nodes.new("ShaderNodeMapRange"); floor_mask.interpolation_type = 'SMOOTHSTEP'
    floor_mask.inputs["From Min"].default_value = 0.52; floor_mask.inputs["From Max"].default_value = 0.14
    floor_mask.inputs["To Min"].default_value = 0.0;    floor_mask.inputs["To Max"].default_value = 18.0
    nt.links.new(sep.outputs["Z"], floor_mask.inputs["Value"])
    nt.links.new(crack.outputs["Color"], bs.inputs["Emission Color"])
    nt.links.new(floor_mask.outputs["Result"], bs.inputs["Emission Strength"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); terr.data.materials.append(mi)

    # Massive Banded Jupiter Looming Across the Horizon!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=140, ring_count=96, radius=24.0, location=(10.0, 62.0, 12.0))
    jup = bpy.context.active_object; bpy.ops.object.shade_smooth()
    mj = bpy.data.materials.new("M_JupiterSky"); mj.use_nodes = True; jnt = mj.node_tree; jbs = jnt.nodes.get("Principled BSDF")
    jbs.inputs["Roughness"].default_value = 0.85
    jti = jnt.nodes.new("ShaderNodeTexImage"); jti.image = bpy.data.images.load(f"{ASSETS}/jupiter_2k.jpg")
    jnt.links.new(jti.outputs["Color"], jbs.inputs["Base Color"]); jup.data.materials.append(mj)

    # Grazing cold solar light illuminating Jupiter + rocky caldera rim while lava GI lights the dark pit!
    aim_sun(scene, "Sun_Io", from_pos=(-36.0, -14.0, 10.0), to_pos=(0.0, 10.0, 0.0), energy=6.2, angle_deg=0.53)
    target = bpy.data.objects.new("IoTarget", None); target.location = (1.0, 14.0, 3.6); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Io", (-4.5, -13.5, 4.2), (1.0, 14.0, 3.6), lens=32.0, dof_dist=18.0, fstop=5.6); track_to(cam, target)
    cam.location = (-4.5, -13.5, 4.2); cam.keyframe_insert("location", frame=1)
    cam.location = ( 1.8, -11.2, 3.4); cam.keyframe_insert("location", frame=168); set_bezier(cam)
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
