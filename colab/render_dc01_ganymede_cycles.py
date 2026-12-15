"""
Dizzy Cosmos DC-01 (Ganymede) Master Blender 4.3.2 Cycles GPU OptiX Cinema Rig (Colab Pro+ A100/L4).
Usage:
  python3 render_dc01_ganymede_cycles.py stills   # Picture-First 1080p still gate (5 hero stills -> /content/dc01_ganymede_stills.zip)
  python3 render_dc01_ganymede_cycles.py videos   # Full 5-shot 1080p24 cinema clips (-> /content/dc01_ganymede_videos.zip)

5 Bespoke Ganymede Cycles GPU Shots (Zero plastic rings, soft Fresnel-feathered volumetric UV auroras):
  1. Gan_01_TerminatorApproach  (336f = 14.0s @ 24fps): 70mm orbital push-in across Galileo Regio & Uruk Sulcus with 14K Jupiter behind
  2. Gan_02_PolarAuroraGlow     (336f = 14.0s @ 24fps): Polar limb glide with soft feathered shimmering UV blue-violet auroral curtains
  3. Gan_03_MagnetosphereFlyby  (336f = 14.0s @ 24fps): Official NASA Voyager/Galileo-class .glb probe skimming past Ganymede through cyan dipole wisps
  4. Gan_04_Cutaway3D           (360f = 15.0s @ 24fps): Raytraced 3D 90-degree wedge cutaway revealing stacked oceans, Ice III/V/VI & glowing iron core
  5. Gan_05_JuicePolarOrbit     (336f = 14.0s @ 24fps): Polar orbital pullback over cratered Ganymede limb with sunlit Jupiter rising in deep black void
"""
import os
import subprocess
import sys
import zipfile

MODE = sys.argv[1] if len(sys.argv) > 1 else "stills"
WORK = "/content/dc01_gan_work"
ASSETS = os.path.join(WORK, "assets")
BLENDER_BIN = "/content/blender-4.3.2-linux-x64/blender"
OUT_ROOT = "/content/dc01_gan_out"
OUT_STILLS = os.path.join(OUT_ROOT, "stills")
OUT_VIDEOS = os.path.join(OUT_ROOT, "videos")
ZIP_STILLS = "/content/dc01_ganymede_stills.zip"
ZIP_VIDEOS = "/content/dc01_ganymede_videos.zip"

for d in (WORK, ASSETS, OUT_STILLS, OUT_VIDEOS):
    os.makedirs(d, exist_ok=True)

if not os.path.exists(BLENDER_BIN):
    print(">>> Installing Blender 4.3.2 Linux x64 ...", flush=True)
    tb = "/content/blender-4.3.2-linux-x64.tar.xz"
    subprocess.run(["curl", "-s", "-L", "-f", "-o", tb, "https://download.blender.org/release/Blender4.3/blender-4.3.2-linux-x64.tar.xz"], check=True)
    subprocess.run(["tar", "-xf", tb, "-C", "/content"], check=True)
    os.remove(tb)

DOWNLOADS = [
    ("jupiter_14k_cassini_juno.jpg", "https://upload.wikimedia.org/wikipedia/commons/6/6b/Jupiter_map_by_Askaniy.jpg"),
    ("ganymede_usgs_4k.jpg", "https://raw.githubusercontent.com/goldisgold1/yt-animation-factory/niche/dizzy-cosmos/studio/public/spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg"),
    ("Voyager_Probe.glb", "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/Voyager%20Probe%20(A)/Voyager%20Probe%20(A).glb"),
]
for fn, url in DOWNLOADS:
    dst = os.path.join(ASSETS, fn)
    if not os.path.exists(dst) or os.path.getsize(dst) < 50000:
        print(f">>> Downloading {fn} ...", flush=True)
        subprocess.run(["curl", "-s", "-L", "-f", "-A", "DizzyCosmosResearch/1.0", "-o", dst, url], check=True)
        print(f"    Saved {fn}: {os.path.getsize(dst):,} bytes", flush=True)

bpy_path = os.path.join(WORK, "render_dc01_ganymede_bpy.py")
bpy_src = r'''
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector

ASSETS = "/content/dc01_gan_work/assets"
OUT_STILLS = "/content/dc01_gan_out/stills"
OUT_VIDEOS = "/content/dc01_gan_out/videos"
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "stills"


def fix_terminator(obj, val=0.12):
    if hasattr(obj, "cycles"):
        if hasattr(obj.cycles, "shadow_terminator_geometry_offset"):
            obj.cycles.shadow_terminator_geometry_offset = val
        if hasattr(obj.cycles, "shadow_terminator_shading_offset"):
            obj.cycles.shadow_terminator_shading_offset = val


def setup_scene(samples=96, exposure=0.22, glare_thresh=0.95, glare_mix=-0.62):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    is_vid = (samples < 64)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025 if is_vid else 0.010
    scene.cycles.use_denoising = True
    scene.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    if hasattr(scene.cycles, "denoising_use_gpu"):
        scene.cycles.denoising_use_gpu = True
    if hasattr(scene.render, "use_persistent_data"):
        scene.render.use_persistent_data = True
    scene.cycles.max_bounces = 4
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 3.0
    scene.render.use_motion_blur = False
    scene.render.fps = 24
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - High Contrast'
    scene.view_settings.exposure = exposure

    prefs = bpy.context.preferences.addons['cycles'].preferences
    gpu_ok = False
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
            gpu_ok = True
            if backend == 'OPTIX':
                try:
                    scene.cycles.denoiser = 'OPTIX'
                except Exception:
                    pass
            print(f">>> GPU LOCKED ({backend}): {[d.name for d in matching]}", flush=True)
            break
    if not gpu_ok:
        raise RuntimeError("NO NVIDIA GPU DETECTED IN BLENDER CYCLES!")

    world = bpy.data.worlds.new("SpaceVoid")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.0, 0.0, 0.0, 1.0)
        bg.inputs[1].default_value = 0.0

    # Fog Glow compositor for authentic cinema bloom on UV auroras and sunlit horizons
    scene.use_nodes = True
    if hasattr(scene.render, "compositor_device"):
        scene.render.compositor_device = 'GPU'
    ct = scene.node_tree
    ct.nodes.clear()
    rl = ct.nodes.new("CompositorNodeRLayers")
    gl = ct.nodes.new("CompositorNodeGlare")
    gl.glare_type = 'FOG_GLOW'
    gl.quality = 'LOW' if is_vid else 'HIGH'
    gl.threshold = glare_thresh
    gl.mix = glare_mix
    gl.size = 7
    comp = ct.nodes.new("CompositorNodeComposite")
    ct.links.new(rl.outputs["Image"], gl.inputs["Image"])
    ct.links.new(gl.outputs["Image"], comp.inputs["Image"])
    return scene


def make_cam(scene, loc, target, lens=60.0):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 2000.0
    co = bpy.data.objects.new("Cam", cd)
    scene.collection.objects.link(co)
    co.location = loc
    tgt = bpy.data.objects.new("CamTarget", None)
    scene.collection.objects.link(tgt)
    tgt.location = target
    tr = co.constraints.new('TRACK_TO')
    tr.target = tgt
    tr.track_axis = 'TRACK_NEGATIVE_Z'
    tr.up_axis = 'UP_Y'
    scene.camera = co
    return co, tgt


def add_sun(scene, direction, energy=6.5, color=(1.0, 0.97, 0.92)):
    ld = bpy.data.lights.new("Sun", type='SUN')
    ld.energy = energy
    ld.color = color
    ld.angle = math.radians(0.53)
    lo = bpy.data.objects.new("Sun", ld)
    scene.collection.objects.link(lo)
    lo.rotation_euler = (-Vector(direction).normalized()).to_track_quat('-Z', 'Y').to_euler()
    return lo


def build_ganymede_mat(name="M_Ganymede", bump_strength=0.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.86
    bs.inputs["Specular IOR Level"].default_value = 0.08
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(f"{ASSETS}/ganymede_usgs_4k.jpg")
    bc = nt.nodes.new("ShaderNodeBrightContrast")
    bc.inputs["Bright"].default_value = -0.02
    bc.inputs["Contrast"].default_value = 0.16
    nt.links.new(ti.outputs["Color"], bc.inputs["Color"])
    nt.links.new(bc.outputs["Color"], bs.inputs["Base Color"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_strength
    bp.inputs["Distance"].default_value = 0.025
    nt.links.new(ti.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def build_jupiter_mat(name="M_Jupiter"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.90
    bs.inputs["Specular IOR Level"].default_value = 0.02
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(f"{ASSETS}/jupiter_14k_cassini_juno.jpg")
    gm = nt.nodes.new("ShaderNodeGamma")
    gm.inputs["Gamma"].default_value = 1.45
    nt.links.new(ti.outputs["Color"], gm.inputs["Color"])
    nt.links.new(gm.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def add_soft_uv_aurora_curtain(scene, parent_obj, radius=2.0, pole_sign=1.0, phase_offset=0.0):
    """
    Soft, feathered, wispy UV blue-violet polar aurora curtain (ZERO hard plastic torus!).
    Built as an open tapered cylinder shell at 40-52 deg latitude with vertical noise rays
    and smooth Gaussian vertical fade to 0.0 alpha at both top and bottom edges.
    """
    bm = bmesh.new()
    segs = 128
    rings = 16
    lat_base = math.radians(44.0)
    r_base = radius * math.cos(lat_base) * 1.008
    z_base = pole_sign * radius * math.sin(lat_base) * 1.004
    curtain_h = radius * 0.24

    uv_layer = bm.loops.layers.uv.new("UVMap")
    grid = []
    for j in range(rings + 1):
        v_frac = j / rings
        r_j = r_base * (1.0 + 0.085 * v_frac)
        z_j = z_base + pole_sign * curtain_h * v_frac
        row = []
        for i in range(segs):
            u_frac = i / segs
            ang = u_frac * 2.0 * math.pi
            wobble = 0.035 * math.sin(3.0 * ang + phase_offset) + 0.02 * math.cos(7.0 * ang)
            rr = r_j * (1.0 + wobble)
            row.append(bm.verts.new((rr * math.cos(ang), rr * math.sin(ang), z_j)))
        grid.append(row)

    for j in range(rings):
        for i in range(segs):
            ni = (i + 1) % segs
            f = bm.faces.new((grid[j][i], grid[j][ni], grid[j + 1][ni], grid[j + 1][i]))
            f.smooth = True
            u0, u1 = i / segs, (i + 1) / segs
            v0, v1 = j / rings, (j + 1) / rings
            f.loops[0][uv_layer].uv = (u0, v0)
            f.loops[1][uv_layer].uv = (u1, v0)
            f.loops[2][uv_layer].uv = (u1, v1)
            f.loops[3][uv_layer].uv = (u0, v1)

    me = bpy.data.meshes.new("AuroraCurtain")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(f"Aurora_{'N' if pole_sign > 0 else 'S'}", me)
    scene.collection.objects.link(obj)
    obj.visible_shadow = False
    obj.parent = parent_obj

    mat = bpy.data.materials.new("M_SoftUVAurora")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trn = nt.nodes.new("ShaderNodeBsdfTransparent")
    emi = nt.nodes.new("ShaderNodeEmission")
    emi.inputs["Strength"].default_value = 3.8

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Vertical soft feather envelope: 0 at v<=0.08, peak at v=0.38, smooth 0 at v>=0.95
    v_ramp = nt.nodes.new("ShaderNodeValToRGB")
    v_ramp.color_ramp.interpolation = 'B_SPLINE'
    v_ramp.color_ramp.elements[0].position = 0.08
    v_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    v_ramp.color_ramp.elements[1].position = 0.96
    v_ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    e1 = v_ramp.color_ramp.elements.new(0.36)
    e1.color = (1.0, 1.0, 1.0, 1.0)
    e2 = v_ramp.color_ramp.elements.new(0.68)
    e2.color = (0.38, 0.38, 0.38, 1.0)
    nt.links.new(sep.outputs["Y"], v_ramp.inputs["Fac"])

    # Color gradient from Cerenkov cyan at bottom to UV violet at top
    c_ramp = nt.nodes.new("ShaderNodeValToRGB")
    c_ramp.color_ramp.elements[0].position = 0.12
    c_ramp.color_ramp.elements[0].color = (0.10, 0.88, 1.0, 1.0)
    c_ramp.color_ramp.elements[1].position = 0.85
    c_ramp.color_ramp.elements[1].color = (0.48, 0.22, 1.0, 1.0)
    nt.links.new(sep.outputs["Y"], c_ramp.inputs["Fac"])
    nt.links.new(c_ramp.outputs["Color"], emi.inputs["Color"])

    # Fine vertical ray filaments via stretched noise along U
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (28.0, 0.55, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    n_ramp = nt.nodes.new("ShaderNodeMapRange")
    n_ramp.interpolation_type = 'SMOOTHSTEP'
    n_ramp.inputs["From Min"].default_value = 0.38
    n_ramp.inputs["From Max"].default_value = 0.74
    nt.links.new(ns.outputs["Fac"], n_ramp.inputs["Value"])

    # Soft grazing-angle fade so curtain silhouettes never show hard mesh edges
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    f_inv = nt.nodes.new("ShaderNodeMath")
    f_inv.operation = 'SUBTRACT'
    f_inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], f_inv.inputs[1])

    # Multiply vertical envelope * ray filaments * grazing softness * 0.36 opacity
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = 'MULTIPLY'
    nt.links.new(v_ramp.outputs["Color"], m1.inputs[0])
    nt.links.new(n_ramp.outputs["Result"], m1.inputs[1])
    m1b = nt.nodes.new("ShaderNodeMath")
    m1b.operation = 'MULTIPLY'
    nt.links.new(m1.outputs["Value"], m1b.inputs[0])
    nt.links.new(f_inv.outputs["Value"], m1b.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = 'MULTIPLY'
    m2.inputs[1].default_value = 0.36
    nt.links.new(m1b.outputs["Value"], m2.inputs[0])

    nt.links.new(m2.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(trn.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emi.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    obj.data.materials.append(mat)
    return obj


def add_dipole_wisps(scene, parent_obj, radius=2.0):
    """Delicate translucent cyan magnetic dipole arcs in Cycles."""
    mat = bpy.data.materials.new("M_DipoleWisp")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trn = nt.nodes.new("ShaderNodeBsdfTransparent")
    emi = nt.nodes.new("ShaderNodeEmission")
    emi.inputs["Color"].default_value = (0.10, 0.88, 1.0, 1.0)
    emi.inputs["Strength"].default_value = 2.0
    mix.inputs["Fac"].default_value = 0.14
    nt.links.new(trn.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emi.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

    for L in [3.8, 5.4]:
        for a in range(8):
            phi = (a / 8.0) * 2.0 * math.pi
            cd = bpy.data.curves.new(f"Dip_{L}_{a}", 'CURVE')
            cd.dimensions = '3D'
            cd.bevel_depth = 0.004
            cd.bevel_resolution = 4
            sp = cd.splines.new('POLY')
            pts = []
            for i in range(65):
                lat = -math.pi * 0.42 + (i / 64.0) * math.pi * 0.84
                r = L * (math.cos(lat) ** 2)
                if r < radius * 0.92:
                    continue
                pts.append((r * math.cos(lat) * math.cos(phi), r * math.cos(lat) * math.sin(phi), r * math.sin(lat)))
            if len(pts) < 4:
                continue
            sp.points.add(len(pts) - 1)
            for idx, p in enumerate(pts):
                sp.points[idx].co = (p[0], p[1], p[2], 1.0)
            co = bpy.data.objects.new(f"Dip_{L}_{a}", cd)
            scene.collection.objects.link(co)
            co.visible_shadow = False
            co.data.materials.append(mat)
            co.parent = parent_obj


def render_output(scene, slug, n_frames, still_frame):
    if MODE == "stills":
        scene.frame_set(still_frame)
        scene.render.image_settings.file_format = 'PNG'
        scene.render.filepath = os.path.join(OUT_STILLS, f"{slug}_still.png")
        bpy.ops.render.render(write_still=True)
        print(f"[STILL OK] {slug}", flush=True)
    else:
        scene.frame_start = 1
        scene.frame_end = n_frames
        scene.render.image_settings.file_format = 'FFMPEG'
        scene.render.ffmpeg.format = 'MPEG4'
        scene.render.ffmpeg.codec = 'H264'
        scene.render.ffmpeg.constant_rate_factor = 'HIGH'
        scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
        scene.render.filepath = os.path.join(OUT_VIDEOS, f"{slug}_1080p24.mp4")
        bpy.ops.render.render(animation=True)
        print(f"[VIDEO OK] {slug}", flush=True)


def shot_01_terminator():
    scene = setup_scene(samples=28 if MODE == "videos" else 96, exposure=0.22)
    add_sun(scene, (1.0, -0.35, 0.25), energy=6.2)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=120, radius=2.0, location=(0, 0, 0))
    gan = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fix_terminator(gan)
    gan.data.materials.append(build_ganymede_mat("M_Gan01", 0.48))

    # Distant giant Jupiter crescent in background
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=96, radius=14.0, location=(-15.5, 28.0, 2.5))
    jup = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fix_terminator(jup)
    jup.data.materials.append(build_jupiter_mat("M_JupBg01"))

    gan.rotation_euler = (0.08, 0.0, -0.55)
    gan.keyframe_insert("rotation_euler", frame=1)
    gan.rotation_euler = (0.08, 0.0, 0.12)
    gan.keyframe_insert("rotation_euler", frame=240)

    cam, _ = make_cam(scene, (0.9, -7.8, 0.55), (0.0, 0.0, 0.0), lens=62.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.55, -5.85, 0.25)
    cam.keyframe_insert("location", frame=240)
    render_output(scene, "Gan_01_TerminatorApproach", 240, 120)


def shot_02_polar_aurora():
    scene = setup_scene(samples=28 if MODE == "videos" else 96, exposure=0.20, glare_thresh=0.75, glare_mix=-0.45)
    add_sun(scene, (1.0, 0.15, 0.05), energy=5.8)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=120, radius=2.0, location=(0, 0, 0))
    gan = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fix_terminator(gan)
    gan.data.materials.append(build_ganymede_mat("M_Gan02", 0.45))

    aur_n = add_soft_uv_aurora_curtain(scene, gan, 2.0, 1.0, 0.0)
    add_soft_uv_aurora_curtain(scene, gan, 2.0, -1.0, 1.4)

    # Gentle 2.0-deg rocking of aurora oval matching Hubble Saur et al. 2015
    for f in [1, 60, 120, 180, 240]:
        deg = 2.0 * math.sin((f / 240.0) * 2.0 * math.pi)
        aur_n.rotation_euler = (math.radians(deg), 0.0, f * 0.002)
        aur_n.keyframe_insert("rotation_euler", frame=f)

    gan.rotation_euler = (0.0, 0.0, -0.25)
    gan.keyframe_insert("rotation_euler", frame=1)
    gan.rotation_euler = (0.0, 0.0, 0.35)
    gan.keyframe_insert("rotation_euler", frame=240)

    cam, _ = make_cam(scene, (-1.8, -5.4, 2.15), (0.35, 0.0, 0.72), lens=58.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.25, -4.65, 1.75)
    cam.keyframe_insert("location", frame=240)
    render_output(scene, "Gan_02_PolarAuroraGlow", 240, 120)


def shot_03_magnetosphere_flyby():
    scene = setup_scene(samples=28 if MODE == "videos" else 96, exposure=0.22, glare_thresh=0.80, glare_mix=-0.50)
    add_sun(scene, (1.0, -0.40, 0.30), energy=6.4)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=120, radius=2.0, location=(0, 0, 0))
    gan = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fix_terminator(gan)
    gan.data.materials.append(build_ganymede_mat("M_Gan03", 0.42))
    add_soft_uv_aurora_curtain(scene, gan, 2.0, 1.0, 0.3)
    add_soft_uv_aurora_curtain(scene, gan, 2.0, -1.0, 2.1)
    add_dipole_wisps(scene, gan, 2.0)

    # Import official NASA Voyager Probe .glb flying past magnetopause
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{ASSETS}/Voyager_Probe.glb")
    imported = [o for o in bpy.data.objects if o not in before]
    probe_root = bpy.data.objects.new("ProbeRoot", None)
    scene.collection.objects.link(probe_root)
    for o in imported:
        if o.parent is None:
            o.parent = probe_root
    probe_root.scale = (0.52, 0.52, 0.52)
    probe_root.rotation_euler = (0.35, 0.45, -0.5)
    probe_root.location = (-2.1, -4.8, -0.45)
    probe_root.keyframe_insert("location", frame=1)
    probe_root.location = (1.4, -4.4, 0.65)
    probe_root.keyframe_insert("location", frame=240)

    gan.rotation_euler = (0.05, 0.0, -0.15)
    gan.keyframe_insert("rotation_euler", frame=1)
    gan.rotation_euler = (0.05, 0.0, 0.45)
    gan.keyframe_insert("rotation_euler", frame=240)

    cam, _ = make_cam(scene, (-0.8, -9.2, 1.45), (0.0, 0.0, 0.0), lens=50.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.65, -7.8, 0.85)
    cam.keyframe_insert("location", frame=240)
    render_output(scene, "Gan_03_MagnetosphereFlyby", 240, 120)


def shot_04_cutaway_3d():
    """True raytraced 3D 90-degree wedge cutaway of Ganymede's stacked oceans & molten-iron core."""
    scene = setup_scene(samples=28 if MODE == "videos" else 96, exposure=0.26, glare_thresh=0.85, glare_mix=-0.55)
    add_sun(scene, (0.85, -0.65, 0.45), energy=6.0)
    # Soft fill light inside cutaway cavity so layered oceans gleam cleanly
    ld = bpy.data.lights.new("CutawayFill", type='POINT')
    ld.energy = 120.0
    ld.color = (0.35, 0.85, 1.0)
    lo = bpy.data.objects.new("CutawayFill", ld)
    scene.collection.objects.link(lo)
    lo.location = (1.8, -2.2, 1.4)

    def make_shell(name, radius, mat, cut=True, offset=0.0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=radius, location=(0, 0, 0))
        o = bpy.context.active_object
        o.name = name
        bpy.ops.object.shade_smooth()
        o.data.materials.append(mat)
        if cut:
            bpy.ops.mesh.primitive_cube_add(size=5.0, location=(2.5 - offset, -2.5 + offset, 2.5 - offset))
            c = bpy.context.active_object
            c.name = f"Cutter_{name}"
            mod = o.modifiers.new("Cut", 'BOOLEAN')
            mod.operation = 'DIFFERENCE'
            mod.object = c
            mod.solver = 'EXACT'
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier="Cut")
            bpy.data.objects.remove(c, do_unlink=True)
        return o

    def simple_mat(name, col, rough=0.35, emit_col=None, emit_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bs = m.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (*col, 1.0)
        bs.inputs["Roughness"].default_value = rough
        if emit_col and emit_str > 0:
            bs.inputs["Emission Color"].default_value = (*emit_col, 1.0)
            bs.inputs["Emission Strength"].default_value = emit_str
        return m

    root = bpy.data.objects.new("CutawayRoot", None)
    scene.collection.objects.link(root)

    shells = [
        ("OuterCrust", 2.00, build_ganymede_mat("M_CutCrust", 0.35), True, 0.032),
        ("Ocean1", 1.84, simple_mat("M_Ocean1", (0.04, 0.42, 0.92), 0.12, (0.08, 0.72, 1.0), 0.45), True, 0.024),
        ("HighPressIce", 1.62, simple_mat("M_HP_Ice", (0.65, 0.85, 0.96), 0.25), True, 0.016),
        ("Ocean2", 1.46, simple_mat("M_Ocean2", (0.03, 0.58, 0.88), 0.14, (0.10, 0.82, 1.0), 0.55), True, 0.008),
        ("SilicateMantle", 1.24, simple_mat("M_Mantle", (0.28, 0.22, 0.19), 0.85), True, 0.000),
        ("IronCore", 0.62, simple_mat("M_Core", (1.0, 0.42, 0.06), 0.25, (1.0, 0.48, 0.08), 1.65), False, 0.0),
    ]
    for nm, r, mt, do_cut, off in shells:
        sh = make_shell(nm, r, mt, cut=do_cut, offset=off)
        sh.parent = root

    root.rotation_euler = (0.12, 0.0, -0.35)
    root.keyframe_insert("rotation_euler", frame=1)
    root.rotation_euler = (0.12, 0.0, 0.15)
    root.keyframe_insert("rotation_euler", frame=240)

    cam, _ = make_cam(scene, (2.2, -6.9, 2.2), (0.0, 0.0, 0.0), lens=54.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (1.6, -5.6, 1.6)
    cam.keyframe_insert("location", frame=240)
    render_output(scene, "Gan_04_Cutaway3D", 240, 120)


def shot_05_juice_orbit():
    scene = setup_scene(samples=28 if MODE == "videos" else 96, exposure=0.22)
    add_sun(scene, (1.0, -0.25, 0.20), energy=6.3)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=120, radius=2.0, location=(0, 0, 0))
    gan = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fix_terminator(gan)
    gan.data.materials.append(build_ganymede_mat("M_Gan05", 0.45))

    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=96, radius=16.0, location=(17.0, 32.0, -3.5))
    jup = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fix_terminator(jup)
    jup.data.materials.append(build_jupiter_mat("M_JupBg05"))

    # Glowing amber polar orbit path for ESA JUICE 2034
    bpy.ops.curve.primitive_bezier_circle_add(radius=2.55, location=(0, 0, 0))
    orb = bpy.context.active_object
    orb.data.resolution_u = 64
    orb.rotation_euler = (math.radians(82), math.radians(15), 0)
    orb.data.bevel_depth = 0.010
    m_orb = bpy.data.materials.new("M_JuiceArc")
    m_orb.use_nodes = True
    nt = m_orb.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emi = nt.nodes.new("ShaderNodeEmission")
    emi.inputs["Color"].default_value = (1.0, 0.72, 0.0, 1.0)
    emi.inputs["Strength"].default_value = 3.2
    nt.links.new(emi.outputs["Emission"], out.inputs["Surface"])
    orb.data.materials.append(m_orb)
    orb.visible_shadow = False

    gan.rotation_euler = (0.04, 0.0, 0.25)
    gan.keyframe_insert("rotation_euler", frame=1)
    gan.rotation_euler = (0.04, 0.0, 0.85)
    gan.keyframe_insert("rotation_euler", frame=240)

    cam, _ = make_cam(scene, (-1.1, -6.4, 0.9), (0.2, 0.0, 0.0), lens=54.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-2.2, -8.2, 1.4)
    cam.keyframe_insert("location", frame=240)
    render_output(scene, "Gan_05_JuicePolarOrbit", 240, 120)


if __name__ == "__main__":
    shot_01_terminator()
    shot_02_polar_aurora()
    shot_03_magnetosphere_flyby()
    shot_04_cutaway_3d()
    shot_05_juice_orbit()
'''

with open(bpy_path, "w", encoding="utf-8") as f:
    f.write(bpy_src)

print(f">>> Running Blender 4.3.2 Cycles GPU ({MODE}) ...", flush=True)
subprocess.run([BLENDER_BIN, "-b", "--python", bpy_path, "--", MODE], check=True)

if MODE == "stills":
    with zipfile.ZipFile(ZIP_STILLS, "w", zipfile.ZIP_DEFLATED) as zf:
        for fn in sorted(os.listdir(OUT_STILLS)):
            zf.write(os.path.join(OUT_STILLS, fn), fn)
    print(f">>> PACKED STILLS ZIP: {ZIP_STILLS} ({os.path.getsize(ZIP_STILLS):,} bytes)", flush=True)
else:
    with zipfile.ZipFile(ZIP_VIDEOS, "w", zipfile.ZIP_DEFLATED) as zf:
        for fn in sorted(os.listdir(OUT_VIDEOS)):
            zf.write(os.path.join(OUT_VIDEOS, fn), fn)
    print(f">>> PACKED VIDEOS ZIP: {ZIP_VIDEOS} ({os.path.getsize(ZIP_VIDEOS):,} bytes)", flush=True)
