"""DC-03 match test 4: NASA New Horizons model (NASA VTAD, science.nasa.gov) as a hero spacecraft still.

Look target (OBSERVED, Primal Space Voyager video 1:04): low angle, matte white and gold materials, strong key
light from one side, soft fill, shallow depth of field. Background (navy haze, blurred dust) is added in finishing,
so this render has a transparent film.

Run: blender -b --factory-startup -P dc03_spacecraft_hero.py -- --glb New_Horizons.glb --out /content/m4 [--samples 96]
Writes angle_A.png, angle_B.png, angle_C.png (RGBA, 1920x1080).
"""
import bpy, sys, math, os, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--glb", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--samples", type=int, default=96)
ap.add_argument("--anim", action="store_true")
ap.add_argument("--frames", type=int, default=120)
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=a.glb)
objs = [o for o in sc.objects if o.type == "MESH"]

# normalise: centre at origin, largest side 2 units
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
size = max(mx - mn); ctr = (mx + mn) / 2
root = bpy.data.objects.new("Root", None); sc.collection.objects.link(root)
for o in sc.objects:
    if o.parent is None and o is not root:
        o.parent = root
root.location = -ctr * (2.0 / size); root.scale = (2.0 / size,) * 3
print("bbox", tuple(round(v, 3) for v in mn), tuple(round(v, 3) for v in mx))

# materials: keep NASA textures, make finishes matte like the reference (no mirror shine)
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Roughness"].default_value = max(0.45, n.inputs["Roughness"].default_value)
            if "foil" in m.name.lower():
                n.inputs["Metallic"].default_value = 0.3
                n.inputs["Roughness"].default_value = 0.62
                n.inputs["Base Color"].default_value = (0.70, 0.52, 0.22, 1)   # round 3: duller, less yellow foil

# world: near-black navy, very low, so the model's shadow side stays dark
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.012, 0.035, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

def sun(name, energy, az, el, angle=2.0, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, "SUN"); d.energy = energy; d.angle = math.radians(angle); d.color = color
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o)
    v = Vector((math.cos(math.radians(el)) * math.cos(math.radians(az)), math.cos(math.radians(el)) * math.sin(math.radians(az)), math.sin(math.radians(el))))
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (-v).to_track_quat("-Z", "Y")

sun("Key", 3.6, 75, 32)                                  # round 3: side key, about 90 deg from the camera                                  # hard white key from one side
sun("Fill", 0.06, 200, 10, 30, (0.55, 0.7, 1.0))         # round 2: almost no fill, near-black shadow side
sun("Rim", 1.4, 335, 35, 5, (0.8, 0.88, 1.0))          # round 3: rim from behind (was beside the camera)
sun("Rim2", 1.2, 295, 15, 5, (0.75, 0.85, 1.0))         # movement round 2: edge light behind-right, so dark parts keep an outline            # rim to separate the edges from the background

cd = bpy.data.cameras.new("Cam"); cd.lens = 50; cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.2
cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new("Tgt", None); sc.collection.objects.link(tgt); cd.dof.focus_object = tgt

r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = 1920, 1080; r.film_transparent = True
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"
sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -0.35
try:
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"; p.get_devices()
    for d in p.devices: d.use = True
    sc.cycles.device = "GPU"
except Exception as e:
    print("GPU setup failed, CPU", e)


def lerp(a, b, t): return a + (b - a) * t
from mathutils import Quaternion


def place(az, el, dist, roll):
    cam.location = (dist * math.cos(math.radians(el)) * math.cos(math.radians(az)),
                    dist * math.cos(math.radians(el)) * math.sin(math.radians(az)),
                    dist * math.sin(math.radians(el)))
    q = (-cam.location).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(roll))
    cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = q


# v7 study (2026-12-19, rounds 5 and 6): ONE slow camera move per shot at constant speed (no ease-in, no swoop),
# one small object action inside it (the craft turns a few degrees), cut while it still moves.
# Views: (azimuth, elevation; negative = low angle looking up, distance, roll in degrees). Dish face visible at az ~160.
VIEWS = {"M1": (160, 12, 6.2, 6), "M2": (148, 16, 6.6, 8), "M3": (172, 8, 5.9, 5)}   # round 2: above, white dish face shows
MOVE = ((156, 12, 6.6, 6), (164, 12, 6.1, 5))      # 5 s slow push and drift, linear
if a.anim:
    sc.frame_start, sc.frame_end = 1, a.frames; r.fps = 24
    yaw0 = root.rotation_euler[2]
    for fr in range(1, a.frames + 1):
        t = (fr - 1) / max(1, a.frames - 1)
        place(*[lerp(x, y, t) for x, y in zip(*MOVE)])
        cam.keyframe_insert("location", frame=fr); cam.keyframe_insert("rotation_quaternion", frame=fr)
        root.rotation_euler[2] = yaw0 + math.radians(4.0 * t)                # the object acts: a slow 4 degree turn
        root.keyframe_insert("rotation_euler", frame=fr)
    for fc in list(cam.animation_data.action.fcurves) + list(root.animation_data.action.fcurves):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    r.filepath = os.path.join(a.out, "fly_####")
    bpy.ops.render.render(animation=True)
    print("wrote anim", a.frames)
    raise SystemExit(0)

for k, v in VIEWS.items():
    place(*v)
    r.filepath = os.path.join(a.out, f"view_{k}.png")
    bpy.ops.render.render(write_still=True)
    print("wrote", r.filepath)
