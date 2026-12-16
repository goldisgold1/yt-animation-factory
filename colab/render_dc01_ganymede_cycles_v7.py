"""
Dizzy Cosmos DC-01 v7 (Ganymede) Upgraded Blender 4.3.2 Cycles GPU OptiX Cinema Rig (Colab Pro+ A100/L4).
Usage:
  python3 render_dc01_ganymede_cycles_v7.py stills   # Picture-First 1080p still gate (6 hero stills -> /content/dc01_v7_stills.zip)
  python3 render_dc01_ganymede_cycles_v7.py videos   # Full 6-shot 1080p24 cinema clips (-> /content/dc01_v7_videos.zip)

6 Upgraded & Brand-New Cycles GPU Cinema Shots (9.5/10 Space Race Parity):
  1. Gan_02_PolarAuroraGlow        (264f = 11.0s @ 24fps): Multi-layered feathered volumetric 3D polar aurora curtains (zero hard bottom edge)
  2. Gan_03_MagnetosphereFlyby     (264f = 11.0s @ 24fps): Translucent Fresnel bow-shock + fading gossamer dipole sheets + close foreground NASA probe
  3. Gan_04_Cutaway3D              (264f = 11.0s @ 24fps): Dark chiaroscuro multi-decker club-sandwich cutaway (sapphire oceans, Voronoi Ice III/V/VI, basalt mantle, glowing iron-snow dynamo core)
  4. Gan_06_UrukSulcusRidgeFlyover (264f = 11.0s @ 24fps): Low grazing-sun orbital flyover across 700m displaced Uruk Sulcus grooved tectonic ice ridges
  5. Gan_07_DeepIceAbyss           (264f = 11.0s @ 24fps): Pitch-black subsurface seafloor hydrothermal vents beneath dark sapphire high-pressure ice caverns
  6. Jup_05_GalileanPinpricksDark  (264f = 11.0s @ 24fps): Wide eclipsed 14K Jupiter crescent with 4 sunlit Galilean moons lined up as crisp pinpricks in vacuum black
"""
import os
import subprocess
import sys
import zipfile

MODE = sys.argv[1] if len(sys.argv) > 1 else "stills"
WORK = "/content/dc01_v7_work"
ASSETS = os.path.join(WORK, "assets")
BLENDER_BIN = "/content/blender-4.3.2-linux-x64/blender"
OUT_ROOT = "/content/dc01_v7_out"
OUT_STILLS = os.path.join(OUT_ROOT, "stills")
OUT_VIDEOS = os.path.join(OUT_ROOT, "videos")
ZIP_STILLS = "/content/dc01_v7_stills.zip"
ZIP_VIDEOS = "/content/dc01_v7_videos.zip"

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

bpy_path = os.path.join(WORK, "render_dc01_v7_bpy.py")
bpy_src = r'''
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector

ASSETS = "/content/dc01_v7_work/assets"
OUT_STILLS = "/content/dc01_v7_out/stills"
OUT_VIDEOS = "/content/dc01_v7_out/videos"
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "stills"


def fix_terminator(obj, val=0.14):
    if hasattr(obj, "cycles"):
        if hasattr(obj.cycles, "shadow_terminator_geometry_offset"):
            obj.cycles.shadow_terminator_geometry_offset = val
        if hasattr(obj.cycles, "shadow_terminator_shading_offset"):
            obj.cycles.shadow_terminator_shading_offset = val


def setup_scene(samples=96, exposure=0.18, glare_thresh=0.95, glare_mix=-0.60, bounces=6):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    is_vid = (samples < 64)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.022 if is_vid else 0.010
    scene.cycles.use_denoising = True
    scene.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    if hasattr(scene.cycles, "denoising_use_gpu"):
        scene.cycles.denoising_use_gpu = True
    if hasattr(scene.render, "use_persistent_data"):
        scene.render.use_persistent_data = True
    scene.cycles.max_bounces = bounces
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.volume_bounces = 2
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 3.5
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
    cd.clip_start = 0.02
    cd.clip_end = 2500.0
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


def add_sun(scene, direction, energy=6.5, color=(1.0, 0.97, 0.92), angle_deg=0.53):
    ld = bpy.data.lights.new("Sun", type='SUN')
    ld.energy = energy
    ld.color = color
    ld.angle = math.radians(angle_deg)
    lo = bpy.data.objects.new("Sun", ld)
    scene.collection.objects.link(lo)
    lo.rotation_euler = (-Vector(direction).normalized()).to_track_quat('-Z', 'Y').to_euler()
    return lo


def build_ganymede_mat(name="M_Ganymede", bump_strength=0.46, dark_bias=-0.04):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.87
    bs.inputs["Specular IOR Level"].default_value = 0.07
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(f"{ASSETS}/ganymede_usgs_4k.jpg")
    bc = nt.nodes.new("ShaderNodeBrightContrast")
    bc.inputs["Bright"].default_value = dark_bias
    bc.inputs["Contrast"].default_value = 0.20
    nt.links.new(ti.outputs["Color"], bc.inputs["Color"])
    nt.links.new(bc.outputs["Color"], bs.inputs["Base Color"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_strength
    bp.inputs["Distance"].default_value = 0.024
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
    gm.inputs["Gamma"].default_value = 1.48
    nt.links.new(ti.outputs["Color"], gm.inputs["Color"])
    nt.links.new(gm.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def add_cinematic_aurora_oval(scene, parent_obj, radius=2.0, pole_sign=1.0, phase_offset=0.0, intensity=1.0):
    """
    True photoreal multi-layered curved geomagnetic polar aurora veil (ZERO flat cylinder band!).
    Three nested thin curved field-aligned shells hugging latitudes 52-66 deg, with:
    - Curved radial flare following dipole field lines out from the spherical surface
    - True smooth Gaussian/bell vertical fade to 0.000 at both bottom (v=0) and top (v=1)
    - Grazing-angle Fresnel emphasis (brightest along curved limb tangents, gossamer face-on)
    - High-frequency animated vertical plasma curtain streaks
    """
    group_root = bpy.data.objects.new(f"AuroraOval_{'N' if pole_sign > 0 else 'S'}", None)
    scene.collection.objects.link(group_root)
    group_root.parent = parent_obj

    layer_configs = [
        (53.0, 0.22, 0.22 * intensity, 1.0, 0.0),
        (59.0, 0.28, 0.16 * intensity, 1.35, 1.7),
        (65.0, 0.24, 0.12 * intensity, 0.85, 3.1),
    ]

    for li, (lat_deg, h_frac, alpha_scale, ray_mult, ph) in enumerate(layer_configs):
        bm = bmesh.new()
        segs = 160
        rings = 24
        lat0 = math.radians(lat_deg)
        uv_layer = bm.loops.layers.uv.new("UVMap")
        grid = []
        for j in range(rings + 1):
            v = j / rings
            # Follow curved dipole arc rising cleanly from spherical limb
            alt = radius * (0.004 + h_frac * (v ** 1.15))
            # Latitude bends gently outward as altitude rises
            lat_j = lat0 - math.radians(4.5 * (v ** 1.4))
            r_surf = (radius + alt) * math.cos(lat_j)
            z_surf = pole_sign * (radius + alt) * math.sin(lat_j)
            row = []
            for i in range(segs):
                u = i / segs
                ang = u * 2.0 * math.pi
                # Organic folded ribbon wave (like real Hubble/ISS polar auroral curtains!)
                fold = (
                    0.048 * math.sin(3.0 * ang + phase_offset + ph)
                    + 0.032 * math.cos(5.0 * ang - ph * 0.7)
                    + 0.018 * math.sin(11.0 * ang + phase_offset * 1.4)
                ) * (0.35 + 0.65 * v)
                rr = r_surf * (1.0 + fold)
                row.append(bm.verts.new((rr * math.cos(ang), rr * math.sin(ang), z_surf)))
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

        me = bpy.data.meshes.new(f"AuroraShell_{pole_sign}_{li}")
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new(f"AuroraShell_{'N' if pole_sign > 0 else 'S'}_{li}", me)
        scene.collection.objects.link(obj)
        obj.visible_shadow = False
        obj.parent = group_root

        mat = bpy.data.materials.new(f"M_AuroraVelvet_{pole_sign}_{li}")
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        add_sh = nt.nodes.new("ShaderNodeAddShader")
        trn = nt.nodes.new("ShaderNodeBsdfTransparent")
        emi = nt.nodes.new("ShaderNodeEmission")

        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

        # Smooth feather at bottom (0.0 -> 0.24) and long wispy tail at top (0.30 -> 0.98) -> ZERO sharp edge!
        v_ramp = nt.nodes.new("ShaderNodeValToRGB")
        v_ramp.color_ramp.interpolation = 'B_SPLINE'
        v_ramp.color_ramp.elements[0].position = 0.00
        v_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        v_ramp.color_ramp.elements[1].position = 0.98
        v_ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
        e0 = v_ramp.color_ramp.elements.new(0.06)
        e0.color = (0.02, 0.02, 0.02, 1.0)
        e1 = v_ramp.color_ramp.elements.new(0.24)
        e1.color = (1.0, 1.0, 1.0, 1.0)
        e2 = v_ramp.color_ramp.elements.new(0.55)
        e2.color = (0.34, 0.34, 0.34, 1.0)
        e3 = v_ramp.color_ramp.elements.new(0.80)
        e3.color = (0.08, 0.08, 0.08, 1.0)
        nt.links.new(sep.outputs["Y"], v_ramp.inputs["Fac"])

        # Authentic UV oxygen aurora color gradient: deep sapphire -> electric cyan -> upper violet
        c_ramp = nt.nodes.new("ShaderNodeValToRGB")
        c_ramp.color_ramp.elements[0].position = 0.08
        c_ramp.color_ramp.elements[0].color = (0.06, 0.72, 1.0, 1.0)
        c_ramp.color_ramp.elements[1].position = 0.82
        c_ramp.color_ramp.elements[1].color = (0.42, 0.16, 1.0, 1.0)
        ec = c_ramp.color_ramp.elements.new(0.38)
        ec.color = (0.14, 0.92, 1.0, 1.0)
        nt.links.new(sep.outputs["Y"], c_ramp.inputs["Fac"])
        nt.links.new(c_ramp.outputs["Color"], emi.inputs["Color"])

        # Delicate fine vertical plasma curtain striations (stretched high-freq U noise + large patch modulation)
        mp_fine = nt.nodes.new("ShaderNodeMapping")
        mp_fine.inputs["Scale"].default_value = (44.0 * ray_mult, 0.32, 1.0)
        nt.links.new(tc.outputs["UV"], mp_fine.inputs["Vector"])
        ns_fine = nt.nodes.new("ShaderNodeTexNoise")
        ns_fine.inputs["Scale"].default_value = 3.0
        ns_fine.inputs["Detail"].default_value = 6.0
        ns_fine.inputs["Roughness"].default_value = 0.55
        nt.links.new(mp_fine.outputs["Vector"], ns_fine.inputs["Vector"])
        fine_rng = nt.nodes.new("ShaderNodeMapRange")
        fine_rng.interpolation_type = 'SMOOTHSTEP'
        fine_rng.inputs["From Min"].default_value = 0.34
        fine_rng.inputs["From Max"].default_value = 0.74
        nt.links.new(ns_fine.outputs["Fac"], fine_rng.inputs["Value"])

        # Azimuthal broken-arc clumping (so aurora forms glowing arcs, not a solid uniform ring!)
        mp_arc = nt.nodes.new("ShaderNodeMapping")
        mp_arc.inputs["Scale"].default_value = (3.5, 0.25, 1.0)
        nt.links.new(tc.outputs["UV"], mp_arc.inputs["Vector"])
        ns_arc = nt.nodes.new("ShaderNodeTexNoise")
        ns_arc.inputs["Scale"].default_value = 2.2
        ns_arc.inputs["Detail"].default_value = 3.0
        nt.links.new(mp_arc.outputs["Vector"], ns_arc.inputs["Vector"])
        arc_rng = nt.nodes.new("ShaderNodeMapRange")
        arc_rng.interpolation_type = 'SMOOTHSTEP'
        arc_rng.inputs["From Min"].default_value = 0.28
        arc_rng.inputs["From Max"].default_value = 0.70
        nt.links.new(ns_arc.outputs["Fac"], arc_rng.inputs["Value"])

        # True additive transparency using Emission Strength * (v_ramp * fine * arc * limb_boost)
        # Note: AddShader(Transparent, Emission) produces 100% physical volumetric optical emission with ZERO dark cutout silhouette!
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.45
        limb_map = nt.nodes.new("ShaderNodeMapRange")
        limb_map.inputs["From Min"].default_value = 0.0
        limb_map.inputs["From Max"].default_value = 1.0
        limb_map.inputs["To Min"].default_value = 0.35
        limb_map.inputs["To Max"].default_value = 1.65
        nt.links.new(lw.outputs["Facing"], limb_map.inputs["Value"])

        m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'
        nt.links.new(v_ramp.outputs["Color"], m1.inputs[0])
        nt.links.new(fine_rng.outputs["Result"], m1.inputs[1])
        m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'
        nt.links.new(m1.outputs["Value"], m2.inputs[0])
        nt.links.new(arc_rng.outputs["Result"], m2.inputs[1])
        m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'
        nt.links.new(m2.outputs["Value"], m3.inputs[0])
        nt.links.new(limb_map.outputs["Result"], m3.inputs[1])
        m4 = nt.nodes.new("ShaderNodeMath"); m4.operation = 'MULTIPLY'
        m4.inputs[1].default_value = 2.4 * alpha_scale
        nt.links.new(m3.outputs["Value"], m4.inputs[0])

        nt.links.new(m4.outputs["Value"], emi.inputs["Strength"])
        nt.links.new(trn.outputs["BSDF"], add_sh.inputs[0])
        nt.links.new(emi.outputs["Emission"], add_sh.inputs[1])
        nt.links.new(add_sh.outputs["Shader"], out.inputs["Surface"])
        obj.data.materials.append(mat)

    return group_root


def add_cinematic_magnetosphere(scene, parent_obj, radius=2.0):
    """
    Photoreal volumetric-look Ganymede magnetosphere:
    1. Translucent Fresnel^3 parabolic bow-shock plasma veil (glowing only along sweeping edges!)
    2. Gossamer fading dipole plasma ribbons with radial distance fade (ZERO solid wireframe tubes!)
    """
    # 1. Translucent parabolic bow-shock shell around Jupiter-facing side (-X / -Y side)
    bm = bmesh.new()
    segs = 96
    rings = 40
    grid = []
    for j in range(rings + 1):
        v = j / rings
        # Parabolic dome nose at x = -3.85 opening softly toward +x = +4.2
        r_ring = 4.4 * math.sin(v * math.pi * 0.56)
        x_val = -3.85 + 7.6 * (v ** 1.55)
        row = []
        for i in range(segs):
            ang = (i / segs) * 2.0 * math.pi
            row.append(bm.verts.new((x_val, r_ring * math.cos(ang), r_ring * math.sin(ang))))
        grid.append(row)
    for j in range(rings):
        for i in range(segs):
            ni = (i + 1) % segs
            f = bm.faces.new((grid[j][i], grid[j][ni], grid[j + 1][ni], grid[j + 1][i]))
            f.smooth = True
    me = bpy.data.meshes.new("BowShockShell")
    bm.to_mesh(me)
    bm.free()
    bs_obj = bpy.data.objects.new("BowShockVeil", me)
    scene.collection.objects.link(bs_obj)
    bs_obj.visible_shadow = False
    bs_obj.parent = parent_obj

    m_bs = bpy.data.materials.new("M_BowShockVeil")
    m_bs.use_nodes = True
    nt = m_bs.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    add_sh = nt.nodes.new("ShaderNodeAddShader")
    trn = nt.nodes.new("ShaderNodeBsdfTransparent")
    emi = nt.nodes.new("ShaderNodeEmission")
    emi.inputs["Color"].default_value = (0.12, 0.72, 1.0, 1.0)

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.28
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.2
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])

    # Fade smoothly out toward trailing +X tail so no hard open edge is ever visible
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    tail_fade = nt.nodes.new("ShaderNodeMapRange")
    tail_fade.interpolation_type = 'SMOOTHSTEP'
    tail_fade.inputs["From Min"].default_value = 3.6
    tail_fade.inputs["From Max"].default_value = -2.2
    tail_fade.inputs["To Min"].default_value = 0.0
    tail_fade.inputs["To Max"].default_value = 1.0
    nt.links.new(sep.outputs["X"], tail_fade.inputs["Value"])

    # Subtle plasma stream noise
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.8
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    n_map = nt.nodes.new("ShaderNodeMapRange")
    n_map.inputs["From Min"].default_value = 0.30
    n_map.inputs["From Max"].default_value = 0.78
    n_map.inputs["To Min"].default_value = 0.25
    n_map.inputs["To Max"].default_value = 1.0
    nt.links.new(ns.outputs["Fac"], n_map.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'
    nt.links.new(pw.outputs["Value"], m1.inputs[0])
    nt.links.new(tail_fade.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(n_map.outputs["Result"], m2.inputs[1])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = 0.95
    nt.links.new(m2.outputs["Value"], m3.inputs[0])

    nt.links.new(m3.outputs["Value"], emi.inputs["Strength"])
    nt.links.new(trn.outputs["BSDF"], add_sh.inputs[0])
    nt.links.new(emi.outputs["Emission"], add_sh.inputs[1])
    nt.links.new(add_sh.outputs["Shader"], out.inputs["Surface"])
    bs_obj.data.materials.append(m_bs)

    # 2. Gossamer distance-fading additive plasma dipole field filaments (24 fine curved arcs)
    m_dip = bpy.data.materials.new("M_DipoleGossamer")
    m_dip.use_nodes = True
    nt2 = m_dip.node_tree
    nt2.nodes.clear()
    out2 = nt2.nodes.new("ShaderNodeOutputMaterial")
    add2 = nt2.nodes.new("ShaderNodeAddShader")
    trn2 = nt2.nodes.new("ShaderNodeBsdfTransparent")
    emi2 = nt2.nodes.new("ShaderNodeEmission")
    emi2.inputs["Color"].default_value = (0.16, 0.85, 1.0, 1.0)

    # Fade brightness smoothly away from poles using Object distance from origin
    tc2 = nt2.nodes.new("ShaderNodeTexCoord")
    vm = nt2.nodes.new("ShaderNodeVectorMath"); vm.operation = 'LENGTH'
    nt2.links.new(tc2.outputs["Object"], vm.inputs[0])
    dist_fade = nt2.nodes.new("ShaderNodeMapRange")
    dist_fade.interpolation_type = 'SMOOTHSTEP'
    dist_fade.inputs["From Min"].default_value = 5.0
    dist_fade.inputs["From Max"].default_value = 2.05
    dist_fade.inputs["To Min"].default_value = 0.05
    dist_fade.inputs["To Max"].default_value = 0.72
    nt2.links.new(vm.outputs["Value"], dist_fade.inputs["Value"])

    nt2.links.new(dist_fade.outputs["Result"], emi2.inputs["Strength"])
    nt2.links.new(trn2.outputs["BSDF"], add2.inputs[0])
    nt2.links.new(emi2.outputs["Emission"], add2.inputs[1])
    nt2.links.new(add2.outputs["Shader"], out2.inputs["Surface"])

    for L, count, thick in [(3.3, 12, 0.0045), (4.6, 12, 0.0032)]:
        for a in range(count):
            phi = (a / count) * 2.0 * math.pi + (0.13 if L > 4.0 else 0.0)
            cd = bpy.data.curves.new(f"DipG_{L}_{a}", 'CURVE')
            cd.dimensions = '3D'
            cd.bevel_depth = thick
            cd.bevel_resolution = 3
            sp = cd.splines.new('POLY')
            pts = []
            for i in range(73):
                lat = -math.pi * 0.43 + (i / 72.0) * math.pi * 0.86
                r = L * (math.cos(lat) ** 2)
                if r < radius * 0.96:
                    continue
                # Slight downstream magnetotail push along +X
                px = r * math.cos(lat) * math.cos(phi)
                py = r * math.cos(lat) * math.sin(phi)
                pz = r * math.sin(lat)
                if px > 0:
                    px *= 1.18
                else:
                    px *= 0.88
                pts.append((px, py, pz))
            if len(pts) < 4:
                continue
            sp.points.add(len(pts) - 1)
            for idx, p in enumerate(pts):
                sp.points[idx].co = (p[0], p[1], p[2], 1.0)
            co = bpy.data.objects.new(f"DipG_{L}_{a}", cd)
            scene.collection.objects.link(co)
            co.visible_shadow = False
            co.data.materials.append(m_dip)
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


def shot_02_polar_aurora_v7():
    scene = setup_scene(samples=28 if MODE == "videos" else 96, exposure=0.14, glare_thresh=0.65, glare_mix=-0.42)
    add_sun(scene, (1.0, 0.18, 0.08), energy=5.8)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=128, radius=2.0, location=(0, 0, 0))
    gan = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fix_terminator(gan)
    gan.data.materials.append(build_ganymede_mat("M_Gan02_v7", 0.48, -0.05))

    aur_n = add_cinematic_aurora_oval(scene, gan, 2.0, 1.0, 0.0, intensity=1.15)
    add_cinematic_aurora_oval(scene, gan, 2.0, -1.0, 1.4, intensity=0.85)

    # Subtle blue-violet polar aurora bounce grazing the dark polar craters
    ld = bpy.data.lights.new("PolarAuroraBounce", type='POINT')
    ld.energy = 24.0
    ld.color = (0.18, 0.62, 1.0)
    ld.shadow_soft_size = 0.8
    lo = bpy.data.objects.new("PolarAuroraBounce", ld)
    scene.collection.objects.link(lo)
    lo.location = (-0.5, -0.7, 2.55)
    lo.parent = gan

    # Subtle 2.0-deg rocking of aurora oval (Hubble Saur et al. 2015)
    for f in [1, 66, 132, 198, 264]:
        deg = 2.0 * math.sin((f / 264.0) * 2.0 * math.pi)
        aur_n.rotation_euler = (math.radians(deg), 0.0, f * 0.0028)
        aur_n.keyframe_insert("rotation_euler", frame=f)

    gan.rotation_euler = (0.04, 0.0, -0.25)
    gan.keyframe_insert("rotation_euler", frame=1)
    gan.rotation_euler = (0.04, 0.0, 0.30)
    gan.keyframe_insert("rotation_euler", frame=264)

    cam, _ = make_cam(scene, (-1.9, -5.6, 2.25), (0.28, 0.0, 0.78), lens=58.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.35, -4.85, 1.85)
    cam.keyframe_insert("location", frame=264)
    render_output(scene, "Gan_02_PolarAuroraGlow", 264, 132)


def shot_03_magnetosphere_flyby_v7():
    scene = setup_scene(samples=28 if MODE == "videos" else 96, exposure=0.14, glare_thresh=0.68, glare_mix=-0.45)
    add_sun(scene, (1.0, -0.35, 0.25), energy=6.2)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=128, radius=2.0, location=(0, 0, 0))
    gan = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fix_terminator(gan)
    gan.data.materials.append(build_ganymede_mat("M_Gan03_v7", 0.45, -0.05))
    add_cinematic_aurora_oval(scene, gan, 2.0, 1.0, 0.2, intensity=0.95)
    add_cinematic_aurora_oval(scene, gan, 2.0, -1.0, 2.0, intensity=0.80)
    add_cinematic_magnetosphere(scene, gan, 2.0)

    # Close hero foreground NASA spacecraft skimming right past the glowing bow shock
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{ASSETS}/Voyager_Probe.glb")
    imported = [o for o in bpy.data.objects if o not in before]
    probe_root = bpy.data.objects.new("ProbeRoot", None)
    scene.collection.objects.link(probe_root)
    for o in imported:
        if o.parent is None:
            o.parent = probe_root
    probe_root.scale = (0.95, 0.95, 0.95)
    probe_root.rotation_euler = (0.28, 0.52, -0.62)
    probe_root.location = (-2.35, -5.05, -0.35)
    probe_root.keyframe_insert("location", frame=1)
    probe_root.location = (0.45, -4.55, 0.35)
    probe_root.keyframe_insert("location", frame=264)

    gan.rotation_euler = (0.06, 0.0, -0.18)
    gan.keyframe_insert("rotation_euler", frame=1)
    gan.rotation_euler = (0.06, 0.0, 0.36)
    gan.keyframe_insert("rotation_euler", frame=264)

    cam, _ = make_cam(scene, (-1.2, -8.8, 1.35), (-0.15, 0.0, 0.0), lens=50.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.35, -7.45, 0.75)
    cam.keyframe_insert("location", frame=264)
    render_output(scene, "Gan_03_MagnetosphereFlyby", 264, 132)


def shot_04_cutaway_3d_v7():
    """
    Dark chiaroscuro planetary interior cutaway modeled on The Space Race's textured planetary cutaway standard:
    - Deep sapphire textured liquid oceans (3 stacked multi-decker club-sandwich ocean layers!)
    - Crystalline Voronoi-bumped high-pressure Ice-III/V/VI shelves
    - Dark fractured volcanic basalt silicate rock mantle
    - Incandescent swirling molten iron-snow dynamo core casting warm orange GI light outward
    """
    scene = setup_scene(samples=32 if MODE == "videos" else 112, exposure=0.10, glare_thresh=0.80, glare_mix=-0.50, bounces=6)
    add_sun(scene, (0.90, -0.55, 0.35), energy=5.4)

    # Subtle deep oceanic specular rim accent (14W, NOT 120W flat blast!)
    ld = bpy.data.lights.new("SubsurfaceRim", type='POINT')
    ld.energy = 16.0
    ld.color = (0.18, 0.65, 1.0)
    ld.shadow_soft_size = 1.2
    lo = bpy.data.objects.new("SubsurfaceRim", ld)
    scene.collection.objects.link(lo)
    lo.location = (2.6, -2.8, 1.8)

    def make_textured_layer_mat(name, col_a, col_b, rough=0.4, bump_scale=12.0, bump_str=0.35, use_voronoi=False, emit_str=0.0, spec=0.35):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Specular IOR Level"].default_value = spec

        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = bump_scale
        ns.inputs["Detail"].default_value = 9.0
        ns.inputs["Roughness"].default_value = 0.62
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

        src_fac = ns.outputs["Fac"]
        if use_voronoi:
            vor = nt.nodes.new("ShaderNodeTexVoronoi")
            vor.feature = 'DISTANCE_TO_EDGE'
            vor.inputs["Scale"].default_value = bump_scale * 0.85
            nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = 'FLOAT'
            mx.inputs["Factor"].default_value = 0.45
            nt.links.new(ns.outputs["Fac"], mx.inputs["A"])
            nt.links.new(vor.outputs["Distance"], mx.inputs["B"])
            src_fac = mx.outputs["Result"]

        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (*col_a, 1.0)
        ramp.color_ramp.elements[1].position = 0.78
        ramp.color_ramp.elements[1].color = (*col_b, 1.0)
        nt.links.new(src_fac, ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])

        if emit_str > 0:
            nt.links.new(ramp.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = emit_str

        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        bp.inputs["Distance"].default_value = 0.025
        nt.links.new(src_fac, bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
        return m

    def make_shell(name, radius, mat, cut=True, offset=0.0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=120, ring_count=80, radius=radius, location=(0, 0, 0))
        o = bpy.context.active_object
        o.name = name
        bpy.ops.object.shade_smooth()
        fix_terminator(o, 0.08)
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

    root = bpy.data.objects.new("CutawayRoot", None)
    scene.collection.objects.link(root)

    # Stacked club-sandwich oceans + dense Voronoi Ice-III/V/VI + dark basalt mantle + molten iron-snow dynamo core
    m_crust = build_ganymede_mat("M_CutCrust_v7", 0.45, -0.05)
    m_ocean1 = make_textured_layer_mat("M_Ocean1_v7", (0.008, 0.065, 0.19), (0.02, 0.24, 0.56), rough=0.14, bump_scale=18.0, bump_str=0.22, emit_str=0.12, spec=0.75)
    m_ice3   = make_textured_layer_mat("M_Ice3_v7", (0.08, 0.18, 0.28), (0.28, 0.46, 0.58), rough=0.34, bump_scale=14.0, bump_str=0.45, use_voronoi=True, spec=0.45)
    m_ocean2 = make_textured_layer_mat("M_Ocean2_v7", (0.006, 0.09, 0.24), (0.03, 0.32, 0.64), rough=0.12, bump_scale=22.0, bump_str=0.24, emit_str=0.18, spec=0.80)
    m_ice6   = make_textured_layer_mat("M_Ice6_v7", (0.07, 0.13, 0.20), (0.20, 0.34, 0.46), rough=0.38, bump_scale=16.0, bump_str=0.52, use_voronoi=True, spec=0.40)
    m_ocean3 = make_textured_layer_mat("M_Ocean3_v7", (0.01, 0.16, 0.34), (0.06, 0.48, 0.78), rough=0.12, bump_scale=24.0, bump_str=0.25, emit_str=0.30, spec=0.85)
    m_mantle = make_textured_layer_mat("M_Mantle_v7", (0.035, 0.030, 0.028), (0.14, 0.115, 0.10), rough=0.86, bump_scale=15.0, bump_str=0.75, use_voronoi=True, spec=0.12)
    m_core   = make_textured_layer_mat("M_Core_v7", (0.28, 0.04, 0.005), (1.0, 0.48, 0.06), rough=0.28, bump_scale=8.5, bump_str=0.55, emit_str=3.8, spec=0.55)

    shells = [
        ("OuterCrust", 2.00, m_crust, True, 0.048),
        ("Ocean1",     1.86, m_ocean1, True, 0.040),
        ("IceIII_V",   1.70, m_ice3, True, 0.032),
        ("Ocean2",     1.56, m_ocean2, True, 0.024),
        ("IceVI",      1.42, m_ice6, True, 0.016),
        ("Ocean3Deep", 1.28, m_ocean3, True, 0.008),
        ("RockMantle", 1.16, m_mantle, True, 0.000),
        ("IronCore",   0.56, m_core, False, 0.0),
    ]
    for nm, r, mt, do_cut, off in shells:
        sh = make_shell(nm, r, mt, cut=do_cut, offset=off)
        sh.parent = root

    root.rotation_euler = (0.14, 0.0, -0.36)
    root.keyframe_insert("rotation_euler", frame=1)
    root.rotation_euler = (0.14, 0.0, 0.18)
    root.keyframe_insert("rotation_euler", frame=264)

    cam, _ = make_cam(scene, (2.35, -6.75, 2.25), (0.0, 0.0, 0.0), lens=55.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (1.70, -5.55, 1.65)
    cam.keyframe_insert("location", frame=264)
    render_output(scene, "Gan_04_Cutaway3D", 264, 132)


def shot_06_uruk_sulcus_ridge_flyover():
    """
    NEW UNIQUE SHOT: Low grazing-sun orbital flyover skimming across Ganymede's 700m displaced
    Uruk Sulcus grooved tectonic ice canyons cutting through dark ancient Galileo Regio craters!
    """
    scene = setup_scene(samples=28 if MODE == "videos" else 96, exposure=0.14, glare_thresh=1.1, glare_mix=-0.65)
    # Razor-low grazing sun casting dramatic 700m tectonic ridge shadows across the ice plain
    add_sun(scene, (0.96, 0.20, 0.14), energy=7.2)

    # High-res curved terrain patch (240x240 grid) displaced into parallel Uruk Sulcus ridges + ancient craters
    bm = bmesh.new()
    nx, ny = 240, 240
    size_x, size_y = 26.0, 32.0
    uv_layer = bm.loops.layers.uv.new("UVMap")
    verts = []
    for iy in range(ny + 1):
        v = iy / ny
        y = (v - 0.5) * size_y
        row = []
        for ix in range(nx + 1):
            u = ix / nx
            x = (u - 0.5) * size_x
            # Subtle planetary horizon curvature
            curve_z = -0.0085 * (x * x + (y - 4.0) ** 2)
            # Parallel tectonic fault ridges of Uruk Sulcus sweeping diagonally across right-center belt
            diag = x * 0.88 + y * 0.36
            belt_mask = max(0.0, min(1.0, 1.0 - abs(diag - 0.6) / 6.2))
            belt_mask = belt_mask * belt_mask * (3.0 - 2.0 * belt_mask)
            ridges = (
                0.38 * math.sin(diag * 3.1)
                + 0.22 * math.sin(diag * 6.8 + 0.7 * math.sin(y * 0.4))
                + 0.12 * math.cos(diag * 13.5 + y * 0.3)
            ) * belt_mask
            # Dark Galileo Regio rolling ancient cratered plateau outside the bright grooved belt
            crater1 = -0.32 * math.exp(-(((x + 5.8) ** 2 + (y + 2.5) ** 2) / 3.8)) + 0.14 * math.exp(-((math.hypot(x + 5.8, y + 2.5) - 2.2) ** 2) / 0.28)
            crater2 = -0.26 * math.exp(-(((x - 6.2) ** 2 + (y - 3.0) ** 2) / 2.8)) + 0.11 * math.exp(-((math.hypot(x - 6.2, y - 3.0) - 1.9) ** 2) / 0.22)
            crater3 = -0.18 * math.exp(-(((x + 3.2) ** 2 + (y - 6.5) ** 2) / 1.5)) + 0.08 * math.exp(-((math.hypot(x + 3.2, y - 6.5) - 1.35) ** 2) / 0.14)
            z = curve_z + ridges + crater1 + crater2 + crater3
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)

    for iy in range(ny):
        for ix in range(nx):
            f = bm.faces.new((verts[iy][ix], verts[iy][ix + 1], verts[iy + 1][ix + 1], verts[iy + 1][ix]))
            f.smooth = True
            u0, u1 = ix / nx, (ix + 1) / nx
            v0, v1 = iy / ny, (iy + 1) / ny
            f.loops[0][uv_layer].uv = (u0, v0)
            f.loops[1][uv_layer].uv = (u1, v0)
            f.loops[2][uv_layer].uv = (u1, v1)
            f.loops[3][uv_layer].uv = (u0, v1)

    me = bpy.data.meshes.new("UrukSulcusTerrain")
    bm.to_mesh(me)
    bm.free()
    terr = bpy.data.objects.new("UrukSulcusTerrain", me)
    scene.collection.objects.link(terr)

    # Blend dark ancient Galileo Regio regolith with bright icy Uruk Sulcus ridge crests using height + USGS map
    mat = bpy.data.materials.new("M_UrukSulcus")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.78
    bs.inputs["Specular IOR Level"].default_value = 0.18

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.2, 2.2, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(f"{ASSETS}/ganymede_usgs_4k.jpg")
    nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])

    # Highlight icy crests brighter blue-white while keeping troughs dark dusty clay
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    z_map = nt.nodes.new("ShaderNodeMapRange")
    z_map.interpolation_type = 'SMOOTHSTEP'
    z_map.inputs["From Min"].default_value = -0.35
    z_map.inputs["From Max"].default_value = 0.50
    nt.links.new(sep.outputs["Z"], z_map.inputs["Value"])

    col_mix = nt.nodes.new("ShaderNodeMix")
    col_mix.data_type = 'RGBA'
    col_mix.inputs["B"].default_value = (0.72, 0.80, 0.88, 1.0)
    nt.links.new(z_map.outputs["Result"], col_mix.inputs["Factor"])
    bc = nt.nodes.new("ShaderNodeBrightContrast")
    bc.inputs["Bright"].default_value = -0.10
    bc.inputs["Contrast"].default_value = 0.25
    nt.links.new(ti.outputs["Color"], bc.inputs["Color"])
    nt.links.new(bc.outputs["Color"], col_mix.inputs["A"])
    nt.links.new(col_mix.outputs["Result"], bs.inputs["Base Color"])

    # High-detail micro rock/ice bump
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.55
    bp.inputs["Distance"].default_value = 0.04
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    terr.data.materials.append(mat)

    # Distant giant Jupiter looming low on the pitch-black horizon
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=96, radius=14.0, location=(11.5, 42.0, 6.2))
    jup = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fix_terminator(jup)
    jup.data.materials.append(build_jupiter_mat("M_JupUruk"))

    cam, tgt = make_cam(scene, (-2.6, -12.2, 2.35), (0.8, 4.5, 0.1), lens=42.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)
    cam.location = (-0.8, -5.2, 1.75)
    tgt.location = (1.4, 11.0, 0.25)
    cam.keyframe_insert("location", frame=264)
    tgt.keyframe_insert("location", frame=264)
    render_output(scene, "Gan_06_UrukSulcusRidgeFlyover", 264, 132)


def shot_07_deep_ice_abyss():
    """
    NEW UNIQUE SHOT: Pitch-black subsurface ocean floor (1.5 GPa abyss) gliding over dark volcanic
    silicate rock seafloor with glowing geothermal mineral vents beneath towering dark translucent
    high-pressure Ice-VI ceiling formations.
    """
    scene = setup_scene(samples=32 if MODE == "videos" else 96, exposure=0.22, glare_thresh=0.55, glare_mix=-0.38, bounces=6)

    # Deep abyssal sapphire overhead light filtering faintly down through the dark sea
    ld_top = bpy.data.lights.new("AbyssTop", type='AREA')
    ld_top.energy = 140.0
    ld_top.size = 12.0
    ld_top.color = (0.04, 0.34, 0.78)
    lo_top = bpy.data.objects.new("AbyssTop", ld_top)
    scene.collection.objects.link(lo_top)
    lo_top.location = (0.0, 4.0, 8.5)

    # Dark volcanic silicate seafloor with glowing hydrothermal fissures
    bm = bmesh.new()
    nx, ny = 140, 140
    verts = []
    for iy in range(ny + 1):
        y = (iy / ny - 0.5) * 28.0
        row = []
        for ix in range(nx + 1):
            x = (ix / nx - 0.5) * 24.0
            # Central hydrothermal rift canyon + rocky chimneys
            canyon = -0.85 * math.exp(-(x * x) / 3.8)
            chim1 = 1.65 * math.exp(-((x + 0.6) ** 2 + (y - 2.0) ** 2) / 0.65)
            chim2 = 1.35 * math.exp(-((x - 1.4) ** 2 + (y - 5.5) ** 2) / 0.55)
            chim3 = 1.15 * math.exp(-((x + 1.8) ** 2 + (y - 8.2) ** 2) / 0.70)
            rough = 0.25 * math.sin(x * 1.4) * math.cos(y * 1.1) + 0.12 * math.sin(x * 3.7 + y * 2.9)
            z = -2.2 + canyon + chim1 + chim2 + chim3 + rough
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)
    for iy in range(ny):
        for ix in range(nx):
            f = bm.faces.new((verts[iy][ix], verts[iy][ix + 1], verts[iy + 1][ix + 1], verts[iy + 1][ix]))
            f.smooth = True
    me = bpy.data.meshes.new("Seafloor")
    bm.to_mesh(me)
    bm.free()
    floor = bpy.data.objects.new("Seafloor", me)
    scene.collection.objects.link(floor)

    m_floor = bpy.data.materials.new("M_AbyssFloor")
    m_floor.use_nodes = True
    nt = m_floor.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.025, 0.032, 0.042, 1.0)
    bs.inputs["Roughness"].default_value = 0.76
    bs.inputs["Specular IOR Level"].default_value = 0.25

    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs["Scale"].default_value = 1.8
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    # Faint geothermal orange glow strictly inside deep central rift cracks!
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    abs_x = nt.nodes.new("ShaderNodeMath"); abs_x.operation = 'ABSOLUTE'
    nt.links.new(sep.outputs["X"], abs_x.inputs[0])
    rift_m = nt.nodes.new("ShaderNodeMapRange")
    rift_m.inputs["From Min"].default_value = 2.6
    rift_m.inputs["From Max"].default_value = 0.2
    nt.links.new(abs_x.outputs["Value"], rift_m.inputs["Value"])

    crack_m = nt.nodes.new("ShaderNodeMapRange")
    crack_m.interpolation_type = 'SMOOTHSTEP'
    crack_m.inputs["From Min"].default_value = 0.08
    crack_m.inputs["From Max"].default_value = 0.0
    nt.links.new(vor.outputs["Distance"], crack_m.inputs["Value"])

    em_mul = nt.nodes.new("ShaderNodeMath"); em_mul.operation = 'MULTIPLY'
    nt.links.new(rift_m.outputs["Result"], em_mul.inputs[0])
    nt.links.new(crack_m.outputs["Result"], em_mul.inputs[1])
    em_sc = nt.nodes.new("ShaderNodeMath"); em_sc.operation = 'MULTIPLY'; em_sc.inputs[1].default_value = 4.2
    nt.links.new(em_mul.outputs["Value"], em_sc.inputs[0])

    bs.inputs["Emission Color"].default_value = (1.0, 0.36, 0.05, 1.0)
    nt.links.new(em_sc.outputs["Value"], bs.inputs["Emission Strength"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 6.5
    ns.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.72
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    floor.data.materials.append(m_floor)

    # Warm amber geothermal vent lights rising from the 3 chimneys + wispy rising mineral plumes
    vent_locs = [(-0.6, 2.0, -0.6), (1.4, 5.5, -0.8), (-1.8, 8.2, -1.0)]
    for vi, (vx, vy, vz) in enumerate(vent_locs):
        vl = bpy.data.lights.new(f"VentGlow_{vi}", type='POINT')
        vl.energy = 65.0
        vl.color = (1.0, 0.42, 0.08)
        vl.shadow_soft_size = 0.35
        vo = bpy.data.objects.new(f"VentGlow_{vi}", vl)
        scene.collection.objects.link(vo)
        vo.location = (vx, vy, vz + 0.35)

        # Translucent rising mineral plume cone
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.22, radius2=1.45, depth=4.6, location=(vx, vy, vz + 2.3))
        pl = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        pl.visible_shadow = False
        mp_mat = bpy.data.materials.new(f"M_Plume_{vi}")
        mp_mat.use_nodes = True
        pnt = mp_mat.node_tree
        pnt.nodes.clear()
        pout = pnt.nodes.new("ShaderNodeOutputMaterial")
        padd = pnt.nodes.new("ShaderNodeAddShader")
        ptrn = pnt.nodes.new("ShaderNodeBsdfTransparent")
        pemi = pnt.nodes.new("ShaderNodeEmission")
        ptc = pnt.nodes.new("ShaderNodeTexCoord")
        psep = pnt.nodes.new("ShaderNodeSeparateXYZ")
        pnt.links.new(ptc.outputs["Generated"], psep.inputs["Vector"])
        pcol = pnt.nodes.new("ShaderNodeValToRGB")
        pcol.color_ramp.elements[0].position = 0.0
        pcol.color_ramp.elements[0].color = (1.0, 0.45, 0.10, 1.0)
        pcol.color_ramp.elements[1].position = 0.65
        pcol.color_ramp.elements[1].color = (0.08, 0.55, 0.95, 1.0)
        pnt.links.new(psep.outputs["Z"], pcol.inputs["Fac"])
        pnt.links.new(pcol.outputs["Color"], pemi.inputs["Color"])

        pns = pnt.nodes.new("ShaderNodeTexNoise")
        pns.inputs["Scale"].default_value = 3.2
        pns.inputs["Detail"].default_value = 6.0
        pnt.links.new(ptc.outputs["Object"], pns.inputs["Vector"])
        pfall = pnt.nodes.new("ShaderNodeMapRange")
        pfall.interpolation_type = 'SMOOTHSTEP'
        pfall.inputs["From Min"].default_value = 0.95
        pfall.inputs["From Max"].default_value = 0.05
        pnt.links.new(psep.outputs["Z"], pfall.inputs["Value"])
        plw = pnt.nodes.new("ShaderNodeLayerWeight"); plw.inputs["Blend"].default_value = 0.45
        pinv = pnt.nodes.new("ShaderNodeMath"); pinv.operation = 'SUBTRACT'; pinv.inputs[0].default_value = 1.0
        pnt.links.new(plw.outputs["Facing"], pinv.inputs[1])

        pm1 = pnt.nodes.new("ShaderNodeMath"); pm1.operation = 'MULTIPLY'
        pnt.links.new(pfall.outputs["Result"], pm1.inputs[0])
        pnt.links.new(pns.outputs["Fac"], pm1.inputs[1])
        pm2 = pnt.nodes.new("ShaderNodeMath"); pm2.operation = 'MULTIPLY'
        pnt.links.new(pm1.outputs["Value"], pm2.inputs[0])
        pnt.links.new(pinv.outputs["Value"], pm2.inputs[1])
        pm3 = pnt.nodes.new("ShaderNodeMath"); pm3.operation = 'MULTIPLY'; pm3.inputs[1].default_value = 0.85
        pnt.links.new(pm2.outputs["Value"], pm3.inputs[0])

        pnt.links.new(pm3.outputs["Value"], pemi.inputs["Strength"])
        pnt.links.new(ptrn.outputs["BSDF"], padd.inputs[0])
        pnt.links.new(pemi.outputs["Emission"], padd.inputs[1])
        pnt.links.new(padd.outputs["Shader"], pout.inputs["Surface"])
        pl.data.materials.append(mp_mat)

    # Dark overhanging crystalline Ice-VI ceiling canopy across top frame
    bm2 = bmesh.new()
    v2 = []
    for iy in range(65):
        y = (iy / 64.0 - 0.5) * 28.0
        row = []
        for ix in range(65):
            x = (ix / 64.0 - 0.5) * 24.0
            stal = -1.1 * abs(math.sin(x * 0.75 + 0.4) * math.cos(y * 0.65)) - 0.45 * math.sin(x * 2.1 + y * 1.7)
            row.append(bm2.verts.new((x, y, 4.2 + stal)))
        v2.append(row)
    for iy in range(64):
        for ix in range(64):
            f = bm2.faces.new((v2[iy][ix], v2[iy][ix + 1], v2[iy + 1][ix + 1], v2[iy + 1][ix]))
            f.smooth = True
    me2 = bpy.data.meshes.new("IceCeiling")
    bm2.to_mesh(me2)
    bm2.free()
    ceil = bpy.data.objects.new("IceCeiling", me2)
    scene.collection.objects.link(ceil)
    m_ceil = bpy.data.materials.new("M_IceCeiling")
    m_ceil.use_nodes = True
    bs2 = m_ceil.node_tree.nodes.get("Principled BSDF")
    bs2.inputs["Base Color"].default_value = (0.04, 0.16, 0.30, 1.0)
    bs2.inputs["Roughness"].default_value = 0.22
    bs2.inputs["Specular IOR Level"].default_value = 0.65
    ceil.data.materials.append(m_ceil)

    # Subtle deep oceanic volumetric scatter cube filling the camera view
    bpy.ops.mesh.primitive_cube_add(size=40.0, location=(0, 5.0, 1.0))
    vol = bpy.context.active_object
    m_vol = bpy.data.materials.new("M_AbyssFog")
    m_vol.use_nodes = True
    vnt = m_vol.node_tree
    vnt.nodes.clear()
    vout = vnt.nodes.new("ShaderNodeOutputMaterial")
    vs = vnt.nodes.new("ShaderNodeVolumeScatter")
    vs.inputs["Color"].default_value = (0.04, 0.36, 0.72, 1.0)
    vs.inputs["Density"].default_value = 0.032
    vs.inputs["Anisotropy"].default_value = 0.55
    vnt.links.new(vs.outputs["Volume"], vout.inputs["Volume"])
    vol.data.materials.append(m_vol)

    cam, tgt = make_cam(scene, (-0.2, -5.4, 0.65), (0.2, 5.2, -0.35), lens=38.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)
    cam.location = (0.45, -1.2, 0.35)
    tgt.location = (-0.2, 8.5, -0.25)
    cam.keyframe_insert("location", frame=264)
    tgt.keyframe_insert("location", frame=264)
    render_output(scene, "Gan_07_DeepIceAbyss", 264, 132)


def shot_08_galilean_pinpricks_dark():
    """
    NEW UNIQUE SHOT: Wide chiaroscuro deep-space composition for Galileo 1610 & orbital beats:
    giant shadowed crescent 14K Jupiter anchored on the left third, with the four Galilean moons
    (Io, Europa, Ganymede, Callisto) lined up as razor-sharp sunlit pinpricks stretching across pure vacuum black!
    """
    scene = setup_scene(samples=28 if MODE == "videos" else 96, exposure=0.20, glare_thresh=0.65, glare_mix=-0.38)
    add_sun(scene, (0.94, -0.34, 0.08), energy=7.2)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=128, radius=5.2, location=(-6.2, 0.0, 0.0))
    jup = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fix_terminator(jup)
    jup.data.materials.append(build_jupiter_mat("M_JupPinpricks"))
    jup.rotation_euler = (0.05, 0.0, -0.40)
    jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (0.05, 0.0, -0.15)
    jup.keyframe_insert("rotation_euler", frame=264)

    # 4 sunlit Galilean moons stretched cleanly across the orbital plane on the right
    moon_specs = [
        ("Io",       0.17, (1.4, -0.4,  0.12), (0.98, 0.84, 0.42), 1.4, (2.2, -0.1,  0.14)),
        ("Europa",   0.15, (3.6,  0.3,  0.04), (0.86, 0.90, 0.96), 1.3, (4.0,  0.1,  0.02)),
        ("Ganymede", 0.25, (6.4, -0.3, -0.05), (0.82, 0.84, 0.86), 1.5, (6.65,-0.2, -0.04)),
        ("Callisto", 0.21, (9.6,  0.5, -0.14), (0.64, 0.60, 0.56), 1.1, (9.75, 0.45,-0.13)),
    ]
    for nm, rad, p0, col, em, p1 in moon_specs:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=rad, location=p0)
        mo = bpy.context.active_object
        mo.name = f"Moon_{nm}"
        bpy.ops.object.shade_smooth()
        m_m = bpy.data.materials.new(f"M_{nm}")
        m_m.use_nodes = True
        bs = m_m.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (*col, 1.0)
        bs.inputs["Roughness"].default_value = 0.65
        # Subtle warm sunlit starlight gleam so distant moons read crisply as Galileo's 4 pinpricks!
        bs.inputs["Emission Color"].default_value = (*col, 1.0)
        bs.inputs["Emission Strength"].default_value = em
        mo.data.materials.append(m_m)
        mo.location = p0
        mo.keyframe_insert("location", frame=1)
        mo.location = p1
        mo.keyframe_insert("location", frame=264)

    cam, tgt = make_cam(scene, (1.4, -22.5, 0.85), (1.1, 0.0, 0.0), lens=55.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.6, -19.2, 0.45)
    cam.keyframe_insert("location", frame=264)
    render_output(scene, "Jup_05_GalileanPinpricksDark", 264, 132)


if __name__ == "__main__":
    shot_02_polar_aurora_v7()
    shot_03_magnetosphere_flyby_v7()
    shot_04_cutaway_3d_v7()
    shot_06_uruk_sulcus_ridge_flyover()
    shot_07_deep_ice_abyss()
    shot_08_galilean_pinpricks_dark()
'''

with open(bpy_path, "w", encoding="utf-8") as f:
    f.write(bpy_src)

print(f">>> Running Blender 4.3.2 Cycles GPU v7 ({MODE}) ...", flush=True)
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
