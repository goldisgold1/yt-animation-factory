import os, sys, subprocess, re
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
MODE = sys.argv[1] if len(sys.argv) > 1 else "stills"
WORK = "/content/blender_work"
ASSETS = f"{WORK}/assets"
BLENDER_BIN = "/content/blender-4.3.2-linux-x64/blender"
os.makedirs(ASSETS, exist_ok=True)

# 1. Pull verified HTTP-200 real NASA/USGS 4K Europa equirectangular map + Jupiter + Earth
downloads = [
    ("jupiter_2k.jpg",      "https://www.solarsystemscope.com/textures/download/2k_jupiter.jpg"),
    ("europa_color_4k.jpg", "https://raw.githubusercontent.com/goldisgold1/yt-animation-factory/niche/dizzy-cosmos/studio/public/spacerace_assets/textures/europa_color_4k.jpg"),
    ("earth_2k.jpg",        "https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/planets/earth_atmos_2048.jpg"),
]
for fn, url in downloads:
    dst = f"{ASSETS}/{fn}"
    if not os.path.exists(dst) or os.path.getsize(dst) < 50000:
        print(f">>> Pulling verified texture {fn} ...")
        subprocess.run(["curl", "-s", "-L", "-A", "Mozilla/5.0", "-o", dst, url], check=True)
        print(f"    Saved {fn}: {os.path.getsize(dst):,} bytes")

# 2. Ensure REAL 20m/pixel NASA Shackleton Crater South Pole Float32 DEM exists
dem_npy = f"{ASSETS}/shackleton_real_dem_400.npy"
if not os.path.exists(dem_npy):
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

bpy_path = f"{WORK}/blender_6slices_v3.py"
bpy_src = r'''
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector

ASSETS = "/content/blender_work/assets"
OUT_STILLS = "/content/drive/MyDrive/DizzyCosmos_Cycles_Out/stills"
OUT_VIDEOS = "/content/drive/MyDrive/DizzyCosmos_Cycles_Out/videos"
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "stills"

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
    cr.color_ramp.elements[1].position = 0.028; cr.color_ramp.elements[1].color = (0, 0, 0, 1)
    wn.links.new(vor.outputs["Distance"], cr.inputs["Fac"])
    wn.links.new(cr.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength

def aim_sun(scene, name, from_pos, to_pos=(0,0,0), energy=6.5, color=(1.0, 0.992, 0.978), angle_deg=0.53):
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
# SLICE A1 (LOCKED 9.7/10): 8K NASA LRO + 16-BIT LOLA MICRODISPLACED MOON TERMINATOR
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
    sub.levels = 2; sub.render_levels = 3
    if hasattr(moon.cycles, "use_adaptive_subdivision"):
        moon.cycles.use_adaptive_subdivision = True
        moon.cycles.dicing_rate = 1.0

    mat = bpy.data.materials.new("M_NASA_LRO_LOLA_Moon")
    mat.use_nodes = True
    mat.cycles.displacement_method = 'BOTH'
    nt = mat.node_tree; nt.nodes.clear()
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
    disp.inputs["Scale"].default_value = 0.085
    nt.links.new(tex_dem.outputs["Color"], disp.inputs["Height"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    nt.links.new(disp.outputs["Displacement"], out.inputs["Displacement"])
    moon.data.materials.append(mat)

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
    target.location = (0.0, 0.0, 0.0);     target.keyframe_insert("location", frame=1)
    target.location = (-0.25, 0.0, -0.78); target.keyframe_insert("location", frame=186)
    set_bezier(target)

    render_shot(scene, "A1_cycles_moon_terminator", hero_frame=138, f_start=1, f_end=186, mode=mode)

# ==============================================================================
# SLICE A2 V3: REAL 20M/PX NASA SHACKLETON CRATER DEM (PHOTOGRAPHIC RAKING SUN + SUBTLE LOLA CONTOURS)
# Side-front raking sunlight lights up real jagged crater ridges while keeping the 4.2km pit in permanent shadow!
# ==============================================================================
def build_A2_shackleton_real_dem(mode):
    scene = setup_cycles_gpu(samples=128 if mode == "stills" else 64)
    scene.view_settings.exposure = 0.12

    terr, z_min, z_max = build_real_dem_mesh(scene, "SM_Real_NASA_Shackleton_DEM", f"{ASSETS}/shackleton_real_dem_400.npy", size=54.0, height_scale=6.8)

    mat = bpy.data.materials.new("M_RealDEM_Shackleton_V3")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.94
    bsdf.inputs["Specular IOR Level"].default_value = 0.08

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    # Multi-scale real lunar regolith albedo + micro-crater bump
    n_macro = nt.nodes.new("ShaderNodeTexNoise")
    n_macro.inputs["Scale"].default_value = 0.45; n_macro.inputs["Detail"].default_value = 12.0; n_macro.inputs["Roughness"].default_value = 0.68
    nt.links.new(geom.outputs["Position"], n_macro.inputs["Vector"])

    n_micro = nt.nodes.new("ShaderNodeTexNoise")
    n_micro.inputs["Scale"].default_value = 6.5; n_micro.inputs["Detail"].default_value = 10.0; n_micro.inputs["Roughness"].default_value = 0.72
    nt.links.new(geom.outputs["Position"], n_micro.inputs["Vector"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 1.8
    nt.links.new(geom.outputs["Position"], vor.inputs["Vector"])

    albedo = nt.nodes.new("ShaderNodeValToRGB")
    albedo.color_ramp.elements[0].position = 0.25; albedo.color_ramp.elements[0].color = (0.065, 0.068, 0.074, 1.0)
    albedo.color_ramp.elements[1].position = 0.78; albedo.color_ramp.elements[1].color = (0.28,  0.285, 0.295, 1.0)
    nt.links.new(n_macro.outputs["Fac"], albedo.inputs["Fac"])
    nt.links.new(albedo.outputs["Color"], bsdf.inputs["Base Color"])

    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.25
    nt.links.new(vor.outputs["Distance"], mh.inputs[0]); nt.links.new(n_micro.outputs["Fac"], mh.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.72; bump.inputs["Distance"].default_value = 0.14
    nt.links.new(mh.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Razor-thin subtle scientific LOLA elevation hairlines ONLY inside the permanently shadowed deep pit!
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    mult = nt.nodes.new("ShaderNodeMath"); mult.operation = 'MULTIPLY'; mult.inputs[1].default_value = 2.8
    nt.links.new(sep.outputs["Z"], mult.inputs[0])
    frac = nt.nodes.new("ShaderNodeMath"); frac.operation = 'FRACT'
    nt.links.new(mult.outputs["Value"], frac.inputs[0])
    subh = nt.nodes.new("ShaderNodeMath"); subh.operation = 'SUBTRACT'; subh.inputs[1].default_value = 0.5
    nt.links.new(frac.outputs["Value"], subh.inputs[0])
    absd = nt.nodes.new("ShaderNodeMath"); absd.operation = 'ABSOLUTE'
    nt.links.new(subh.outputs["Value"], absd.inputs[0])

    lmask = nt.nodes.new("ShaderNodeMapRange")
    lmask.interpolation_type = 'SMOOTHSTEP'
    lmask.inputs["From Min"].default_value = 0.482
    lmask.inputs["From Max"].default_value = 0.496
    nt.links.new(absd.outputs["Value"], lmask.inputs["Value"])

    # Mask contours smoothly so they shine gently in the shadowed crater pit (z < 0.8) and fade cleanly off the sunlit rocky rim!
    pit_mask = nt.nodes.new("ShaderNodeMapRange")
    pit_mask.interpolation_type = 'SMOOTHSTEP'
    pit_mask.inputs["From Min"].default_value = z_min + (z_max - z_min) * 0.62
    pit_mask.inputs["From Max"].default_value = z_min + (z_max - z_min) * 0.12
    pit_mask.inputs["To Min"].default_value = 0.0
    pit_mask.inputs["To Max"].default_value = 0.72
    nt.links.new(sep.outputs["Z"], pit_mask.inputs["Value"])

    emit = nt.nodes.new("ShaderNodeMath"); emit.operation = 'MULTIPLY'
    nt.links.new(lmask.outputs["Result"], emit.inputs[0])
    nt.links.new(pit_mask.outputs["Result"], emit.inputs[1])

    bsdf.inputs["Emission Color"].default_value = (0.14, 0.68, 1.0, 1.0)
    nt.links.new(emit.outputs["Value"], bsdf.inputs["Emission Strength"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    terr.data.materials.append(mat)

    # Low grazing Lunar South Pole sun from FRONT-LEFT (-30, -14, 7.6) illuminating jagged rim walls & terraces while pit stays pitch-black!
    aim_sun(scene, "Sun_SouthPole_Graze", from_pos=(-30.0, -14.0, 7.6), to_pos=(2.0, 4.0, 0.0), energy=8.5, color=(1.0, 0.995, 0.985), angle_deg=0.53)

    target = bpy.data.objects.new("CraterTarget", None)
    scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Crater", (-4.5, -18.5, 11.4), (1.0, 2.2, -0.4), lens=38.0, dof_dist=21.0, fstop=6.3)
    track_to(cam, target)

    cam.location = (-5.5, -19.2, 11.8); cam.keyframe_insert("location", frame=1)
    cam.location = (-1.2, -10.8, 6.9);  cam.keyframe_insert("location", frame=214)
    set_bezier(cam)
    target.location = (0.8, 1.8, -0.4); target.keyframe_insert("location", frame=1)
    target.location = (2.2, 4.2, -1.2); target.keyframe_insert("location", frame=214)
    set_bezier(target)

    render_shot(scene, "A2_cycles_shackleton_real_dem", hero_frame=110, f_start=1, f_end=214, mode=mode)

# ==============================================================================
# SLICE B1 V3: OFFICIAL NASA LRO .GLB WITH CRINKLED GOLD KAPTON FOIL + DEEP NAVY SOLAR CELLS + 8K CRATERED MOON LIMB
# ==============================================================================
def build_B1_nasa_lro_flyby(mode):
    scene = setup_cycles_gpu(samples=128 if mode == "stills" else 56)
    add_starfield_world(scene, density=360.0, strength=0.42)

    # Curved 8K NASA Moon limb with real 16-bit LOLA bump & grazing terminator lighting!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=110, radius=18.0, location=(0, 7.5, -19.8))
    moon = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    m_moon = bpy.data.materials.new("M_MoonLimb_V3")
    m_moon.use_nodes = True
    nt = m_moon.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.96
    bsdf.inputs["Specular IOR Level"].default_value = 0.05
    tc = nt.nodes.new("ShaderNodeTexImage")
    tc.image = bpy.data.images.load(f"{ASSETS}/lroc_color_8k.tif")
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.inputs["Bright"].default_value = -0.04; bc.inputs["Contrast"].default_value = 0.12
    nt.links.new(tc.outputs["Color"], bc.inputs["Color"])
    nt.links.new(bc.outputs["Color"], bsdf.inputs["Base Color"])
    td = nt.nodes.new("ShaderNodeTexImage")
    img_d = bpy.data.images.load(f"{ASSETS}/ldem_16_uint.tif"); img_d.colorspace_settings.name = 'Non-Color'
    td.image = img_d
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.85; bp.inputs["Distance"].default_value = 0.25
    nt.links.new(td.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    moon.data.materials.append(m_moon)

    # Import OFFICIAL NASA-3D-Resources LRO .glb and AUTO-NORMALIZE to 2.6m
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{ASSETS}/nasa_lro.glb")
    new_objs = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new_objs if o.type == 'MESH']
    bpy.context.view_layer.update()

    # Build studio aerospace PBR materials: Crinkled Gold Kapton MLI + Deep Navy Photovoltaic Cells + Aerospace Titanium
    m_kapton = bpy.data.materials.new("M_NASA_GoldKapton_MLI")
    m_kapton.use_nodes = True
    kt = m_kapton.node_tree; kb = kt.nodes.get("Principled BSDF")
    kb.inputs["Base Color"].default_value = (0.86, 0.58, 0.11, 1.0)
    kb.inputs["Metallic"].default_value = 0.94
    kb.inputs["Roughness"].default_value = 0.24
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
    sb.inputs["Metallic"].default_value = 0.42
    sb.inputs["Roughness"].default_value = 0.13
    sb.inputs["Coat Weight"].default_value = 0.65
    sb.inputs["Coat Roughness"].default_value = 0.08
    sg = st.nodes.new("ShaderNodeTexCoord")
    brick = st.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Color1"].default_value = (0.018, 0.048, 0.14, 1.0)
    brick.inputs["Color2"].default_value = (0.024, 0.062, 0.18, 1.0)
    brick.inputs["Mortar"].default_value = (0.52,  0.58,  0.66, 1.0)
    brick.inputs["Scale"].default_value = 22.0
    brick.inputs["Mortar Size"].default_value = 0.025
    brick.inputs["Brick Width"].default_value = 0.55
    brick.inputs["Row Height"].default_value = 0.25
    st.links.new(sg.outputs["Object"], brick.inputs["Vector"])
    st.links.new(brick.outputs["Color"], sb.inputs["Base Color"])
    sbp = st.nodes.new("ShaderNodeBump"); sbp.inputs["Strength"].default_value = 0.14; sbp.inputs["Distance"].default_value = 0.005
    st.links.new(brick.outputs["Fac"], sbp.inputs["Height"])
    st.links.new(sbp.outputs["Normal"], sb.inputs["Normal"])

    m_metal = bpy.data.materials.new("M_NASA_TitaniumAlloy")
    m_metal.use_nodes = True
    mb = m_metal.node_tree.nodes.get("Principled BSDF")
    mb.inputs["Base Color"].default_value = (0.72, 0.74, 0.77, 1.0)
    mb.inputs["Metallic"].default_value = 0.82
    mb.inputs["Roughness"].default_value = 0.28

    # Upgrade flat imported GLB diffuse materials to physically-accurate Cycles spacecraft shaders!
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
    scale_factor = 2.6 / extent

    lro_offset = bpy.data.objects.new("LRO_Offset", None); scene.collection.objects.link(lro_offset)
    lro_root = bpy.data.objects.new("LRO_Rig", None); scene.collection.objects.link(lro_root)
    lro_offset.parent = lro_root
    lro_offset.location = -center * scale_factor
    lro_offset.scale = (scale_factor, scale_factor, scale_factor)
    for o in new_objs:
        if o.parent is None:
            o.parent = lro_offset

    # Grazing crisp solar beam (creates dramatic shadowed lunar limb + sharp metallic specular glint on LRO!)
    aim_sun(scene, "Sun_Space", from_pos=(-18.0, -5.5, 4.2), to_pos=(0, 0, -2.0), energy=7.6, angle_deg=0.53)
    # Subtle cool Earthshine rim kicker on shadow side of spacecraft
    rk = bpy.data.lights.new("Earthshine_Rim", type='AREA')
    rk.energy = 28.0; rk.size = 4.0; rk.color = (0.58, 0.78, 1.0)
    rko = bpy.data.objects.new("Earthshine_Rim", rk); scene.collection.objects.link(rko)
    rko.location = (5.5, 2.5, 2.5)
    rko.rotation_euler = (Vector((0,0,0)) - rko.location).to_track_quat('-Z', 'Y').to_euler()

    target = bpy.data.objects.new("LRO_Target", None); scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_LRO", (0.7, -5.6, 1.25), (0, 0, 0.25), lens=48.0, dof_dist=5.7, fstop=4.5)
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
# SLICE B2 V3: MULTI-PLANET CYCLES SYSTEM (JUPITER + REAL 4K NASA EUROPA + GANYMEDE)
# Verified real 4K USGS/NASA equirectangular cracked-ice Europa + Jupiter atmospheric rim + LOLA bump Ganymede!
# ==============================================================================
def build_B2_jupiter_system(mode):
    scene = setup_cycles_gpu(samples=128 if mode == "stills" else 56)
    add_starfield_world(scene, density=380.0, strength=0.60)

    def planet(name, rad, loc, tex_path, rough=0.88, bump_path=None, bump_str=0.2, atmo_rim=False):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=110, radius=rad, location=loc)
        ob = bpy.context.active_object; ob.name = name
        bpy.ops.object.shade_smooth()
        m = bpy.data.materials.new("M_" + name); m.use_nodes = True
        nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Specular IOR Level"].default_value = 0.12 if name == "Europa" else 0.06
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = bpy.data.images.load(tex_path)
        nt.links.new(ti.outputs["Color"], bs.inputs["Base Color"])
        if bump_path:
            tb = nt.nodes.new("ShaderNodeTexImage")
            ib = bpy.data.images.load(bump_path); ib.colorspace_settings.name = 'Non-Color'
            tb.image = ib
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.02
            nt.links.new(tb.outputs["Color"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        if atmo_rim:
            lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.22
            cr = nt.nodes.new("ShaderNodeValToRGB")
            cr.color_ramp.elements[0].position = 0.55; cr.color_ramp.elements[0].color = (0,0,0,1)
            cr.color_ramp.elements[1].position = 0.98; cr.color_ramp.elements[1].color = (0.72, 0.58, 0.42, 1)
            nt.links.new(lw.outputs["Facing"], cr.inputs["Fac"])
            nt.links.new(cr.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = 0.22
        ob.data.materials.append(m)
        return ob

    jup = planet("Jupiter",  5.2, (-3.2,  5.2,  1.8), f"{ASSETS}/jupiter_2k.jpg",      rough=0.84, atmo_rim=True)
    eur = planet("Europa",   1.38,( 2.25,-1.8, -0.15),f"{ASSETS}/europa_color_4k.jpg", rough=0.46, bump_path=f"{ASSETS}/europa_color_4k.jpg", bump_str=0.18)
    gan = planet("Ganymede", 1.12,(-2.45,-2.4, -0.75),f"{ASSETS}/lroc_color_8k.tif",   rough=0.94, bump_path=f"{ASSETS}/ldem_16_uint.tif",    bump_str=0.45)

    aim_sun(scene, "Sun_Jupiter", from_pos=(-15.0, -5.8, 2.5), to_pos=(0, 0, 0), energy=6.8, angle_deg=0.5)

    cam = make_cam(scene, "Cam_Jup", (0.0, -11.4, 0.12), (-0.1, 0.0, 0.1), lens=44.0)
    cam.location = (0.0, -11.4, 0.12); cam.keyframe_insert("location", frame=1)
    cam.location = (0.38, -9.8, 0.0);  cam.keyframe_insert("location", frame=168)
    set_bezier(cam)

    for ob, start_z, speed in [(jup, -15, 16), (eur, 125, 32), (gan, -40, 24)]:
        ob.rotation_euler = (0, 0, math.radians(start_z)); ob.keyframe_insert("rotation_euler", frame=1)
        ob.rotation_euler = (0, 0, math.radians(start_z + speed)); ob.keyframe_insert("rotation_euler", frame=168)
        set_bezier(ob)

    render_shot(scene, "B2_cycles_jupiter_moons", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# SLICE C1 V3: TRUE 3D CYCLES EUROPA WEDGE CUTAWAY (ZERO UV STRETCHING + REAL 4K CRACKED ICE + GLOWING MAGMA CORE)
# Uses dedicated Boolean-cutter cross-section shaders so exterior shows real 4K Europa ice & interior cuts show pure 3D rock/ocean/ice!
# ==============================================================================
def build_C1_europa_cutaway(mode):
    scene = setup_cycles_gpu(samples=128 if mode == "stills" else 56)
    add_starfield_world(scene, density=380.0, strength=0.45)

    def make_cut_mat(name, col1, col2, rough, bump_str, noise_scale, emit_str=0.0, trans=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = rough
        if trans > 0:
            bs.inputs["Transmission Weight"].default_value = trans
            bs.inputs["IOR"].default_value = 1.333
        gn = nt.nodes.new("ShaderNodeNewGeometry")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale; ns.inputs["Detail"].default_value = 10.0; ns.inputs["Roughness"].default_value = 0.65
        nt.links.new(gn.outputs["Position"], ns.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.28; cr.color_ramp.elements[0].color = (*col1, 1.0)
        cr.color_ramp.elements[1].position = 0.74; cr.color_ramp.elements[1].color = (*col2, 1.0)
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.04
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        if emit_str > 0:
            nt.links.new(cr.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = emit_str
        return m

    # Exterior 4K NASA Europa ice crust material
    m_ice_ext = bpy.data.materials.new("M_Europa_Ext4K"); m_ice_ext.use_nodes = True
    nt = m_ice_ext.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.42; bs.inputs["Specular IOR Level"].default_value = 0.16
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(f"{ASSETS}/europa_color_4k.jpg")
    nt.links.new(ti.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.22; bp.inputs["Distance"].default_value = 0.015
    nt.links.new(ti.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])

    # Clean 3D procedural cross-section materials (ZERO UV stretching!)
    m_ice_cut    = make_cut_mat("M_Cut_IceShell",   (0.68, 0.84, 0.96), (0.94, 0.98, 1.0),  0.25, 0.18, 12.0, emit_str=0.06)
    m_ocean      = make_cut_mat("M_Cut_SubOcean",   (0.015, 0.24, 0.62),(0.06, 0.56, 0.92), 0.08, 0.06,  6.5, emit_str=0.32, trans=0.35)
    m_mantle     = make_cut_mat("M_Cut_RockMantle", (0.16, 0.11, 0.08), (0.38, 0.24, 0.15), 0.88, 0.55,  8.5)
    m_core       = make_cut_mat("M_Cut_MagmaCore",  (0.75, 0.12, 0.02), (1.0,  0.76, 0.24), 0.35, 0.25,  4.8, emit_str=4.2)

    def make_cut_shell(name, rad, ext_mat, cut_mat, cut=True):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=140, ring_count=100, radius=rad, location=(0,0,0))
        ob = bpy.context.active_object; ob.name = name
        bpy.ops.object.shade_smooth()
        ob.data.materials.append(ext_mat)
        if cut:
            # Separate cutter carrying ONLY cut_mat so Boolean assigns cut_mat strictly to the sliced flat walls!
            bpy.ops.mesh.primitive_cube_add(size=6.0, location=(3.0, -3.0, 3.0))
            cut_obj = bpy.context.active_object; cut_obj.name = name + "_Cutter"
            cut_obj.data.materials.append(cut_mat)
            cut_obj.hide_render = True; cut_obj.hide_viewport = True
            ob.data.materials.append(cut_mat)
            b = ob.modifiers.new("WedgeCut", 'BOOLEAN')
            b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.object = cut_obj
        return ob

    s_ice = make_cut_shell("Europa_IceCrust",    2.58, m_ice_ext, m_ice_cut, cut=True)
    s_ice.rotation_euler = (0, 0, math.radians(125))  # Face richest criss-cross lineae toward camera!
    make_cut_shell("Europa_SubOcean",    2.32, m_ocean,   m_ocean,   cut=True)
    make_cut_shell("Europa_RockyMantle", 1.72, m_mantle,  m_mantle,  cut=True)
    make_cut_shell("Europa_HotCore",     0.90, m_core,    m_core,    cut=False)

    aim_sun(scene, "Sun_Cut", from_pos=(-12.0, -9.0, 7.5), to_pos=(0, 0, 0), energy=6.5, angle_deg=0.8)
    fd = bpy.data.lights.new("Fill_Wedge", type='AREA')
    fd.energy = 80.0; fd.size = 5.5; fd.color = (0.82, 0.92, 1.0)
    fo = bpy.data.objects.new("Fill_Wedge", fd); scene.collection.objects.link(fo)
    fo.location = (5.4, -5.8, 4.4)
    fo.rotation_euler = (Vector((0,0,0)) - fo.location).to_track_quat('-Z', 'Y').to_euler()

    cam = make_cam(scene, "Cam_Cutaway", (4.9, -7.2, 3.5), (0.05, 0.0, 0.0), lens=46.0)
    cam.location = (4.9, -7.2, 3.5); cam.keyframe_insert("location", frame=1)
    cam.location = (3.6, -6.1, 2.7); cam.keyframe_insert("location", frame=168)
    set_bezier(cam)

    render_shot(scene, "C1_cycles_europa_3d_cutaway", hero_frame=84, f_start=1, f_end=168, mode=mode)

# ==============================================================================
# SLICE C2 V3: LUNAR SOUTH POLE BASE ON REAL NASA REGOLITH (SUBDIV-3 HABITATS + VIEWPORTS + BOULDERS + EARTH IN SKY)
# ==============================================================================
def build_C2_lunar_base_surface(mode):
    scene = setup_cycles_gpu(samples=128 if mode == "stills" else 56)
    add_starfield_world(scene, density=440.0, strength=0.38)
    random.seed(42)

    dem = np.load(f"{ASSETS}/shackleton_real_dem_400.npy")
    ny, nx = dem.shape
    mesh = bpy.data.meshes.new("SM_LunarBaseGround")
    ground = bpy.data.objects.new("SM_LunarBaseGround", mesh)
    scene.collection.objects.link(ground)
    bm = bmesh.new()
    size = 82.0
    bmesh.ops.create_grid(bm, x_segments=220, y_segments=220, size=size * 0.5)
    half = size * 0.5
    for v in bm.verts:
        u = (v.co.x + half) / size; w = (v.co.y + half) / size
        ix = min(nx - 1, max(0, int(round(u * (nx - 1)))))
        iy = min(ny - 1, max(0, int(round(w * (ny - 1)))))
        d_pad = math.hypot(v.co.x - 1.0, v.co.y - 6.0)
        pad_blend = min(1.0, max(0.0, (d_pad - 7.0) / 8.0))
        hill = (float(dem[iy, ix]) - 0.46) * 5.8 * pad_blend
        v.co.z = hill
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()

    # Pure cool charcoal-gray lunar regolith dust (zero brown sand tint!)
    mg = bpy.data.materials.new("M_Regolith_V3"); mg.use_nodes = True
    nt = mg.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.96; bs.inputs["Specular IOR Level"].default_value = 0.05
    gn = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.4; n1.inputs["Detail"].default_value = 12.0; n1.inputs["Roughness"].default_value = 0.72
    n2 = nt.nodes.new("ShaderNodeTexVoronoi"); n2.inputs["Scale"].default_value = 3.2
    nt.links.new(gn.outputs["Position"], n1.inputs["Vector"])
    nt.links.new(gn.outputs["Position"], n2.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = (0.09, 0.095, 0.102, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.21, 0.215, 0.224, 1.0)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'MULTIPLY_ADD'; mh.inputs[1].default_value = 0.28
    nt.links.new(n2.outputs["Distance"], mh.inputs[0]); nt.links.new(n1.outputs["Fac"], mh.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.68; bp.inputs["Distance"].default_value = 0.14
    nt.links.new(mh.outputs["Value"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    ground.data.materials.append(mg)

    def pbr_mat(name, col, met, rough, emit=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1.0)
        b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rough
        if emit > 0:
            b.inputs["Emission Color"].default_value = (*col, 1.0)
            b.inputs["Emission Strength"].default_value = emit
        return m

    m_ceramic = pbr_mat("M_SinteredCeramic", (0.76, 0.77, 0.79), 0.08, 0.66)
    m_frame   = pbr_mat("M_TitaniumFrame",   (0.18, 0.20, 0.23), 0.84, 0.34)
    m_aluminum= pbr_mat("M_BrushedAlum",     (0.68, 0.70, 0.74), 0.90, 0.26)
    m_gold    = pbr_mat("M_KaptonGold",      (0.86, 0.60, 0.12), 0.94, 0.24)
    m_win     = pbr_mat("M_CabinWindow",     (1.0,  0.76, 0.42), 0.0,  0.12, emit=3.2)
    m_beacon  = pbr_mat("M_RedBeacon",       (1.0,  0.14, 0.08), 0.0,  0.10, emit=6.5)

    # Solar cell grid shader for South Pole vertical towers
    m_solar = bpy.data.materials.new("M_TowerSolar"); m_solar.use_nodes = True
    st = m_solar.node_tree; sb = st.nodes.get("Principled BSDF")
    sb.inputs["Metallic"].default_value = 0.48; sb.inputs["Roughness"].default_value = 0.14
    sg = st.nodes.new("ShaderNodeTexCoord")
    br = st.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Color1"].default_value = (0.02, 0.06, 0.18, 1.0)
    br.inputs["Color2"].default_value = (0.03, 0.08, 0.24, 1.0)
    br.inputs["Mortar"].default_value = (0.62, 0.68, 0.76, 1.0)
    br.inputs["Scale"].default_value = 14.0; br.inputs["Mortar Size"].default_value = 0.03
    st.links.new(sg.outputs["Object"], br.inputs["Vector"])
    st.links.new(br.outputs["Color"], sb.inputs["Base Color"])

    # 3 High-Detail Geodesic Subdiv-3 Lunar Domes with discrete recessed amber cabin windows (NO giant white neon belt!)
    for (dx, dy, rad) in [(-2.9, 5.4, 1.75), (1.9, 6.8, 2.30), (5.9, 4.7, 1.48)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=rad * 1.12, depth=0.60, location=(dx, dy, -0.15))
        bpy.context.active_object.data.materials.append(m_frame)

        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rad, location=(dx, dy, 0.05))
        dome = bpy.context.active_object; dome.scale = (1.0, 1.0, 0.65)
        bpy.ops.object.shade_smooth()
        dome.data.materials.append(m_ceramic)

        ribs = dome.copy(); ribs.data = dome.data.copy(); scene.collection.objects.link(ribs)
        ribs.scale = (1.008, 1.008, 0.656)
        wf = ribs.modifiers.new("Ribs", 'WIREFRAME'); wf.thickness = 0.032
        ribs.data.materials.clear(); ribs.data.materials.append(m_frame)

        # Discrete recessed rectangular observation viewports around the camera-facing arc!
        for ang_deg in [-135, -108, -80, -52, -25]:
            ang = math.radians(ang_deg)
            wx = dx + math.cos(ang) * (rad * 0.94)
            wy = dy + math.sin(ang) * (rad * 0.94)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(wx, wy, 0.48), rotation=(0, 0, ang))
            fr = bpy.context.active_object; fr.scale = (0.14, 0.42, 0.24)
            fr.data.materials.append(m_frame)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(wx + math.cos(ang)*0.03, wy + math.sin(ang)*0.03, 0.48), rotation=(0, 0, ang))
            gl = bpy.context.active_object; gl.scale = (0.11, 0.34, 0.16)
            gl.data.materials.append(m_win)

        # Subtle comms mast + tiny red aviation beacon on dome apex
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.03, depth=0.9, location=(dx, dy, rad*0.65 + 0.45))
        bpy.context.active_object.data.materials.append(m_aluminum)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.055, location=(dx, dy, rad*0.65 + 0.92))
        bpy.context.active_object.data.materials.append(m_beacon)

    # Pressurized corridor + Gold Kapton airlock collar between Domes 1 & 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.44, depth=4.7, location=(-0.5, 6.1, 0.56), rotation=(math.radians(90), 0, math.radians(-73)))
    bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_ceramic)
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.52, depth=0.85, location=(-0.5, 6.1, 0.56), rotation=(math.radians(90), 0, math.radians(-73)))
    bpy.ops.object.shade_smooth(); bpy.context.active_object.data.materials.append(m_gold)

    # Grounded South Pole Vertical Solar Towers angled cleanly 38 deg to catch sunlight & show cell grid!
    for (sx, sy) in [(-6.0, 9.2), (-4.4, 10.6), (8.0, 8.8), (9.5, 7.6)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.40, depth=0.45, location=(sx, sy, 0.02))
        bpy.context.active_object.data.materials.append(m_frame)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.065, depth=4.8, location=(sx, sy, 2.3))
        bpy.context.active_object.data.materials.append(m_aluminum)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, sy, 3.65))
        pan = bpy.context.active_object
        pan.scale = (1.35, 0.05, 2.25)
        pan.rotation_euler = (0, 0, math.radians(-38))
        pan.data.materials.append(m_solar)

    # Scattered realistic angular lunar rocks & boulders seated into regolith casting long crisp shadows!
    for _ in range(22):
        rx = random.uniform(-6.5, 8.5)
        ry = random.uniform(-2.0, 4.2)
        if math.hypot(rx + 2.9, ry - 5.4) < 2.6 or math.hypot(rx - 1.9, ry - 6.8) < 3.1:
            continue
        rr = random.uniform(0.08, 0.28)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rr, location=(rx, ry, rr * 0.42))
        rock = bpy.context.active_object
        rock.scale = (random.uniform(0.7, 1.4), random.uniform(0.7, 1.4), random.uniform(0.45, 0.85))
        rock.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
        rock.data.materials.append(mg)

    # Blue Marble Earth framed cleanly in upper-right pitch-black lunar sky!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=2.6, location=(9.2, 42.0, 10.2))
    earth = bpy.context.active_object; bpy.ops.object.shade_smooth()
    me = bpy.data.materials.new("M_EarthSky_V3"); me.use_nodes = True
    et = me.node_tree; bse = et.nodes.get("Principled BSDF"); bse.inputs["Roughness"].default_value = 0.65
    tie = et.nodes.new("ShaderNodeTexImage"); tie.image = bpy.data.images.load(f"{ASSETS}/earth_2k.jpg")
    et.links.new(tie.outputs["Color"], bse.inputs["Base Color"])
    # Subtle pale blue atmospheric Fresnel limb on Earth
    lw = et.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25
    cr = et.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.60; cr.color_ramp.elements[0].color = (0,0,0,1)
    cr.color_ramp.elements[1].position = 0.98; cr.color_ramp.elements[1].color = (0.35, 0.68, 1.0, 1)
    et.links.new(lw.outputs["Facing"], cr.inputs["Fac"])
    et.links.new(cr.outputs["Color"], bse.inputs["Emission Color"])
    bse.inputs["Emission Strength"].default_value = 0.45
    earth.data.materials.append(me)

    aim_sun(scene, "Sun_Base", from_pos=(-26.0, -9.0, 5.8), to_pos=(1.0, 6.2, 0.5), energy=8.2, angle_deg=0.53)

    target = bpy.data.objects.new("BaseTarget", None); target.location = (1.4, 6.0, 1.5)
    scene.collection.objects.link(target)
    cam = make_cam(scene, "Cam_Base", (-1.8, -6.2, 2.7), (1.4, 6.0, 1.5), lens=34.0, dof_dist=13.0, fstop=5.0)
    track_to(cam, target)

    cam.location = (-1.8, -6.2, 2.7); cam.keyframe_insert("location", frame=1)
    cam.location = (2.4,  -8.2, 4.1); cam.keyframe_insert("location", frame=168)
    set_bezier(cam)

    render_shot(scene, "C2_cycles_lunar_base_surface", hero_frame=84, f_start=1, f_end=168, mode=mode)

print(f"=== RUNNING BLENDER CYCLES V3 GPU PIPELINE ({MODE}) ===")
if MODE != "stills_v3_only":
    build_A1_moon_terminator(MODE)
build_A2_shackleton_real_dem("stills" if MODE == "stills_v3_only" else MODE)
build_B1_nasa_lro_flyby("stills" if MODE == "stills_v3_only" else MODE)
build_B2_jupiter_system("stills" if MODE == "stills_v3_only" else MODE)
build_C1_europa_cutaway("stills" if MODE == "stills_v3_only" else MODE)
build_C2_lunar_base_surface("stills" if MODE == "stills_v3_only" else MODE)
print(f"=== BLENDER CYCLES V3 ({MODE}) COMPLETE! ===")
'''

with open(bpy_path, "w") as f:
    f.write(bpy_src)

subprocess.run([BLENDER_BIN, "-b", "-P", bpy_path, "--", MODE], check=True)
print("=== V3 RUN COMPLETE ===")
