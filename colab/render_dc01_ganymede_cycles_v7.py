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
            scene.cycles.denoiser = 'OPENIMAGEDENOISE'
            print(f">>> GPU LOCKED ({backend}, OIDN): {[d.name for d in matching]}", flush=True)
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

        # Smooth feather at bottom (0.0 -> 0.28) and long wispy tail at top (0.34 -> 0.98) -> ZERO sharp edge!
        v_ramp = nt.nodes.new("ShaderNodeValToRGB")
        v_ramp.color_ramp.interpolation = 'B_SPLINE'
        v_ramp.color_ramp.elements[0].position = 0.00
        v_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        v_ramp.color_ramp.elements[1].position = 0.98
        v_ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
        e0 = v_ramp.color_ramp.elements.new(0.10)
        e0.color = (0.015, 0.015, 0.015, 1.0)
        e1 = v_ramp.color_ramp.elements.new(0.28)
        e1.color = (0.95, 0.95, 0.95, 1.0)
        e2 = v_ramp.color_ramp.elements.new(0.56)
        e2.color = (0.30, 0.30, 0.30, 1.0)
        e3 = v_ramp.color_ramp.elements.new(0.80)
        e3.color = (0.06, 0.06, 0.06, 1.0)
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
    lw.inputs["Blend"].default_value = 0.34
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.4
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])

    # Fade smoothly out toward trailing +X tail (keep From Min < From Max for Blender 4.3!)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    tail_fade = nt.nodes.new("ShaderNodeMapRange")
    tail_fade.interpolation_type = 'LINEAR'
    tail_fade.clamp = True
    tail_fade.inputs["From Min"].default_value = -2.8
    tail_fade.inputs["From Max"].default_value = 3.2
    tail_fade.inputs["To Min"].default_value = 1.0
    tail_fade.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["X"], tail_fade.inputs["Value"])

    # Subtle plasma stream noise
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.9
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    n_map = nt.nodes.new("ShaderNodeMapRange")
    n_map.inputs["From Min"].default_value = 0.25
    n_map.inputs["From Max"].default_value = 0.78
    n_map.inputs["To Min"].default_value = 0.35
    n_map.inputs["To Max"].default_value = 1.0
    nt.links.new(ns.outputs["Fac"], n_map.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'
    nt.links.new(pw.outputs["Value"], m1.inputs[0])
    nt.links.new(tail_fade.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(n_map.outputs["Result"], m2.inputs[1])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = 2.6
    nt.links.new(m2.outputs["Value"], m3.inputs[0])

    nt.links.new(m3.outputs["Value"], emi.inputs["Strength"])
    nt.links.new(trn.outputs["BSDF"], add_sh.inputs[0])
    nt.links.new(emi.outputs["Emission"], add_sh.inputs[1])
    nt.links.new(add_sh.outputs["Shader"], out.inputs["Surface"])
    bs_obj.data.materials.append(m_bs)

    # 2. Gossamer distance-fading additive plasma dipole field filaments (ultra-fine, soft surface & outer fade)
    m_dip = bpy.data.materials.new("M_DipoleGossamer")
    m_dip.use_nodes = True
    nt2 = m_dip.node_tree
    nt2.nodes.clear()
    out2 = nt2.nodes.new("ShaderNodeOutputMaterial")
    add2 = nt2.nodes.new("ShaderNodeAddShader")
    trn2 = nt2.nodes.new("ShaderNodeBsdfTransparent")
    emi2 = nt2.nodes.new("ShaderNodeEmission")
    emi2.inputs["Color"].default_value = (0.14, 0.80, 1.0, 1.0)

    tc2 = nt2.nodes.new("ShaderNodeTexCoord")
    vm = nt2.nodes.new("ShaderNodeVectorMath"); vm.operation = 'LENGTH'
    nt2.links.new(tc2.outputs["Object"], vm.inputs[0])
    # Soft fade-in leaving Ganymede surface (r=2.0 -> 2.35) so wires never visibly punch the ice
    surf_fade = nt2.nodes.new("ShaderNodeMapRange")
    surf_fade.interpolation_type = 'SMOOTHSTEP'
    surf_fade.clamp = True
    surf_fade.inputs["From Min"].default_value = 1.98
    surf_fade.inputs["From Max"].default_value = 2.35
    surf_fade.inputs["To Min"].default_value = 0.0
    surf_fade.inputs["To Max"].default_value = 1.0
    nt2.links.new(vm.outputs["Value"], surf_fade.inputs["Value"])

    # Soft fade-out into deep space (r=2.2 -> 4.6, From Min < From Max!)
    dist_fade = nt2.nodes.new("ShaderNodeMapRange")
    dist_fade.interpolation_type = 'LINEAR'
    dist_fade.clamp = True
    dist_fade.inputs["From Min"].default_value = 2.25
    dist_fade.inputs["From Max"].default_value = 4.65
    dist_fade.inputs["To Min"].default_value = 0.45
    dist_fade.inputs["To Max"].default_value = 0.04
    nt2.links.new(vm.outputs["Value"], dist_fade.inputs["Value"])

    dmul = nt2.nodes.new("ShaderNodeMath"); dmul.operation = 'MULTIPLY'
    nt2.links.new(surf_fade.outputs["Result"], dmul.inputs[0])
    nt2.links.new(dist_fade.outputs["Result"], dmul.inputs[1])

    nt2.links.new(dmul.outputs["Value"], emi2.inputs["Strength"])
    nt2.links.new(trn2.outputs["BSDF"], add2.inputs[0])
    nt2.links.new(emi2.outputs["Emission"], add2.inputs[1])
    nt2.links.new(add2.outputs["Shader"], out2.inputs["Surface"])

    for L, count, thick in [(3.2, 10, 0.0026), (4.4, 10, 0.0018)]:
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

    cam, _ = make_cam(scene, (-2.35, -6.75, 2.75), (0.15, 0.0, 0.92), lens=50.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.55, -5.85, 2.25)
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
    probe_root.scale = (1.05, 1.05, 1.05)
    probe_root.rotation_euler = (0.26, 0.48, -0.58)
    probe_root.location = (-2.15, -4.85, -0.15)
    probe_root.keyframe_insert("location", frame=1)
    probe_root.location = (0.35, -4.35, 0.45)
    probe_root.keyframe_insert("location", frame=264)

    gan.rotation_euler = (0.06, 0.0, -0.18)
    gan.keyframe_insert("rotation_euler", frame=1)
    gan.rotation_euler = (0.06, 0.0, 0.36)
    gan.keyframe_insert("rotation_euler", frame=264)

    cam, _ = make_cam(scene, (-1.45, -9.2, 1.35), (-0.35, 0.0, 0.0), lens=48.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.15, -7.85, 0.85)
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

    cam, _ = make_cam(scene, (2.75, -7.85, 2.60), (0.0, 0.0, 0.0), lens=55.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (2.10, -6.55, 1.95)
    cam.keyframe_insert("location", frame=264)
    render_output(scene, "Gan_04_Cutaway3D", 264, 132)


def shot_06_uruk_sulcus_ridge_flyover():
    """
    NEW UNIQUE SHOT: Low grazing-sun orbital flyover skimming across Ganymede's smooth 700m displaced
    Uruk Sulcus grooved tectonic ice valleys & ridges (grid-aligned to eliminate diagonal sawtooth aliasing!)
    with giant Jupiter crescent looming on the dark horizon.
    """
    scene = setup_scene(samples=28 if MODE == "videos" else 96, exposure=0.14, glare_thresh=1.1, glare_mix=-0.65)
    add_sun(scene, (0.90, 0.22, 0.26), energy=6.8)

    bm = bmesh.new()
    nx, ny = 280, 220
    size_x, size_y = 28.0, 34.0
    uv_layer = bm.loops.layers.uv.new("UVMap")
    verts = []
    for iy in range(ny + 1):
        v = iy / ny
        y = (v - 0.5) * size_y
        row = []
        for ix in range(nx + 1):
            u = ix / nx
            x = (u - 0.5) * size_x
            curve_z = -0.0075 * (x * x + (y - 4.0) ** 2)
            # Align primary tectonic ridges strictly with X-axis (object rotated in Z below -> ZERO diagonal sawtooth!)
            belt_mask = max(0.0, min(1.0, 1.0 - abs(x - 0.4) / 7.5))
            belt_mask = belt_mask * belt_mask * (3.0 - 2.0 * belt_mask)
            undul = 0.45 * math.sin(y * 0.28)
            ridges = (
                0.28 * math.sin((x + undul) * 2.15)
                + 0.14 * math.sin((x + undul) * 4.60 + 0.5)
                + 0.055 * math.cos((x + undul) * 8.40)
            ) * belt_mask
            crater1 = -0.28 * math.exp(-(((x + 6.4) ** 2 + (y + 2.0) ** 2) / 4.2)) + 0.12 * math.exp(-((math.hypot(x + 6.4, y + 2.0) - 2.4) ** 2) / 0.35)
            crater2 = -0.24 * math.exp(-(((x - 6.8) ** 2 + (y - 3.2) ** 2) / 3.4)) + 0.10 * math.exp(-((math.hypot(x - 6.8, y - 3.2) - 2.1) ** 2) / 0.30)
            crater3 = -0.18 * math.exp(-(((x + 4.2) ** 2 + (y - 7.0) ** 2) / 2.0)) + 0.08 * math.exp(-((math.hypot(x + 4.2, y - 7.0) - 1.55) ** 2) / 0.20)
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
    terr.rotation_euler = (0.0, 0.0, 0.30)
    sub = terr.modifiers.new("SmoothSub", 'SUBSURF')
    sub.levels = 1
    sub.render_levels = 1

    mat = bpy.data.materials.new("M_UrukSulcus")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.78
    bs.inputs["Specular IOR Level"].default_value = 0.20

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.4, 2.4, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(f"{ASSETS}/ganymede_usgs_4k.jpg")
    nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    z_map = nt.nodes.new("ShaderNodeMapRange")
    z_map.interpolation_type = 'SMOOTHSTEP'
    z_map.inputs["From Min"].default_value = -0.30
    z_map.inputs["From Max"].default_value = 0.42
    nt.links.new(sep.outputs["Z"], z_map.inputs["Value"])

    col_mix = nt.nodes.new("ShaderNodeMix")
    col_mix.data_type = 'RGBA'
    col_mix.inputs["B"].default_value = (0.76, 0.82, 0.88, 1.0)
    nt.links.new(z_map.outputs["Result"], col_mix.inputs["Factor"])
    bc = nt.nodes.new("ShaderNodeBrightContrast")
    bc.inputs["Bright"].default_value = -0.06
    bc.inputs["Contrast"].default_value = 0.22
    nt.links.new(ti.outputs["Color"], bc.inputs["Color"])
    nt.links.new(bc.outputs["Color"], col_mix.inputs["A"])
    nt.links.new(col_mix.outputs["Result"], bs.inputs["Base Color"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 22.0
    ns.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.45
    bp.inputs["Distance"].default_value = 0.03
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    terr.data.materials.append(mat)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=96, radius=14.0, location=(11.5, 42.0, 6.2))
    jup = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fix_terminator(jup)
    jup.data.materials.append(build_jupiter_mat("M_JupUruk"))

    cam, tgt = make_cam(scene, (-2.8, -12.6, 2.55), (0.8, 4.5, 0.15), lens=42.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)
    cam.location = (-0.8, -5.6, 1.95)
    tgt.location = (1.4, 11.0, 0.30)
    cam.keyframe_insert("location", frame=264)
    tgt.keyframe_insert("location", frame=264)
    render_output(scene, "Gan_06_UrukSulcusRidgeFlyover", 264, 132)


def shot_07_deep_ice_abyss():
    """
    NEW UNIQUE SHOT (REDESIGNED ZERO-CONE CINEMA): Subsurface high-pressure ocean floor cavern at 1.5 GPa.
    - Dark basalt hydrothermal chimney mounds with subtle inner amber vent ember light (ZERO Tron Voronoi grid!)
    - TRUE 3D volumetric mineral plumes billowing into sapphire water (ZERO hard solid cones!)
    - Backlit translucent crystalline Ice-VI ceiling stalactite cathedral overhead + drifting marine snow particles
    """
    scene = setup_scene(samples=36 if MODE == "videos" else 96, exposure=0.28, glare_thresh=0.60, glare_mix=-0.42, bounces=6)

    # Cool backlit oceanic rays filtering through translucent Ice-VI ceiling fissures
    for lx, ly, lz, en in [(-2.2, 6.0, 7.2, 420.0), (2.4, 9.5, 7.5, 360.0), (0.0, 2.5, 6.8, 220.0)]:
        ld_top = bpy.data.lights.new(f"AbyssRay_{lx}", type='SPOT')
        ld_top.energy = en
        ld_top.spot_size = math.radians(52)
        ld_top.spot_blend = 0.75
        ld_top.color = (0.06, 0.48, 0.96)
        lo_top = bpy.data.objects.new(f"AbyssRay_{lx}", ld_top)
        scene.collection.objects.link(lo_top)
        lo_top.location = (lx, ly, lz)
        lo_top.rotation_euler = (math.radians(8), 0.0, 0.0)

    # Dark volcanic silicate seafloor with natural rocky hydrothermal chimney spires
    bm = bmesh.new()
    nx, ny = 160, 160
    verts = []
    for iy in range(ny + 1):
        y = (iy / ny - 0.5) * 30.0
        row = []
        for ix in range(nx + 1):
            x = (ix / nx - 0.5) * 26.0
            valley = -0.65 * math.exp(-(x * x) / 6.5)
            mound1 = 1.95 * math.exp(-((x + 1.1) ** 2 + (y - 3.2) ** 2) / 0.85)
            mound2 = 1.65 * math.exp(-((x - 1.7) ** 2 + (y - 6.8) ** 2) / 0.75)
            mound3 = 1.40 * math.exp(-((x + 0.5) ** 2 + (y - 10.5) ** 2) / 1.10)
            rock = (
                0.30 * math.sin(x * 0.9 + 0.3) * math.cos(y * 0.8)
                + 0.14 * math.sin(x * 2.7 + y * 2.1)
                + 0.06 * math.cos(x * 5.8 - y * 4.9)
            )
            z = -2.35 + valley + mound1 + mound2 + mound3 + rock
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
    bs.inputs["Base Color"].default_value = (0.030, 0.042, 0.056, 1.0)
    bs.inputs["Roughness"].default_value = 0.78
    bs.inputs["Specular IOR Level"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 5.5
    ns.inputs["Detail"].default_value = 12.0
    ns.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.85; bp.inputs["Distance"].default_value = 0.06
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    floor.data.materials.append(m_floor)

    # Subtle warm hydrothermal vent mouth glows + TRUE 3D VOLUMETRIC smoke domain (ZERO hard cones!)
    vent_locs = [(-1.1, 3.2, -0.55), (1.7, 6.8, -0.80), (-0.5, 10.5, -1.05)]
    for vi, (vx, vy, vz) in enumerate(vent_locs):
        vl = bpy.data.lights.new(f"VentGlow_{vi}", type='POINT')
        vl.energy = 85.0
        vl.color = (1.0, 0.42, 0.08)
        vl.shadow_soft_size = 0.32
        vo = bpy.data.objects.new(f"VentGlow_{vi}", vl)
        scene.collection.objects.link(vo)
        vo.location = (vx, vy, vz + 0.25)

        # True 3D Volumetric Plume Domain (box filled with spherical-falloff 3D Noise volume -> zero geometric silhouette!)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(vx, vy, vz + 2.4))
        pb = bpy.context.active_object
        pb.name = f"VolPlume_{vi}"
        pb.scale = (2.8, 2.8, 4.8)
        mp_vol = bpy.data.materials.new(f"M_VolPlume_{vi}")
        mp_vol.use_nodes = True
        pnt = mp_vol.node_tree
        pnt.nodes.clear()
        pout = pnt.nodes.new("ShaderNodeOutputMaterial")
        pvs = pnt.nodes.new("ShaderNodeVolumePrincipled")
        pvs.inputs["Color"].default_value = (0.18, 0.56, 0.82, 1.0)
        pvs.inputs["Anisotropy"].default_value = 0.45
        pvs.inputs["Emission Color"].default_value = (1.0, 0.46, 0.12, 1.0)

        ptc = pnt.nodes.new("ShaderNodeTexCoord")
        # Generated coords in [0..1]: center at (0.5, 0.5) radially, fade softly to 0 at edges!
        psep = pnt.nodes.new("ShaderNodeSeparateXYZ")
        pnt.links.new(ptc.outputs["Generated"], psep.inputs["Vector"])
        dx = pnt.nodes.new("ShaderNodeMath"); dx.operation = 'SUBTRACT'; dx.inputs[1].default_value = 0.5
        dy = pnt.nodes.new("ShaderNodeMath"); dy.operation = 'SUBTRACT'; dy.inputs[1].default_value = 0.5
        pnt.links.new(psep.outputs["X"], dx.inputs[0])
        pnt.links.new(psep.outputs["Y"], dy.inputs[0])
        dx2 = pnt.nodes.new("ShaderNodeMath"); dx2.operation = 'MULTIPLY'
        dy2 = pnt.nodes.new("ShaderNodeMath"); dy2.operation = 'MULTIPLY'
        pnt.links.new(dx.outputs["Value"], dx2.inputs[0]); pnt.links.new(dx.outputs["Value"], dx2.inputs[1])
        pnt.links.new(dy.outputs["Value"], dy2.inputs[0]); pnt.links.new(dy.outputs["Value"], dy2.inputs[1])
        r2 = pnt.nodes.new("ShaderNodeMath"); r2.operation = 'ADD'
        pnt.links.new(dx2.outputs["Value"], r2.inputs[0]); pnt.links.new(dy2.outputs["Value"], r2.inputs[1])
        rad = pnt.nodes.new("ShaderNodeMath"); rad.operation = 'SQRT'
        pnt.links.new(r2.outputs["Value"], rad.inputs[0])

        # Soft radial falloff (r=0 -> 1.0, r=0.45 -> 0.0 -> NEVER touches box edges!)
        r_fall = pnt.nodes.new("ShaderNodeMapRange")
        r_fall.interpolation_type = 'LINEAR'; r_fall.clamp = True
        r_fall.inputs["From Min"].default_value = 0.04
        r_fall.inputs["From Max"].default_value = 0.42
        r_fall.inputs["To Min"].default_value = 1.0
        r_fall.inputs["To Max"].default_value = 0.0
        pnt.links.new(rad.outputs["Value"], r_fall.inputs["Value"])

        z_fall = pnt.nodes.new("ShaderNodeMapRange")
        z_fall.interpolation_type = 'LINEAR'; z_fall.clamp = True
        z_fall.inputs["From Min"].default_value = 0.05
        z_fall.inputs["From Max"].default_value = 0.92
        z_fall.inputs["To Min"].default_value = 1.0
        z_fall.inputs["To Max"].default_value = 0.0
        pnt.links.new(psep.outputs["Z"], z_fall.inputs["Value"])

        pns = pnt.nodes.new("ShaderNodeTexNoise")
        pns.inputs["Scale"].default_value = 4.5
        pns.inputs["Detail"].default_value = 6.0
        pnt.links.new(ptc.outputs["Generated"], pns.inputs["Vector"])
        n_thr = pnt.nodes.new("ShaderNodeMapRange")
        n_thr.clamp = True
        n_thr.inputs["From Min"].default_value = 0.38
        n_thr.inputs["From Max"].default_value = 0.78
        pnt.links.new(pns.outputs["Fac"], n_thr.inputs["Value"])

        pm1 = pnt.nodes.new("ShaderNodeMath"); pm1.operation = 'MULTIPLY'
        pnt.links.new(r_fall.outputs["Result"], pm1.inputs[0]); pnt.links.new(z_fall.outputs["Result"], pm1.inputs[1])
        pm2 = pnt.nodes.new("ShaderNodeMath"); pm2.operation = 'MULTIPLY'
        pnt.links.new(pm1.outputs["Value"], pm2.inputs[0]); pnt.links.new(n_thr.outputs["Result"], pm2.inputs[1])
        pdens = pnt.nodes.new("ShaderNodeMath"); pdens.operation = 'MULTIPLY'; pdens.inputs[1].default_value = 0.65
        pnt.links.new(pm2.outputs["Value"], pdens.inputs[0])
        pnt.links.new(pdens.outputs["Value"], pvs.inputs["Density"])

        # Subtle warm ember glow only at very base of vent plume (z < 0.22)
        em_z = pnt.nodes.new("ShaderNodeMapRange")
        em_z.clamp = True
        em_z.inputs["From Min"].default_value = 0.0
        em_z.inputs["From Max"].default_value = 0.24
        em_z.inputs["To Min"].default_value = 0.55
        em_z.inputs["To Max"].default_value = 0.0
        pnt.links.new(psep.outputs["Z"], em_z.inputs["Value"])
        pem = pnt.nodes.new("ShaderNodeMath"); pem.operation = 'MULTIPLY'
        pnt.links.new(pm2.outputs["Value"], pem.inputs[0]); pnt.links.new(em_z.outputs["Result"], pem.inputs[1])
        pnt.links.new(pem.outputs["Value"], pvs.inputs["Emission Strength"])

        pnt.links.new(pvs.outputs["Volume"], pout.inputs["Volume"])
        pb.data.materials.append(mp_vol)

    # Dramatic translucent crystalline Ice-VI ceiling cathedral hanging into top third of frame
    bm2 = bmesh.new()
    v2 = []
    for iy in range(81):
        y = (iy / 80.0 - 0.5) * 30.0
        row = []
        for ix in range(81):
            x = (ix / 80.0 - 0.5) * 26.0
            stal = (
                -1.35 * (abs(math.sin(x * 0.65 + 0.4) * math.cos(y * 0.55)) ** 1.4)
                - 0.55 * math.sin(x * 1.9 + y * 1.5)
                - 0.22 * math.cos(x * 4.2 - y * 3.1)
            )
            row.append(bm2.verts.new((x, y, 3.35 + stal)))
        v2.append(row)
    for iy in range(80):
        for ix in range(80):
            f = bm2.faces.new((v2[iy][ix], v2[iy][ix + 1], v2[iy + 1][ix + 1], v2[iy + 1][ix]))
            f.smooth = True
    me2 = bpy.data.meshes.new("IceCeiling")
    bm2.to_mesh(me2)
    bm2.free()
    ceil = bpy.data.objects.new("IceCeiling", me2)
    scene.collection.objects.link(ceil)
    m_ceil = bpy.data.materials.new("M_IceCeiling")
    m_ceil.use_nodes = True
    cnt = m_ceil.node_tree
    bs2 = cnt.nodes.get("Principled BSDF")
    bs2.inputs["Base Color"].default_value = (0.06, 0.34, 0.62, 1.0)
    bs2.inputs["Roughness"].default_value = 0.18
    bs2.inputs["Specular IOR Level"].default_value = 0.80
    bs2.inputs["Transmission Weight"].default_value = 0.55
    bs2.inputs["IOR"].default_value = 1.33
    bs2.inputs["Emission Color"].default_value = (0.05, 0.36, 0.72, 1.0)
    bs2.inputs["Emission Strength"].default_value = 0.25
    ceil.data.materials.append(m_ceil)

    # Drifting marine-snow mineral specks catching vent & overhead sapphire light
    m_snow = bpy.data.materials.new("M_MarineSnow")
    m_snow.use_nodes = True
    sb = m_snow.node_tree.nodes.get("Principled BSDF")
    sb.inputs["Base Color"].default_value = (0.65, 0.88, 1.0, 1.0)
    sb.inputs["Emission Color"].default_value = (0.45, 0.78, 1.0, 1.0)
    sb.inputs["Emission Strength"].default_value = 0.6
    for si in range(55):
        sx = math.sin(si * 17.3) * 4.8
        sy = 0.5 + (si / 55.0) * 11.5
        sz = -1.6 + ((si * 37) % 42) / 10.0
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.014 + (si % 3) * 0.006, location=(sx, sy, sz))
        sp = bpy.context.active_object
        sp.data.materials.append(m_snow)
        sp.location = (sx, sy, sz)
        sp.keyframe_insert("location", frame=1)
        sp.location = (sx + math.sin(si) * 0.2, sy, sz + 0.65)
        sp.keyframe_insert("location", frame=264)

    # Subtle deep oceanic volumetric scatter cube filling the camera view
    bpy.ops.mesh.primitive_cube_add(size=42.0, location=(0, 6.0, 1.0))
    vol = bpy.context.active_object
    m_vol = bpy.data.materials.new("M_AbyssFog")
    m_vol.use_nodes = True
    vnt = m_vol.node_tree
    vnt.nodes.clear()
    vout = vnt.nodes.new("ShaderNodeOutputMaterial")
    vs = vnt.nodes.new("ShaderNodeVolumeScatter")
    vs.inputs["Color"].default_value = (0.04, 0.36, 0.76, 1.0)
    vs.inputs["Density"].default_value = 0.024
    vs.inputs["Anisotropy"].default_value = 0.62
    vnt.links.new(vs.outputs["Volume"], vout.inputs["Volume"])
    vol.data.materials.append(m_vol)

    cam, tgt = make_cam(scene, (-0.3, -4.8, 0.55), (0.15, 6.2, 0.15), lens=36.0)
    cam.keyframe_insert("location", frame=1)
    tgt.keyframe_insert("location", frame=1)
    cam.location = (0.45, -1.0, 0.45)
    tgt.location = (-0.15, 9.5, 0.10)
    cam.keyframe_insert("location", frame=264)
    tgt.keyframe_insert("location", frame=264)
    render_output(scene, "Gan_07_DeepIceAbyss", 264, 132)


def shot_08_galilean_pinpricks_dark():
    """
    NEW UNIQUE SHOT: Wide chiaroscuro deep-space composition for Galileo 1610 & orbital beats:
    giant dark-shadowed crescent 14K Jupiter anchored on the left third, with ALL FOUR Galilean moons
    (Io, Europa, Ganymede, Callisto) lined up cleanly inside frame as sunlit 3D pinpricks in vacuum black!
    """
    scene = setup_scene(samples=28 if MODE == "videos" else 96, exposure=-0.18, glare_thresh=0.72, glare_mix=-0.45)
    # Grazing side-backlight creating dramatic dark Jupiter crescent + authentic sunlit moon crescents!
    add_sun(scene, (0.62, 0.76, 0.16), energy=6.8)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=128, radius=5.2, location=(-6.6, 0.0, 0.0))
    jup = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fix_terminator(jup)
    jup.data.materials.append(build_jupiter_mat("M_JupPinpricks"))
    jup.rotation_euler = (0.05, 0.0, -0.45)
    jup.keyframe_insert("rotation_euler", frame=1)
    jup.rotation_euler = (0.05, 0.0, -0.18)
    jup.keyframe_insert("rotation_euler", frame=264)

    # All 4 sunlit Galilean moons cleanly inside right two-thirds of frame, shaded physically by the Sun!
    moon_specs = [
        ("Io",       0.12, (0.55, -0.3,  0.10), (0.95, 0.78, 0.36), (1.15, -0.1,  0.12)),
        ("Europa",   0.11, (2.35,  0.2,  0.03), (0.86, 0.89, 0.94), (2.70,  0.05, 0.01)),
        ("Ganymede", 0.17, (4.45, -0.2, -0.04), (0.78, 0.80, 0.82), (4.65, -0.1, -0.03)),
        ("Callisto", 0.14, (6.65,  0.3, -0.11), (0.58, 0.54, 0.50), (6.78,  0.25,-0.10)),
    ]
    for nm, rad, p0, col, p1 in moon_specs:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=rad, location=p0)
        mo = bpy.context.active_object
        mo.name = f"Moon_{nm}"
        bpy.ops.object.shade_smooth()
        fix_terminator(mo, 0.10)
        m_m = bpy.data.materials.new(f"M_{nm}")
        m_m.use_nodes = True
        bs = m_m.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (*col, 1.0)
        bs.inputs["Roughness"].default_value = 0.62
        bs.inputs["Emission Color"].default_value = (*col, 1.0)
        bs.inputs["Emission Strength"].default_value = 0.08
        mo.data.materials.append(m_m)
        mo.location = p0
        mo.keyframe_insert("location", frame=1)
        mo.location = p1
        mo.keyframe_insert("location", frame=264)

    cam, tgt = make_cam(scene, (0.8, -23.5, 0.80), (0.6, 0.0, 0.0), lens=50.0)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.2, -20.5, 0.45)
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
