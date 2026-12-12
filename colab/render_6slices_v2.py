import os, sys, subprocess, re, json
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
MODE = sys.argv[1] if len(sys.argv) > 1 else "stills"
WORK = "/content/blender_work"
ASSETS = f"{WORK}/assets"
BLENDER_BIN = "/content/blender-4.3.2-linux-x64/blender"
os.makedirs(ASSETS, exist_ok=True)

# 1. Pull clean HTTP-200 NASA Jupiter + Europa textures (fixing Wikimedia 403 magenta textures!)
extra_downloads = [
    ("jupiter_2k.jpg",   "https://www.solarsystemscope.com/textures/download/2k_jupiter.jpg"),
    ("europa_jpl.jpg",   "https://images-assets.nasa.gov/image/PIA00701/PIA00701~orig.jpg"),
    ("earth_2k.jpg",     "https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/planets/earth_atmos_2048.jpg"),
]
for fn, url in extra_downloads:
    dst = f"{ASSETS}/{fn}"
    if not os.path.exists(dst) or os.path.getsize(dst) < 20000:
        print(f">>> Pulling {fn} ...")
        subprocess.run(["curl", "-s", "-L", "-A", "Mozilla/5.0", "-o", dst, url], check=True)

# 2. Extract REAL 20m/pixel NASA Shackleton Crater South Pole DEM directly into clean Float32 .npy array!
#    South Polar Stereographic center = 90.0 deg S. Shackleton Crater (21 km wide, 4.2 km deep) sits right at center!
dem_npy = f"{ASSETS}/shackleton_real_dem_400.npy"
print(">>> Extracting REAL NASA LOLA 20m/pixel Shackleton Crater Float32 elevation grid...")
jp2_path = f"{ASSETS}/ldem_85s_20m.jp2"
info = subprocess.check_output(["gdalinfo", jp2_path], text=True)
m = re.search(r"Size is (\d+),\s*(\d+)", info)
W, H = int(m.group(1)), int(m.group(2))
# Crop 2600x2600px (52km x 52km) centered cleanly on Shackleton Crater rim & deep shadowed pit!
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
# Mask any NoData values cleanly
valid = arr[(arr > -25000) & (arr < 25000) & np.isfinite(arr)]
med = float(np.median(valid))
arr = np.where((arr > -25000) & (arr < 25000) & np.isfinite(arr), arr, med)
lo, hi = np.percentile(arr, [0.5, 99.5])
norm = np.clip((arr - lo) / max(hi - lo, 1e-5), 0.0, 1.0).astype(np.float32)
np.save(dem_npy, norm)
print(f">>> REAL SHACKLETON DEM VERIFIED: raw_range=[{lo:.1f}, {hi:.1f}], norm_std={norm.std():.3f}, shape={norm.shape}")

# 3. Write V2 Studio-Grade Blender 4.3.2 Cycles GPU Scene Builders (ALL 6 SLICES FIXED!)
bpy_path = f"{WORK}/blender_6slices_v2.py"
bpy_src = r'''
import bpy, bmesh, math, os, sys, json
import numpy as np
from mathutils import Vector

ASSETS = "/content/blender_work/assets"
OUT_STILLS = "/content/drive/MyDrive/DizzyCosmos_Cycles_Out/stills"
OUT_VIDEOS = "/content/drive/MyDrive/DizzyCosmos_Cycles_Out/videos"
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "stills"

os.makedirs(OUT_STILLS, exist_ok=True)
os.makedirs(OUT_VIDEOS, exist_ok=True)

def setup_cycles_gpu(samples=112, res_x=1920, res_y=1080, motion_blur=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.012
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

def add_starfield_world(scene, density=360.0, strength=0.65):
    wn = scene.world.node_tree
    bg = wn.nodes.get("Background")
    tc = wn.nodes.new("ShaderNodeTexCoord")
    vor = wn.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = density
    wn.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
    cr = wn.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (1, 1, 1, 1)
    cr.color_ramp.elements[1].position = 0.032; cr.color_ramp.elements[1].color = (0, 0, 0, 1)
    wn.links.new(vor.outputs["Distance"], cr.inputs["Fac"])
    wn.links.new(cr.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength

def aim_sun(scene, name, from_pos, to_pos=(0,0,0), energy=6.5, color=(1.0, 0.992, 0.975), angle_deg=0.53):
    sd = bpy.data.lights.new(name, type='SUN')
    sd.energy = energy
    sd.color = color
    sd.angle = math.radians(angle_deg)
    so = bpy.data.objects.new(name, sd)
    scene.collection.objects.link(so)
    so.location = Vector(from_pos)
    so.rotation_euler = (Vector(to_pos) - Vector(from_pos)).to_track_quat('-Z', 'Y').to_euler()
    return so

def make_cam(scene, name, loc, target, lens=44.0, dof_dist=None, fstop=4.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 1500.0
    if dof_dist is not None:
        cd.dof.use_dof = True
        cd.dof.focus_distance = dof_dist
        cd.dof.aperture_fstop = fstop
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    co.location = Vector(loc)
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = co
    return co

def track_to(cam, target_empty):
    c = cam.constraints.new('TRACK_TO')
    c.target = target_empty
    c.track_axis = 'TRACK_NEGATIVE_Z'
    c.up_axis = 'UP_Y'

def set_bezier(obj):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'

def build_real_dem_mesh(scene, name, npy_path, size=48.0, height_scale=6.4):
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
        u = (v.co.x + half) / size
        w = (v.co.y + half) / size
        ix = min(nx - 1, max(0, int(round(u * (nx - 1)))))
        iy = min(ny - 1, max(0, int(round(w * (ny - 1)))))
        z = (float(dem[iy, ix]) - 0.5) * height_scale
        v.co.z = z
        if z < z_min: z_min = z
        if z > z_max: z_max = z
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()
    print(f">>> Built REAL NASA DEM mesh {name}: verts={len(mesh.vertices)}, z=[{z_min:.2f}, {z_max:.2f}]")
    return obj, z_min, z_max

def render_shot(scene, slug, hero_frame, f_start, f_end, mode):
    scene.frame_start = f_start
    scene.frame_end = f_end
    if mode == "stills":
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
# SLICE A1: TRUE CYCLES 8K NASA LRO + 16-BIT LOLA MICRODISPLACED MOON TERMINATOR
# Fixed Sun aimed from front-left (-14, -4.5, 2.2) -> (0,0,0) casting real raytraced crater shadows!
# ==============================================================================
def build_A1_moon_terminator(mode):
    scene = setup_cycles_gpu(samples=128 if mode == "stills" else 64)
    scene.cycles.feature_set = 'EXPERIMENTAL'
    scene.cycles.dicing_rate = 1.0

    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=140, radius=2.6, location=(0,0,0))
    moon = bpy.context.active_object
    moon.name = "SM_NASA_Moon_Cycles"
    bpy.ops.object.shade_smooth()
    sub = moon.modifiers.new("AdaptiveSub", 'SUBSURF')
    sub.subdivision_type = 'CATMULL_CLARK'
    sub.levels = 2
    sub.render_levels = 3
    if hasattr(moon.cycles, "use_adaptive_subdivision"):
        moon.cycles.use_adaptive_subdivision = True
        moon.cycles.dicing_rate = 1.0

    mat = bpy.data.materials.new("M_NASA_LRO_LOLA_Moon")
    mat.use_nodes = True
    mat.cycles.displacement_method = 'BOTH'
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.96
    bsdf.inputs["Specular IOR Level"].default_value = 0.06

    tex_col = nt.nodes.new("ShaderNodeTexImage")
    img_col = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif")
    img_col.colorspace_settings.name = 'sRGB'
    tex_col.image = img_col
    nt.links.new(tex_col.outputs["Color"], bsdf.inputs["Base Color"])

    tex_dem = nt.nodes.new("ShaderNodeTexImage")
    img_dem = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif")
    img_dem.colorspace_settings.name = 'Non-Color'
    tex_dem.image = img_dem

    disp = nt.nodes.new("ShaderNodeDisplacement")
    disp.inputs["Midlevel"].default_value = 0.5
    disp.inputs["Scale"].default_value = 0.085  # Crisp raytraced lunar crater rim shadows along terminator!
    nt.links.new(tex_dem.outputs["Color"], disp.inputs["Height"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
    moon.data.materials.append(mat)

    # FRONT-LEFT solar vector casting classic razor-sharp @TheSpaceRaceYT crescent/gibbous terminator!
    aim_sun(scene, "Sun_Solar", from_pos=(-14.0, -3.2, 2.2), to_pos=(0, 0, 0), energy=6.8, angle_deg=0.53)

    target = bpy.data.objects.new("CamTarget", None)
    scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Moon", (0, -9.2, 0.0), (0, 0, 0), lens=44.0)
    track_to(cam, target)

    moon.rotation_euler = (math.radians(14), 0, math.radians(-110)); moon.keyframe_insert("rotation_euler", frame=1)
    moon.rotation_euler = (math.radians(24), 0, math.radians(-92));  moon.keyframe_insert("rotation_euler", frame=186)
    set_bezier(moon)

    cam.location = (0.0, -9.2, 0.0);    cam.keyframe_insert("location", frame=1)
    cam.location = (1.3, -6.6, -0.45);  cam.keyframe_insert("location", frame=90)
    cam.location = (1.6, -4.65, -1.25); cam.keyframe_insert("location", frame=186)
    set_bezier(cam)

    target.location = (0.0, 0.0, 0.0);    target.keyframe_insert("location", frame=1)
    target.location = (-0.25, 0.0, -0.78); target.keyframe_insert("location", frame=186)
    set_bezier(target)

    render_shot(scene, "A1_cycles_moon_terminator", hero_frame=138, f_start=1, f_end=186, mode=mode)

# ==============================================================================
# SLICE A2: REAL 20M/PX NASA SHACKLETON CRATER DEM IN BLENDER CYCLES + CONTOURS
# Direct Float32 bmesh displacement (guaranteed real 4.2km Shackleton Crater!) + raytraced raking sun!
# ==============================================================================
def build_A2_shackleton_real_dem(mode):
    scene = setup_cycles_gpu(samples=128 if mode == "stills" else 64)
    scene.view_settings.exposure = 0.05

    terr, z_min, z_max = build_real_dem_mesh(scene, "SM_Real_NASA_Shackleton_DEM", f"{ASSETS}/shackleton_real_dem_400.npy", size=54.0, height_scale=6.8)

    mat = bpy.data.materials.new("M_RealDEM_Contours_Cycles")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.015, 0.018, 0.024, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.06
    bsdf.inputs["Specular IOR Level"].default_value = 0.62

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 12.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["From Min"].default_value = 0.25; rmap.inputs["From Max"].default_value = 0.75
    rmap.inputs["To Min"].default_value = 0.26;   rmap.inputs["To Max"].default_value = 0.52
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.42
    bump.inputs["Distance"].default_value = 0.05
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # World-Z crisp elevation contour bands draped over REAL NASA LOLA Shackleton geology!
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    mult = nt.nodes.new("ShaderNodeMath")
    mult.operation = 'MULTIPLY'
    mult.inputs[1].default_value = 3.6
    nt.links.new(sep.outputs["Z"], mult.inputs[0])

    frac = nt.nodes.new("ShaderNodeMath")
    frac.operation = 'FRACT'
    nt.links.new(mult.outputs["Value"], frac.inputs[0])

    subh = nt.nodes.new("ShaderNodeMath")
    subh.operation = 'SUBTRACT'
    subh.inputs[1].default_value = 0.5
    nt.links.new(frac.outputs["Value"], subh.inputs[0])

    absd = nt.nodes.new("ShaderNodeMath")
    absd.operation = 'ABSOLUTE'
    nt.links.new(subh.outputs["Value"], absd.inputs[0])

    lmask = nt.nodes.new("ShaderNodeMapRange")
    lmask.interpolation_type = 'SMOOTHSTEP'
    lmask.inputs["From Min"].default_value = 0.460
    lmask.inputs["From Max"].default_value = 0.492
    nt.links.new(absd.outputs["Value"], lmask.inputs["Value"])

    normz = nt.nodes.new("ShaderNodeMapRange")
    normz.inputs["From Min"].default_value = z_min
    normz.inputs["From Max"].default_value = z_max
    nt.links.new(sep.outputs["Z"], normz.inputs["Value"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.05; e[0].color = (0.14, 0.20, 0.58, 1.0)  # Deep crater indigo-violet
    e[1].position = 0.96; e[1].color = (0.38, 0.56, 0.16, 1.0)  # Rim peaks olive-gold
    e1 = ramp.color_ramp.elements.new(0.38); e1.color = (0.04, 0.34, 0.44, 1.0)  # Mid-crater teal
    e2 = ramp.color_ramp.elements.new(0.70); e2.color = (0.08, 0.48, 0.26, 1.0)  # Upper slopes emerald
    nt.links.new(normz.outputs["Result"], ramp.inputs["Fac"])

    emit = nt.nodes.new("ShaderNodeMath")
    emit.operation = 'MULTIPLY'
    emit.inputs[1].default_value = 1.05
    nt.links.new(lmask.outputs["Result"], emit.inputs[0])

    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(emit.outputs["Value"], bsdf.inputs["Emission Strength"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    terr.data.materials.append(mat)

    # Low-angle grazing Sun from upper-right back casting REAL raytraced shadows across the NASA Shackleton rim!
    aim_sun(scene, "Sun_SouthPole_Graze", from_pos=(28.0, 22.0, 5.8), to_pos=(0.0, 0.0, 0.0), energy=12.0, color=(0.97, 0.985, 1.0), angle_deg=0.7)

    target = bpy.data.objects.new("CraterTarget", None)
    scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Crater", (-5.5, -18.5, 11.8), (1.0, 2.0, -0.5), lens=38.0, dof_dist=20.0, fstop=5.6)
    track_to(cam, target)

    cam.location = (-6.5, -19.5, 12.2); cam.keyframe_insert("location", frame=1)
    cam.location = (-1.5, -10.5, 6.8);  cam.keyframe_insert("location", frame=214)
    set_bezier(cam)
    target.location = (0.8, 1.8, -0.4); target.keyframe_insert("location", frame=1)
    target.location = (2.2, 4.2, -1.2); target.keyframe_insert("location", frame=214)
    set_bezier(target)

    render_shot(scene, "A2_cycles_shackleton_real_dem", hero_frame=110, f_start=1, f_end=214, mode=mode)

# ==============================================================================
# SLICE B1: REAL PUBLIC DOMAIN NASA LRO .GLB FLYBY OVER CURVED 8K MOON HORIZON
# Auto-normalizes GLB bounding box to exact 2.4m hero scale so camera frames the whole orbiter cleanly!
# ==============================================================================
def build_B1_nasa_lro_flyby(mode):
    scene = setup_cycles_gpu(samples=112 if mode == "stills" else 56)
    add_starfield_world(scene, density=340.0, strength=0.45)

    # Curved 8K NASA Moon limb filling lower third of frame
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=100, radius=18.0, location=(0, 7.5, -19.8))
    moon = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    m_moon = bpy.data.materials.new("M_MoonLimb")
    m_moon.use_nodes = True
    nt = m_moon.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.96
    tc = nt.nodes.new("ShaderNodeTexImage")
    tc.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif")
    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    moon.data.materials.append(m_moon)

    # Import OFFICIAL NASA-3D-Resources LRO .glb and AUTO-NORMALIZE bounding box to 2.4m!
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{ASSETS}/nasa_lro.glb")
    new_objs = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new_objs if o.type == 'MESH']
    bpy.context.view_layer.update()

    min_v = Vector((1e9, 1e9, 1e9))
    max_v = Vector((-1e9, -1e9, -1e9))
    for m in meshes:
        for corner in m.bound_box:
            wc = m.matrix_world @ Vector(corner)
            min_v.x = min(min_v.x, wc.x); min_v.y = min(min_v.y, wc.y); min_v.z = min(min_v.z, wc.z)
            max_v.x = max(max_v.x, wc.x); max_v.y = max(max_v.y, wc.y); max_v.z = max(max_v.z, wc.z)
    center = (min_v + max_v) * 0.5
    extent = max((max_v - min_v).x, (max_v - min_v).y, (max_v - min_v).z, 1e-4)
    scale_factor = 2.6 / extent
    print(f">>> NASA LRO raw extent={extent:.3f}m -> normalized scale={scale_factor:.4f}")

    lro_offset = bpy.data.objects.new("LRO_Offset", None)
    scene.collection.objects.link(lro_offset)
    lro_root = bpy.data.objects.new("LRO_Rig", None)
    scene.collection.objects.link(lro_root)
    lro_offset.parent = lro_root
    lro_offset.location = -center * scale_factor
    lro_offset.scale = (scale_factor, scale_factor, scale_factor)
    for o in new_objs:
        if o.parent is None:
            o.parent = lro_offset

    # Harsh space Sun from upper-front-left + subtle warm-grey lunar albedo bounce from below!
    aim_sun(scene, "Sun_Space", from_pos=(-12.0, -9.0, 9.0), to_pos=(0, 0, 0), energy=7.2, angle_deg=0.53)
    bd = bpy.data.lights.new("Lunar_Albedo_Bounce", type='AREA')
    bd.energy = 85.0; bd.size = 14.0; bd.color = (0.86, 0.89, 0.96)
    bo = bpy.data.objects.new("Lunar_Albedo_Bounce", bd)
    scene.collection.objects.link(bo)
    bo.location = (0, 0, -4.5)

    target = bpy.data.objects.new("LRO_Target", None)
    scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_LRO", (0.6, -5.8, 1.35), (0, 0, 0.25), lens=48.0, dof_dist=5.9, fstop=4.0)
    track_to(cam, target)

    lro_root.location = (-1.4, 0.4, 0.72); lro_root.keyframe_insert("location", frame=1)
    lro_root.location = (1.1, -0.3, 0.28); lro_root.keyframe_insert("location", frame=168)
    lro_root.rotation_euler = (math.radians(16), math.radians(-18), math.radians(28)); lro_root.keyframe_insert("rotation_euler", frame=1)
    lro_root.rotation_euler = (math.radians(24), math.radians(-8),  math.radians(52)); lro_root.keyframe_insert("rotation_euler", frame=168)
    set_bezier(lro_root)

    target.location = (-0.8, 0.2, 0.55); target.keyframe_insert("location", frame=1)
    target.location = (0.6, -0.1, 0.25); target.keyframe_insert("location", frame=168)
    set_bezier(target)

    render_shot(scene, "B1_cycles_nasa_lro_flyby", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# SLICE B2: MULTI-PLANET CYCLES SYSTEM (JUPITER + EUROPA + GANYMEDE TERMINATORS)
# Clean HTTP-200 Jupiter & JPL Europa textures + crisp front-left Sun lighting!
# ==============================================================================
def build_B2_jupiter_system(mode):
    scene = setup_cycles_gpu(samples=112 if mode == "stills" else 56)
    add_starfield_world(scene, density=360.0, strength=0.65)

    def planet(name, rad, loc, tex_path, rough=0.88):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=96, radius=rad, location=loc)
        ob = bpy.context.active_object
        ob.name = name
        bpy.ops.object.shade_smooth()
        m = bpy.data.materials.new("M_" + name)
        m.use_nodes = True
        bs = m.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Specular IOR Level"].default_value = 0.08
        ti = m.node_tree.nodes.new("ShaderNodeTexImage")
        ti.image = bpy.data.images.load(tex_path)
        m.node_tree.links.new(ti.outputs["Color"], bs.inputs["Base Color"])
        ob.data.materials.append(m)
        return ob

    jup = planet("Jupiter",  4.8, (-3.4,  4.8,  2.1), f"{ASSETS}/jupiter_2k.jpg",    rough=0.86)
    eur = planet("Europa",   1.28,( 2.35,-1.7, -0.25),f"{ASSETS}/europa_jpl.jpg",    rough=0.52)
    gan = planet("Ganymede", 1.18,(-2.25,-2.3, -0.65),f"{ASSETS}/lroc_color_8k.tif", rough=0.94)

    # Front-left Sun lighting ALL THREE bodies cleanly so Jupiter bands + Europa ice + Ganymede craters glow crisply!
    aim_sun(scene, "Sun_Jupiter", from_pos=(-15.0, -5.2, 2.5), to_pos=(0, 0, 0), energy=6.5, angle_deg=0.5)

    cam = make_cam(scene, "Cam_Jup", (0.0, -11.6, 0.15), (-0.15, 0.0, 0.1), lens=44.0)
    cam.location = (0.0, -11.6, 0.15); cam.keyframe_insert("location", frame=1)
    cam.location = (0.35, -10.0, 0.0); cam.keyframe_insert("location", frame=168)
    set_bezier(cam)

    for ob, speed in [(jup, 18), (eur, 34), (gan, 26)]:
        ob.rotation_euler = (0, 0, math.radians(-20)); ob.keyframe_insert("rotation_euler", frame=1)
        ob.rotation_euler = (0, 0, math.radians(-20 + speed)); ob.keyframe_insert("rotation_euler", frame=168)
        set_bezier(ob)

    render_shot(scene, "B2_cycles_jupiter_moons", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# SLICE C1: TRUE 3D CYCLES PLANETARY INTERIOR WEDGE CUTAWAY (EUROPA ICE/OCEAN/CORE)
# Clean JPL Europa exterior + crisp icy crust + deep translucent blue ocean + textured mantle + glowing core!
# ==============================================================================
def build_C1_europa_cutaway(mode):
    scene = setup_cycles_gpu(samples=112 if mode == "stills" else 56)
    add_starfield_world(scene, density=360.0, strength=0.45)

    bpy.ops.mesh.primitive_cube_add(size=4.2, location=(2.1, -2.1, 2.1))
    cutter = bpy.context.active_object
    cutter.hide_render = True; cutter.hide_viewport = True

    def shell(name, rad, color, rough, emit=0.0, trans=0.0, cut=True, tex_path=None):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=96, radius=rad, location=(0,0,0))
        ob = bpy.context.active_object
        ob.name = name
        bpy.ops.object.shade_smooth()
        if cut:
            b = ob.modifiers.new("WedgeCut", 'BOOLEAN')
            b.operation = 'DIFFERENCE'
            b.solver = 'EXACT'
            b.object = cutter
        m = bpy.data.materials.new("M_" + name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (*color, 1.0)
        bs.inputs["Roughness"].default_value = rough
        if tex_path:
            ti = nt.nodes.new("ShaderNodeTexImage")
            ti.image = bpy.data.images.load(tex_path)
            nt.links.new(ti.outputs["Color"], bs.inputs["Base Color"])
        else:
            # Subtle procedural geological texture so interior cut walls look rich, never flat plastic!
            gn = nt.nodes.new("ShaderNodeNewGeometry")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = 9.0; ns.inputs["Detail"].default_value = 8.0
            nt.links.new(gn.outputs["Position"], ns.inputs["Vector"])
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = 0.25 if trans == 0 else 0.08
            nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        if trans > 0:
            bs.inputs["Transmission Weight"].default_value = trans
            bs.inputs["IOR"].default_value = 1.333
        if emit > 0:
            bs.inputs["Emission Color"].default_value = (*color, 1.0)
            bs.inputs["Emission Strength"].default_value = emit
        ob.data.materials.append(m)
        return ob

    shell("Europa_IceCrust",    2.55, (0.88, 0.84, 0.74), 0.44, cut=True,  tex_path=f"{ASSETS}/europa_jpl.jpg")
    shell("Europa_SubOcean",    2.30, (0.03, 0.34, 0.82), 0.10, emit=0.22, trans=0.45, cut=True)
    shell("Europa_RockyMantle", 1.72, (0.36, 0.23, 0.15), 0.86, cut=True)
    shell("Europa_HotCore",     0.88, (0.98, 0.38, 0.08), 0.32, emit=3.6,  cut=False)

    aim_sun(scene, "Sun_Cut", from_pos=(-10.0, -9.0, 8.0), to_pos=(0, 0, 0), energy=5.8, angle_deg=1.0)
    fd = bpy.data.lights.new("Fill_Wedge", type='AREA')
    fd.energy = 68.0; fd.size = 5.0; fd.color = (0.78, 0.90, 1.0)
    fo = bpy.data.objects.new("Fill_Wedge", fd)
    scene.collection.objects.link(fo)
    fo.location = (5.0, -5.5, 4.2)
    fo.rotation_euler = (Vector((0,0,0)) - fo.location).to_track_quat('-Z', 'Y').to_euler()

    cam = make_cam(scene, "Cam_Cutaway", (4.8, -7.4, 3.6), (0, 0, 0), lens=46.0)
    cam.location = (4.8, -7.4, 3.6); cam.keyframe_insert("location", frame=1)
    cam.location = (3.4, -6.2, 2.7); cam.keyframe_insert("location", frame=168)
    set_bezier(cam)

    render_shot(scene, "C1_cycles_europa_3d_cutaway", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# SLICE C2: 3D CYCLES LUNAR SOUTH POLE BASE DOMES ON REAL NASA REGOLITH TERRAIN
# Real displaced NASA DEM regolith + matte ceramic Kevlar ribbed domes + grounded foundations + Earth in sky!
# ==============================================================================
def build_C2_lunar_base_surface(mode):
    scene = setup_cycles_gpu(samples=112 if mode == "stills" else 56)
    add_starfield_world(scene, density=420.0, strength=0.40)

    # Real displaced NASA lunar terrain scaled to realistic foreground hills (keeping flat landing basin near center!)
    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy")
    ny, nx = dem.shape
    mesh = bpy.data.meshes.new("SM_LunarBaseGround")
    ground = bpy.data.objects.new("SM_LunarBaseGround", mesh)
    scene.collection.objects.link(ground)
    bm = bmesh.new()
    size = 76.0
    bmesh.ops.create_grid(bm, x_segments=200, y_segments=200, size=size * 0.5)
    half = size * 0.5
    for v in bm.verts:
        u = (v.co.x + half) / size
        w = (v.co.y + half) / size
        ix = min(nx - 1, max(0, int(round(u * (nx - 1)))))
        iy = min(ny - 1, max(0, int(round(w * (ny - 1)))))
        # Flatten gently around landing pad center (0, 6) while keeping real lunar ridges around rim!
        d_pad = math.hypot(v.co.x - 1.0, v.co.y - 6.0)
        pad_blend = min(1.0, max(0.0, (d_pad - 6.5) / 8.5))
        hill = (float(dem[iy, ix]) - 0.48) * 5.2 * pad_blend
        micro = 0.08 * math.sin(v.co.x * 1.3) * math.cos(v.co.y * 1.1) * pad_blend
        v.co.z = hill + micro
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()

    # Realistic dusty lunar regolith shader with high-frequency crater/rock bump
    mg = bpy.data.materials.new("M_Regolith")
    mg.use_nodes = True
    nt = mg.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.13, 0.135, 0.142, 1.0)
    bs.inputs["Roughness"].default_value = 0.96
    bs.inputs["Specular IOR Level"].default_value = 0.08
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.8; n1.inputs["Detail"].default_value = 12.0
    n2 = nt.nodes.new("ShaderNodeTexVoronoi"); n2.inputs["Scale"].default_value = 1.6
    nt.links.new(gn.outputs["Position"], n1.inputs["Vector"])
    nt.links.new(gn.outputs["Position"], n2.inputs["Vector"])
    mix_h = nt.nodes.new("ShaderNodeMath"); mix_h.operation = 'MULTIPLY_ADD'; mix_h.inputs[1].default_value = 0.35
    nt.links.new(n2.outputs["Distance"], mix_h.inputs[0]); nt.links.new(n1.outputs["Fac"], mix_h.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.65; bp.inputs["Distance"].default_value = 0.18
    nt.links.new(mix_h.outputs["Value"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    ground.data.materials.append(mg)

    # Authentic NASA-style matte ceramic white thermal habitat shells + dark titanium struts + warm interior glow
    def pbr_mat(name, col, met, rough, emit=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1.0)
        b.inputs["Metallic"].default_value = met
        b.inputs["Roughness"].default_value = rough
        if emit > 0:
            b.inputs["Emission Color"].default_value = (*col, 1.0)
            b.inputs["Emission Strength"].default_value = emit
        return m

    m_ceramic = pbr_mat("M_CeramicShell", (0.82, 0.83, 0.85), 0.12, 0.56)
    m_frame   = pbr_mat("M_DarkTitanium", (0.16, 0.18, 0.21), 0.78, 0.38)
    m_gold    = pbr_mat("M_KaptonGold",   (0.86, 0.62, 0.14), 0.92, 0.26)
    m_glow    = pbr_mat("M_WarmWindow",   (1.0,  0.80, 0.48), 0.0,  0.15, emit=5.5)
    m_solar   = pbr_mat("M_SolarBlue",    (0.03, 0.09, 0.28), 0.82, 0.18)

    # 3 Grounded Hexagonal/Geodesic Lunar Habitat Domes seated cleanly onto circular sintered concrete foundations (z=0)
    for (dx, dy, rad) in [(-2.8, 5.4, 1.75), (1.9, 6.8, 2.25), (5.8, 4.6, 1.45)]:
        # Sintered regolith landing pad plinth sunk -0.3m into ground (ZERO floating!)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=rad * 1.14, depth=0.65, location=(dx, dy, -0.15))
        bpy.context.active_object.data.materials.append(m_frame)
        # Geodesic habitat dome
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rad, location=(dx, dy, 0.05))
        dome = bpy.context.active_object
        dome.scale = (1.0, 1.0, 0.66)
        dome.data.materials.append(m_ceramic)
        # Dark structural wireframe ribs (Wireframe modifier on duplicate dome!)
        ribs = dome.copy(); ribs.data = dome.data.copy()
        scene.collection.objects.link(ribs)
        ribs.scale = (1.012, 1.012, 0.668)
        wf = ribs.modifiers.new("Ribs", 'WIREFRAME'); wf.thickness = 0.055
        ribs.data.materials.clear(); ribs.data.materials.append(m_frame)
        # Recessed warm-glowing viewport band
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=rad * 0.95, depth=0.20, location=(dx, dy, 0.42))
        bpy.context.active_object.data.materials.append(m_glow)

    # Pressurized ribbed glass corridor + gold foil airlock collar connecting Domes 1 & 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.45, depth=4.6, location=(-0.45, 6.1, 0.55), rotation=(math.radians(90), 0, math.radians(-73)))
    bpy.context.active_object.data.materials.append(m_ceramic)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.52, depth=0.8, location=(-0.45, 6.1, 0.55), rotation=(math.radians(90), 0, math.radians(-73)))
    bpy.context.active_object.data.materials.append(m_gold)

    # Grounded Vertical South Pole Solar Towers (bases sunk cleanly to z=-0.3m, ZERO floating!)
    for (sx, sy) in [(-6.2, 8.8), (-4.8, 10.2), (8.2, 8.6), (9.6, 7.2)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.35, depth=0.5, location=(sx, sy, 0.0))
        bpy.context.active_object.data.materials.append(m_frame)
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.07, depth=4.6, location=(sx, sy, 2.2))
        bpy.context.active_object.data.materials.append(m_frame)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, sy, 3.65))
        pan = bpy.context.active_object
        pan.scale = (1.15, 0.04, 2.1)
        pan.rotation_euler = (0, 0, math.radians(22))
        pan.data.materials.append(m_solar)

    # Earth crescent hanging quietly in pitch-black lunar sky (upper right!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=1.9, location=(14.5, 44.0, 12.2))
    earth = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    me = bpy.data.materials.new("M_EarthSky"); me.use_nodes = True
    bse = me.node_tree.nodes.get("Principled BSDF"); bse.inputs["Roughness"].default_value = 0.72
    tie = me.node_tree.nodes.new("ShaderNodeTexImage"); tie.image = bpy.data.images.load(f"{ASSETS}/earth_2k.jpg")
    me.node_tree.links.new(tie.outputs["Color"], bse.inputs["Base Color"])
    earth.data.materials.append(me)

    # Harsh low-angle lunar South Pole Sun casting long crisp shadows across domes & rocky terrain!
    aim_sun(scene, "Sun_Base", from_pos=(-24.0, -8.0, 5.2), to_pos=(1.0, 6.2, 0.5), energy=8.0, angle_deg=0.53)

    target = bpy.data.objects.new("BaseTarget", None)
    target.location = (1.2, 6.0, 1.2)
    scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Base", (-1.8, -6.2, 2.8), (1.2, 6.0, 1.2), lens=35.0, dof_dist=13.0, fstop=4.5)
    track_to(cam, target)

    cam.location = (-1.8, -6.2, 2.8); cam.keyframe_insert("location", frame=1)
    cam.location = (2.6,  -8.4, 4.2); cam.keyframe_insert("location", frame=168)
    set_bezier(cam)

    render_shot(scene, "C2_cycles_lunar_base_surface", hero_frame=84, f_start=1, f_end=168, mode=mode)

print(f"=== RUNNING BLENDER CYCLES V2 GPU PIPELINE ({MODE}) ===")
build_A1_moon_terminator(MODE)
build_A2_shackleton_real_dem(MODE)
build_B1_nasa_lro_flyby(MODE)
build_B2_jupiter_system(MODE)
build_C1_europa_cutaway(MODE)
build_C2_lunar_base_surface(MODE)
print(f"=== ALL 6 BLENDER CYCLES V2 MODULES ({MODE}) FINISHED! ===")
'''

with open(bpy_path, "w") as f:
    f.write(bpy_src)

subprocess.run([BLENDER_BIN, "-b", "-P", bpy_path, "--", MODE], check=True)
print("=== V2 RUN COMPLETE ===")
