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
                n.inputs["Metallic"].default_value = 0.6
                n.inputs["Roughness"].default_value = 0.55

# world: near-black navy, very low, so the model's shadow side stays dark
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.012, 0.035, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

def sun(name, energy, az, el, angle=2.0, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, "SUN"); d.energy = energy; d.angle = math.radians(angle); d.color = color
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o)
    v = Vector((math.cos(math.radians(el)) * math.cos(math.radians(az)), math.cos(math.radians(el)) * math.sin(math.radians(az)), math.sin(math.radians(el))))
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (-v).to_track_quat("-Z", "Y")

sun("Key", 3.0, 30, 25)                                  # hard white key from one side
sun("Fill", 0.35, 200, 10, 30, (0.55, 0.7, 1.0))         # cool soft fill, like the blue haze bounce
sun("Rim", 1.6, 150, 45, 5, (0.8, 0.88, 1.0))            # rim to separate the edges from the background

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


def ease(t): return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
# fixes 1 and 2: low tilted angle, craft smaller in frame. Motion per the measured Primal Space pattern:
# slow drift push-in (frames 1-72), then a 2 s swoop: push, orbit and roll together (frames 73-120).
KEYS = [(1, -25, -26, 8.2, 9), (72, -15, -23, 7.4, 7), (120, 40, -8, 4.9, -5)]
def cam_at(f):
    for (f0, *a0), (f1, *a1) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1:
            t = ease((f - f0) / (f1 - f0)) if f0 > 1 else (f - f0) / (f1 - f0)
            return [lerp(x, y, t) for x, y in zip(a0, a1)]
    return KEYS[-1][1:]
if a.anim:
    sc.frame_start, sc.frame_end = 1, a.frames; r.fps = 24
    for f in range(1, a.frames + 1):
        az, el, dist, roll = cam_at(f)
        cam.location = (dist * math.cos(math.radians(el)) * math.cos(math.radians(az)),
                        dist * math.cos(math.radians(el)) * math.sin(math.radians(az)),
                        dist * math.sin(math.radians(el)))
        q = (-cam.location).to_track_quat("-Z", "Y")
        from mathutils import Quaternion
        q = q @ Quaternion((0, 0, 1), math.radians(roll))
        cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    r.filepath = os.path.join(a.out, "fly_####")
    bpy.ops.render.render(animation=True)
    print("wrote anim", a.frames)
    raise SystemExit(0)

# three angles: azimuth, elevation (negative = low angle looking up), distance
ANGLES = {"A": (-35, -18, 5.2), "B": (40, -10, 4.6), "C": (160, 12, 5.6)}
for k, (az, el, dist) in ANGLES.items():
    cam.location = (dist * math.cos(math.radians(el)) * math.cos(math.radians(az)),
                    dist * math.cos(math.radians(el)) * math.sin(math.radians(az)),
                    dist * math.sin(math.radians(el)))
    cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (-cam.location).to_track_quat("-Z", "Y")
    r.filepath = os.path.join(a.out, f"angle_{k}.png")
    bpy.ops.render.render(write_still=True)
    print("wrote", r.filepath)
