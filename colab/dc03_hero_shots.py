"""DC-03 hero shots: Pluto for the hook and the thumbnail, rendered with Blender Cycles on a Colab GPU (owner's rule,
2026-12-17: render on Colab, never on the owner's PC). Same command line as colab/dc02_hero_shots.py, so
colab/blender_render_job.py runs it unchanged.

Why (DC-03 Gate A, 2026-12-19): our NASA-photo thumbnail drafts blended into the feed next to the winners' rendered
scenes; DC-02's hook scored 2 of 5 on picture with no hero render. One look: hard Sun, black space, real New Horizons
data, a thin blue haze at the limb (PIA21590), no text.

Shots (1920x1080, 24 fps):
  pluto_hero_turn      192 frames (8 s). Whole Pluto turning its heart into the light, slow push. Hook opener.
  pluto_cutaway_ocean  192 frames (8 s). Pluto with a 90 degree slice removed beside the heart: ice shell, a dim
                       glowing ocean, rock core. Slow drift. The last frame is the thumbnail still.
Layer radii are ILLUSTRATIVE, not measured (research pack section 6: no verified ocean depth; show no thickness number).

Data: albedo = USGS Pluto New Horizons LORRI MVIC global mosaic 300 m (8-bit GeoTIFF, 296 MB, simple cylindrical,
longitude 0 to 360 positive east from the left edge, north up). It is panchromatic, so a colour ramp gives Pluto's
palette (dark red-brown to cream). The script downloads it once on Colab and caches an 8192x4096 PNG in /content.

Run inside Blender 4.3.2 (colab/blender_render_job.py installs it):
  blender -b --factory-startup -noaudio --python-exit-code 1 -P dc03_hero_shots.py -- \
      --job job.json --shot pluto_cutaway_ocean --mode preview --out out
Modes: plan (prints geometry, no Blender needed: python colab/dc03_hero_shots.py --mode plan), preview (middle frame at
50 %), frames (--frames 1,96,192), full (every frame, PNG, then H.264 CRF 14).
Pack a job zip for the runner (on the PC, plain Python): python colab/dc03_hero_shots.py --pack <out.zip>
Not yet run anywhere (written 2026-12-19 while Gemini was out): expect a first preview round to fix framing and light.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time

try:
    import bpy  # noqa: F401
    import bmesh
    IN_BLENDER = True
except ImportError:
    IN_BLENDER = False

MAP_URL = "https://planetarymaps.usgs.gov/mosaic/Pluto_NewHorizons_Global_Mosaic_300m_Jul2017_8bit.tif"
CACHE = "/content/dc03_cache" if os.path.isdir("/content") else os.path.join(os.path.dirname(os.path.abspath(__file__)), "_dc03_cache")
HEART_LON, HEART_LAT = 175.0, 20.0          # Sputnik Planitia, about (research pack finding 3)
R_ICE, R_OCEAN, R_CORE = 1.0, 0.86, 0.74    # ILLUSTRATIVE layer radii (Pluto radius = 1 unit)

SHOTS = {
    "pluto_hero_turn": {"frames": 192, "cut": False, "samples": 64, "lens": 50.0,
                        "cam_az": (-20.0, -24.0), "cam_el": (22.0, 24.0), "cam_dist": (6.4, 5.4),
                        "heart_az": (-140.0, -55.0), "sun_az": -110.0, "sun_el": 15.0, "sun_energy": 5.0, "fill": 0.0},
    "pluto_cutaway_ocean": {"frames": 192, "cut": True, "samples": 64, "lens": 50.0,
                            "cam_az": (-20.0, -12.0), "cam_el": (15.0, 12.0), "cam_dist": (5.6, 5.2),
                            "heart_az": (-64.0, -60.0), "sun_az": -60.0, "sun_el": 30.0, "sun_energy": 5.0, "fill": 2.0},
}
WEDGE_HALF = 45.0   # half-width of the removed slice, full height
WEDGE_CENTER = 20.0  # slice bisector azimuth: one cut face then looks at the camera


def log(*a):
    print("[dc03]", *a, flush=True)


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    return t * t * (3 - 2 * t)


def cam_pos(az, el, d):
    a, e = math.radians(az), math.radians(el)
    return (d * math.cos(e) * math.cos(a), d * math.cos(e) * math.sin(a), d * math.sin(e))


def plan(name, P):
    """Geometry checks without Blender: is the heart on the camera side and lit, does the slice face the camera."""
    out = {"shot": name, "checks": []}
    for f in (1, P["frames"]):
        t = ease((f - 1) / max(1, P["frames"] - 1))
        caz = lerp(*P["cam_az"], t)
        haz = lerp(*P["heart_az"], t)
        to_cam = abs((haz - caz + 180) % 360 - 180)
        to_sun = abs((haz - P["sun_az"] + 180) % 360 - 180)
        out["checks"].append({"frame": f, "heart_from_camera_deg": round(to_cam, 1), "heart_from_sun_deg": round(to_sun, 1),
                              "heart_visible": to_cam < 80, "heart_lit": to_sun < 85,
                              "slice_from_camera_deg": round(abs((WEDGE_CENTER - caz + 180) % 360 - 180), 1) if P["cut"] else None})
    return out


# ------------------------------------------------------------------ Blender side
def albedo_path():
    os.makedirs(CACHE, exist_ok=True)
    png = os.path.join(CACHE, "pluto_mosaic_8192.png")
    if os.path.exists(png):
        return png
    tif = os.path.join(CACHE, "pluto_mosaic_300m_8bit.tif")
    if not os.path.exists(tif):
        log("downloading the USGS Pluto mosaic (296 MB) once")
        import urllib.request
        urllib.request.urlretrieve(MAP_URL, tif)
    img = bpy.data.images.load(tif)
    log(f"mosaic {img.size[0]}x{img.size[1]}; scaling to 8192x4096")
    img.scale(8192, 4096)
    img.filepath_raw = png
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return png


def node(nt, kind, loc, **kw):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def math_node(nt, op, loc, a=None, b=None):
    n = node(nt, "ShaderNodeMath", loc, operation=op)
    if a is not None:
        n.inputs[0].default_value = a
    if b is not None:
        n.inputs[1].default_value = b
    return n


def surface_material(png, rot_keys):
    """Equirectangular albedo from object coordinates; longitude offset (degrees) keyframed for the turn."""
    m = bpy.data.materials.new("M_Pluto_Surface")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links
    tc = node(nt, "ShaderNodeTexCoord", (-1400, 0))
    sep = node(nt, "ShaderNodeSeparateXYZ", (-1200, 0))
    L.new(tc.outputs["Object"], sep.inputs[0])
    at = math_node(nt, "ARCTAN2", (-1000, 120))
    L.new(sep.outputs["Y"], at.inputs[0]); L.new(sep.outputs["X"], at.inputs[1])
    rot = node(nt, "ShaderNodeValue", (-1200, 300))
    rot.label = "lon_offset_rad"
    for f, deg in rot_keys:
        rot.outputs[0].default_value = math.radians(deg)
        rot.outputs[0].keyframe_insert("default_value", frame=f)
    add = math_node(nt, "ADD", (-800, 160)); L.new(at.outputs[0], add.inputs[0]); L.new(rot.outputs[0], add.inputs[1])
    div = math_node(nt, "DIVIDE", (-650, 160), b=2 * math.pi); L.new(add.outputs[0], div.inputs[0])
    u = math_node(nt, "FRACT", (-500, 160)); L.new(div.outputs[0], u.inputs[0])
    vl = node(nt, "ShaderNodeVectorMath", (-1000, -120), operation="LENGTH"); L.new(tc.outputs["Object"], vl.inputs[0])
    zn = math_node(nt, "DIVIDE", (-800, -80)); L.new(sep.outputs["Z"], zn.inputs[0]); L.new(vl.outputs["Value"], zn.inputs[1])
    asn = math_node(nt, "ARCSINE", (-650, -80)); L.new(zn.outputs[0], asn.inputs[0])
    v0 = math_node(nt, "DIVIDE", (-500, -80), b=math.pi); L.new(asn.outputs[0], v0.inputs[0])
    v = math_node(nt, "ADD", (-350, -80), b=0.5); L.new(v0.outputs[0], v.inputs[0])
    uv = node(nt, "ShaderNodeCombineXYZ", (-200, 40)); L.new(u.outputs[0], uv.inputs[0]); L.new(v.outputs[0], uv.inputs[1])
    tex = node(nt, "ShaderNodeTexImage", (0, 40), interpolation="Cubic", extension="REPEAT")
    tex.image = bpy.data.images.load(png)
    tex.image.colorspace_settings.name = "Non-Color"
    L.new(uv.outputs[0], tex.inputs["Vector"])
    ramp = node(nt, "ShaderNodeValToRGB", (250, 40))
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (0.03, 0.012, 0.008, 1)
    els[1].position, els[1].color = 1.0, (0.96, 0.92, 0.85, 1)
    for pos, col in ((0.30, (0.26, 0.09, 0.045, 1)), (0.58, (0.66, 0.47, 0.33, 1))):
        e = els.new(pos); e.color = col
    gt = math_node(nt, "GREATER_THAN", (150, 200), b=0.015); L.new(tex.outputs["Color"], gt.inputs[0])   # no-data (never imaged) = 0
    keep = math_node(nt, "MULTIPLY", (300, 200)); L.new(tex.outputs["Color"], keep.inputs[0]); L.new(gt.outputs[0], keep.inputs[1])
    inv = math_node(nt, "SUBTRACT", (300, 320), a=1.0); L.new(gt.outputs[0], inv.inputs[1])
    fillv = math_node(nt, "MULTIPLY", (450, 320), b=0.42); L.new(inv.outputs[0], fillv.inputs[0])
    v2 = math_node(nt, "ADD", (600, 200)); L.new(keep.outputs[0], v2.inputs[0]); L.new(fillv.outputs[0], v2.inputs[1])
    L.new(v2.outputs[0], ramp.inputs["Fac"])
    bump = node(nt, "ShaderNodeBump", (250, -220), invert=False)
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.002
    L.new(tex.outputs["Color"], bump.inputs["Height"])
    bsdf = node(nt, "ShaderNodeBsdfPrincipled", (550, 0))
    bsdf.inputs["Roughness"].default_value = 0.92
    L.new(ramp.outputs["Color"], bsdf.inputs["Base Color"]); L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    out = node(nt, "ShaderNodeOutputMaterial", (850, 0)); L.new(bsdf.outputs[0], out.inputs[0])
    return m


def flat_material(name, rgb, rough=0.85, emit=None, emit_strength=0.0, noise=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if noise:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 40.0
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.4
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def haze_material():
    """Thin blue limb haze (PIA21590): emission only at grazing angles, transparent elsewhere."""
    m = bpy.data.materials.new("M_Pluto_Haze")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); L = nt.links
    lw = node(nt, "ShaderNodeLayerWeight", (-600, 0)); lw.inputs["Blend"].default_value = 0.1
    pw = math_node(nt, "POWER", (-400, 0), b=8.0); L.new(lw.outputs["Facing"], pw.inputs[0])
    em = node(nt, "ShaderNodeEmission", (-200, -120)); em.inputs["Color"].default_value = (0.35, 0.6, 1.0, 1)
    em.inputs["Strength"].default_value = 0.5
    tr = node(nt, "ShaderNodeBsdfTransparent", (-200, 80))
    mix = node(nt, "ShaderNodeMixShader", (0, 0)); L.new(pw.outputs[0], mix.inputs[0])
    L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    out = node(nt, "ShaderNodeOutputMaterial", (200, 0)); L.new(mix.outputs[0], out.inputs[0])
    return m


def sphere(name, r, segs=256, rings=128, cut=False):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    if cut:
        kill = []
        for f in bm.faces:
            c = f.calc_center_median()
            if math.hypot(c.x, c.y) > 1e-6 and abs((math.degrees(math.atan2(c.y, c.x)) - WEDGE_CENTER + 180) % 360 - 180) < WEDGE_HALF:
                kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context="FACES")
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def half_annulus(name, az_deg, r0, r1, mat, steps=128):
    """Flat half-ring on the vertical plane at world azimuth az_deg (the slice's cut face), radii r0..r1."""
    d = (math.cos(math.radians(az_deg)), math.sin(math.radians(az_deg)))
    verts, faces = [], []
    for i in range(steps + 1):
        t = math.radians(-90 + 180 * i / steps)
        for r in (r0, r1):
            s, z = r * math.cos(t), r * math.sin(t)
            verts.append((s * d[0], s * d[1], z))
    for i in range(steps):
        a = 2 * i
        faces.append((a, a + 1, a + 3, a + 2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def world_stars(scene):
    w = bpy.data.worlds.new("W_Stars"); scene.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear(); L = nt.links
    tc = node(nt, "ShaderNodeTexCoord", (-800, 0))
    vor = node(nt, "ShaderNodeTexVoronoi", (-600, 0)); vor.inputs["Scale"].default_value = 420.0
    L.new(tc.outputs["Generated"], vor.inputs["Vector"])
    ramp = node(nt, "ShaderNodeValToRGB", (-400, 0))
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
    ramp.color_ramp.elements[1].position = 0.035; ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    L.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    bg = node(nt, "ShaderNodeBackground", (-150, 0)); bg.inputs["Strength"].default_value = 0.35
    L.new(ramp.outputs["Color"], bg.inputs["Color"])
    out = node(nt, "ShaderNodeOutputWorld", (100, 0)); L.new(bg.outputs[0], out.inputs[0])


def setup_device(scene, want):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    order = [] if want == "CPU" else (["OPTIX", "CUDA"] if want in ("auto", "", None) else [want, "CUDA"])
    for be in order:
        try:
            prefs.compute_device_type = be
            prefs.refresh_devices()
        except Exception:
            continue
        devs = [d for d in prefs.devices if d.type == be]
        if devs:
            for d in prefs.devices:
                d.use = d.type == be
            scene.cycles.device = "GPU"
            return {"device": be, "names": [d.name for d in devs]}
    scene.cycles.device = "CPU"
    return {"device": "CPU", "names": []}


def build_scene(name, P, res_pct, device):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    dev = setup_device(sc, device)
    sc.cycles.samples = P["samples"]
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, res_pct
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, P["frames"]
    try:
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.exposure = -0.4
    except Exception:
        sc.view_settings.view_transform = "Filmic"
    world_stars(sc)
    png = albedo_path()
    # longitude offset so the heart (HEART_LON) sits at world azimuth heart_az: lon = azimuth + offset
    k0, k1 = (HEART_LON - P["heart_az"][0]), (HEART_LON - P["heart_az"][1])
    surf = surface_material(png, [(1, k0), (P["frames"], k1)])
    for fc in (bpy.data.materials["M_Pluto_Surface"].node_tree.animation_data.action.fcurves
               if bpy.data.materials["M_Pluto_Surface"].node_tree.animation_data else []):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
    planet = sphere("Pluto", R_ICE, cut=P["cut"])
    planet.data.materials.append(surf)
    haze = sphere("Haze", R_ICE * 1.02, segs=256, rings=128, cut=P["cut"])
    haze.data.materials.append(haze_material())
    if P["cut"]:
        ice = flat_material("M_Ice", (0.80, 0.86, 0.92), rough=0.7, noise=True)
        ocean = flat_material("M_Ocean", (0.02, 0.16, 0.24), rough=0.35, emit=(0.04, 0.30, 0.42), emit_strength=0.12, noise=True)   # match test 1: teal fill, not a flat glow
        rock = flat_material("M_Rock", (0.42, 0.33, 0.25), rough=0.9, noise=True)   # match test 1: the core must read, not sit in shadow
        for az in (WEDGE_CENTER + WEDGE_HALF, WEDGE_CENTER - WEDGE_HALF):
            half_annulus(f"Cut_ice_{az:+.0f}", az, R_OCEAN, R_ICE, ice)
            half_annulus(f"Cut_ocean_{az:+.0f}", az, R_CORE, R_OCEAN, ocean)
            half_annulus(f"Cut_core_{az:+.0f}", az, 0.0, R_CORE, rock)
    sun_d = bpy.data.lights.new("Sun", "SUN"); sun_d.energy = P["sun_energy"]; sun_d.angle = math.radians(0.3)
    sun = bpy.data.objects.new("Sun", sun_d); sc.collection.objects.link(sun)
    sx, sy, sz = cam_pos(P["sun_az"], P["sun_el"], 1.0)
    sun.rotation_euler = (0, 0, 0)
    sun.rotation_mode = "QUATERNION"
    from mathutils import Vector
    sun.rotation_quaternion = Vector((-sx, -sy, -sz)).to_track_quat("-Z", "Y")
    if P.get("fill"):   # weak cool fill from the other side, so the shadowed cut face still reads
        fd = bpy.data.lights.new("Fill", "SUN"); fd.energy = P["fill"]; fd.color = (0.75, 0.85, 1.0)
        fl = bpy.data.objects.new("Fill", fd); sc.collection.objects.link(fl); fl.rotation_mode = "QUATERNION"
        fx, fy, fz = cam_pos(P["cam_az"][1] + 70.0, 10.0, 1.0)
        fl.rotation_quaternion = Vector((-fx, -fy, -fz)).to_track_quat("-Z", "Y")
    if P.get("cut"):   # match test 1: a soft key from camera-left into the slice, like a product shot
        kd = bpy.data.lights.new("SliceKey", "SUN"); kd.energy = P.get("slice_key", 2.5); kd.angle = math.radians(8)
        kl = bpy.data.objects.new("SliceKey", kd); sc.collection.objects.link(kl); kl.rotation_mode = "QUATERNION"
        kx, ky, kz = cam_pos(P["cam_az"][1] - 25.0, 20.0, 1.0)
        kl.rotation_quaternion = Vector((-kx, -ky, -kz)).to_track_quat("-Z", "Y")
    cd = bpy.data.cameras.new("Cam"); cd.lens = P["lens"]; cd.clip_end = 1000
    cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    tgt = bpy.data.objects.new("Target", None); sc.collection.objects.link(tgt)
    tr = cam.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    for f in range(1, P["frames"] + 1, 8):
        t = ease((f - 1) / max(1, P["frames"] - 1))
        cam.location = cam_pos(lerp(*P["cam_az"], t), lerp(*P["cam_el"], t), lerp(*P["cam_dist"], t))
        cam.keyframe_insert("location", frame=f)
    t = 1.0
    cam.location = cam_pos(P["cam_az"][1], P["cam_el"][1], P["cam_dist"][1]); cam.keyframe_insert("location", frame=P["frames"])
    return sc, dev


def render_stills(sc, frames, sdir, name):
    paths, times = [], []
    for f in frames:
        sc.frame_set(f)
        p = os.path.join(sdir, f"{name}_f{f:03d}.png")
        sc.render.filepath = p
        sc.render.image_settings.file_format = "PNG"
        t0 = time.time(); bpy.ops.render.render(write_still=True); times.append(time.time() - t0)
        paths.append(p)
        log(f"still {p} in {times[-1]:.1f} s")
    return paths, times


def render_full(sc, sdir, name, P):
    fdir = os.path.join(sdir, "frames"); os.makedirs(fdir, exist_ok=True)
    sc.render.filepath = os.path.join(fdir, "f_")
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "16"
    t0 = time.time(); bpy.ops.render.render(animation=True)
    mp4 = os.path.join(sdir, f"{name}_1080p24.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-i", os.path.join(fdir, "f_%04d.png"),
                    "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", mp4], check=False)
    return fdir, time.time() - t0, mp4 if os.path.exists(mp4) else None


def parse(argv):
    a = {"mode": "preview", "frames": "", "res_pct": 0, "set": [], "device": "", "out": "out", "job": "", "shot": ""}
    i = 0
    while i < len(argv):
        k = argv[i]
        if k in ("--mode", "--frames", "--out", "--job", "--shot", "--device", "--res-pct", "--pack"):
            a[k[2:].replace("-", "_")] = argv[i + 1]; i += 2
        elif k == "--set":
            a["set"].append(argv[i + 1]); i += 2
        else:
            i += 1
    return a


def pack(zip_path):
    import zipfile
    job = {"name": os.path.splitext(os.path.basename(zip_path))[0], "script": "dc03_hero_shots.py",
           "shots": list(SHOTS), "blender_version": "4.3.2", "device": "auto"}
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("job.json", json.dumps(job, indent=1))
        z.write(os.path.abspath(__file__), "dc03_hero_shots.py")
        z.writestr("assets/README.txt", "The Pluto mosaic is downloaded on Colab by the shot script (USGS, 296 MB).\n")
    print("packed", zip_path)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    a = parse(argv)
    if a.get("pack"):
        pack(a["pack"]); return 0
    names = [a["shot"]] if a["shot"] else list(SHOTS)
    for name in names:
        P = dict(SHOTS[name])
        for kv in a["set"]:
            k, v = kv.split("=", 1)
            P[k] = type(P[k])(float(v)) if isinstance(P.get(k), (int, float)) else v
        pl = plan(name, P)
        print(json.dumps(pl, indent=1))
        if a["mode"] == "plan" or not IN_BLENDER:
            continue
        res_pct = int(a["res_pct"] or (50 if a["mode"] == "preview" else 100))
        sdir = os.path.join(a["out"], name); os.makedirs(sdir, exist_ok=True)
        t0 = time.time()
        sc, dev = build_scene(name, P, res_pct, a["device"] or "auto")
        result = {"shot": name, "mode": a["mode"], "params": P, "checks": pl["checks"], "device": dev,
                  "res_pct": res_pct, "samples": P["samples"], "build_s": round(time.time() - t0, 1),
                  "blender": bpy.app.version_string, "light_check": [{"status": "off"}]}
        if a["mode"] in ("preview", "frames"):
            fr = [int(x) for x in a["frames"].split(",") if x.strip()] if a["mode"] == "frames" else [(P["frames"] + 1) // 2]
            paths, times = render_stills(sc, fr, sdir, name)
            result.update({"stills": paths, "still_s": [round(x, 1) for x in times]})
        else:
            fdir, secs, mp4 = render_full(sc, sdir, name, P)
            result.update({"frames_dir": fdir, "render_s": round(secs, 1), "s_per_frame": round(secs / P["frames"], 2),
                           "mp4": mp4})
        json.dump(result, open(os.path.join(sdir, f"{name}_result.json"), "w"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    code = main()
    if not IN_BLENDER:
        raise SystemExit(code)
