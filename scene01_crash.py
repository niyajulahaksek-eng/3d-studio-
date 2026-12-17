"""Scene 01 (prototype): night road, car hits a stack of LPG cylinders (rigid-body physics).
Car is a PLACEHOLDER made of primitives - swap in a real car model later.

Run:  python3 scene01_crash.py --out previews --samples 48 --res 960 540
      python3 scene01_crash.py --out previews --frames 1 12 24 32 40 56
Saves the .blend next to the script (scene01_crash.blend) when --save is given.
"""
import sys, math, argparse, os
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="previews")
ap.add_argument("--samples", type=int, default=48)
ap.add_argument("--res", type=int, nargs=2, default=[960, 540])
ap.add_argument("--frames", type=int, nargs="*", default=[1, 14, 26, 34, 44, 70])
ap.add_argument("--end", type=int, default=72)
ap.add_argument("--save", action="store_true")
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.render.resolution_x, sc.render.resolution_y = a.res
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = a.end
vt = bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items.keys()
sc.view_settings.view_transform = "AgX" if "AgX" in vt else "Filmic"
sc.view_settings.exposure = 0.8

# ---------- world: night sky ----------
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.02, 0.035, 0.07, 1); bg.inputs["Strength"].default_value = 0.6

def mat(name, col, rough=0.5, metal=0.0, emit=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit is not None:
        for k in ("Emission Color", "Emission"):
            if k in b.inputs: b.inputs[k].default_value = (*emit, 1)
        if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = es
    return m

asphalt = mat("Asphalt", (0.025, 0.025, 0.03), rough=0.38)
# subtle noise on roughness/bump so the road is not a flat mirror
nt = asphalt.node_tree; b = nt.nodes["Principled BSDF"]
noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 60; noise.inputs["Detail"].default_value = 10
ramp = nt.nodes.new("ShaderNodeMapRange"); ramp.inputs["To Min"].default_value = 0.3; ramp.inputs["To Max"].default_value = 0.75
bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"]); nt.links.new(ramp.outputs["Result"], b.inputs["Roughness"])
nt.links.new(noise.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
concrete = mat("Concrete", (0.12, 0.115, 0.105), rough=0.85)
wall_m = mat("Wall", (0.18, 0.14, 0.10), rough=0.9)
red = mat("LPGred", (0.55, 0.03, 0.02), rough=0.32, metal=0.2)
steel = mat("Steel", (0.5, 0.5, 0.52), rough=0.3, metal=1.0)
car_paint = mat("CarPaint", (0.55, 0.57, 0.6), rough=0.18, metal=0.6)
black = mat("Black", (0.01, 0.01, 0.012), rough=0.6)
glass = mat("Glass", (0.02, 0.03, 0.04), rough=0.05, metal=0.2)
lamp = mat("Lamp", (1, 0.8, 0.5), emit=(1.0, 0.65, 0.3), es=40)
head = mat("Head", (1, 1, 0.9), emit=(1.0, 0.95, 0.8), es=60)

def rb(o, typ="PASSIVE"):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.rigidbody.object_add(); o.rigid_body.type = typ
    return o

def add(op, m, **kw):
    op(**kw); o = bpy.context.object
    if m: o.data.materials.append(m)
    return o

# ---------- environment ----------
road = add(bpy.ops.mesh.primitive_plane_add, asphalt, size=80, location=(0, 0, 0))
kerb = add(bpy.ops.mesh.primitive_cube_add, concrete, size=1, location=(0, 5.2, 0.08)); kerb.scale = (40, 3.0, 0.16)
shopwall = add(bpy.ops.mesh.primitive_cube_add, wall_m, size=1, location=(0, 9.5, 2.0)); shopwall.scale = (14, 0.4, 4)
door = add(bpy.ops.mesh.primitive_cube_add, mat("ShopLight", (1, 0.9, 0.7), emit=(1.0, 0.75, 0.4), es=6), size=1, location=(-3.5, 9.25, 1.3)); door.scale = (2.2, 0.05, 2.4)
for o in (road, kerb, shopwall):
    rb(o, "PASSIVE"); o.rigid_body.collision_shape = "BOX"

# streetlight
pole = add(bpy.ops.mesh.primitive_cylinder_add, steel, radius=0.08, depth=6, location=(3.5, 6.2, 3.0))
arm = add(bpy.ops.mesh.primitive_cylinder_add, steel, radius=0.05, depth=2.0, location=(2.6, 6.2, 5.9)); arm.rotation_euler[1] = math.radians(90)
bulb = add(bpy.ops.mesh.primitive_uv_sphere_add, lamp, radius=0.22, location=(1.7, 6.2, 5.8))
bpy.ops.object.light_add(type="SPOT", location=(1.7, 6.2, 5.7))
sl = bpy.context.object; sl.data.energy = 4500; sl.data.spot_size = math.radians(100); sl.data.spot_blend = 0.6
sl.data.color = (1.0, 0.72, 0.4); sl.rotation_euler = (math.radians(8), 0, 0)
sl.data.shadow_soft_size = 0.25

# ---------- LPG cylinders (active rigid bodies) ----------
def lpg(loc):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.17, depth=0.5, location=loc, vertices=32)
    c = bpy.context.object; c.data.materials.append(red)
    bv = c.modifiers.new("b", "BEVEL"); bv.width = 0.05; bv.segments = 5
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.1, location=(loc[0], loc[1], loc[2] + 0.3))
    v = bpy.context.object; v.data.materials.append(steel)
    bpy.ops.object.select_all(action="DESELECT"); c.select_set(True); v.select_set(True)
    bpy.context.view_layer.objects.active = c; bpy.ops.object.join()
    rb(c, "ACTIVE")
    c.rigid_body.mass = 14; c.rigid_body.collision_shape = "CONVEX_HULL"
    c.rigid_body.friction = 0.6; c.rigid_body.restitution = 0.25
    c.rigid_body.linear_damping = 0.05; c.rigid_body.angular_damping = 0.1
    return c
cyls = []
for r, y in enumerate((2.6, 3.05)):
    for i in range(5):
        cyls.append(lpg((0.0 + (i - 2) * 0.4 + 0.2 * r, y, 0.27)))
for z in (0.82,):
    for i in range(3):
        cyls.append(lpg((-0.4 + i * 0.4 + 0.1, 2.82, z + 0.0)))

# ---------- car (placeholder) ----------
parts = []
body = add(bpy.ops.mesh.primitive_cube_add, car_paint, size=1, location=(0, 0, 0.62)); body.scale = (2.1, 0.9, 0.38); parts.append(body)
cab = add(bpy.ops.mesh.primitive_cube_add, glass, size=1, location=(-0.2, 0, 1.05)); cab.scale = (1.2, 0.8, 0.32); parts.append(cab)
for sx in (-1.3, 1.3):
    for sy in (-0.85, 0.85):
        wh = add(bpy.ops.mesh.primitive_cylinder_add, black, radius=0.34, depth=0.25, location=(sx, sy, 0.34)); wh.rotation_euler[0] = math.radians(90); parts.append(wh)
for sy in (-0.6, 0.6):
    hl = add(bpy.ops.mesh.primitive_cube_add, head, size=1, location=(2.1, sy, 0.7)); hl.scale = (0.04, 0.2, 0.1); parts.append(hl)
bpy.ops.object.select_all(action="DESELECT")
for p in parts: p.select_set(True)
bpy.context.view_layer.objects.active = body; bpy.ops.object.join()
car = body; car.name = "Car"
for p in car.modifiers: pass
bv = car.modifiers.new("b", "BEVEL"); bv.width = 0.05; bv.segments = 3
rb(car, "ACTIVE"); car.rigid_body.kinematic = True
car.rigid_body.collision_shape = "CONVEX_HULL"; car.rigid_body.mass = 1400
# drive along +Y toward the cylinders: rotate car to face +Y
car.rotation_euler[2] = math.radians(90)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
def keyloc(f, y):
    car.location = (0.15, y, 0.0); car.keyframe_insert("location", frame=f)
keyloc(1, -17.0); keyloc(30, -1.0); keyloc(38, 0.85); keyloc(46, 1.25)
for sy in (-0.6, 0.6):
    bpy.ops.object.light_add(type="SPOT", location=(0, 0, 0))
    h = bpy.context.object; h.data.energy = 1800; h.data.spot_size = math.radians(55); h.data.spot_blend = 0.5
    h.data.color = (1.0, 0.97, 0.88); h.parent = car
    h.location = (2.15, sy, 0.7); h.rotation_euler = (0, math.radians(86), 0)

# ---------- rigid body world ----------
rw = sc.rigidbody_world
rw.point_cache.frame_start = 1; rw.point_cache.frame_end = a.end
rw.substeps_per_frame = 12; rw.solver_iterations = 20
sc.gravity = (0, 0, -9.81)

# ---------- camera: low dolly-in ----------
bpy.ops.object.camera_add(location=(-6.0, -3.8, 0.9))
cam = bpy.context.object; sc.camera = cam; cam.data.lens = 35
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0; cam.data.dof.focus_distance = 8.5
def aim(loc, tgt):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location"); cam.keyframe_insert("rotation_euler")
bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"
sc.frame_set(1); aim((-6.0, -3.8, 0.9), (0.2, 2.2, 0.8))
sc.frame_set(a.end); aim((-4.2, -1.5, 0.85), (0.4, 2.6, 0.55))
sc.frame_set(1)

# ---------- simulate + render picked frames ----------
sc.render.image_settings.file_format = "PNG"
wanted = set(a.frames)
for f in range(1, a.end + 1):
    sc.frame_set(f)
    if f in wanted:
        sc.render.filepath = os.path.join(a.out, f"scene01_f{f:03d}.png")
        bpy.ops.render.render(write_still=True)
        print("rendered", f, flush=True)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("scene01_crash.blend"))
print("DONE")
