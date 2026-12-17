"""Build a cinematic night-city showcase around a downloaded Sketchfab vehicle.

Run from repository root:
  blender -b -P scripts/build_scene.py -- --model models/inbox/<vehicle>.glb --out renders/road_scene.blend --preview renders/road_preview.png

The vehicle is displayed parked. No collision, fire, or explosion simulation.
"""
import bpy, sys, os, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument("--model", required=True)
p.add_argument("--out", default="renders/road_scene.blend")
p.add_argument("--preview", default="")
p.add_argument("--samples", type=int, default=32)
a = p.parse_args(argv)
if not os.path.isfile(a.model):
    raise SystemExit("Model file not found: " + a.model)

# Build a fresh scene without modifying the downloaded source file.
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = 100
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 144
sc.view_settings.view_transform = "AgX"

# Deep blue twilight sky with a low sun just below the horizon.
world = bpy.data.worlds.new("Blue-hour city sky")
sc.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wn.clear()
bg = wn.new("ShaderNodeBackground")
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_elevation = math.radians(-2.5)
sky.sun_rotation = math.radians(225)
sky.air_density = 1.15
sky.dust_density = 2.0
bg.inputs["Strength"].default_value = 0.28
world.node_tree.links.new(sky.outputs["Color"], bg.inputs["Color"])
out_world = wn.new("ShaderNodeOutputWorld")
world.node_tree.links.new(bg.outputs["Background"], out_world.inputs["Surface"])

def material(name, color, rough=0.5, metal=0.0, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if emission:
        key = "Emission Color" if "Emission Color" in bs.inputs else "Emission"
        bs.inputs[key].default_value = (*emission, 1)
        bs.inputs["Emission Strength"].default_value = strength
    return m

asphalt = material("Wet dark asphalt", (0.012, 0.021, 0.029), 0.19, 0.32)
# Subtle procedural roughness variation gives the road a damp, uneven sheen.
nt = asphalt.node_tree
noise = nt.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 38
noise.inputs["Detail"].default_value = 3
ramp = nt.nodes.new("ShaderNodeMapRange")
ramp.inputs["From Min"].default_value = 0.15
ramp.inputs["From Max"].default_value = 0.85
ramp.inputs["To Min"].default_value = 0.12
ramp.inputs["To Max"].default_value = 0.32
nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
nt.links.new(ramp.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Roughness"])

concrete = material("Sidewalk concrete", (0.055, 0.067, 0.075), 0.82)
building = material("Distant blue charcoal buildings", (0.012, 0.025, 0.041), 0.88)
cyan = material("Cyan architectural glow", (0.01, 0.12, 0.16), 0.28, 0.2, (0.0, 0.42, 0.65), 2.2)
teal = material("Teal accent", (0.015, 0.14, 0.095), 0.3, 0.1, (0.02, 0.42, 0.19), 1.5)
amber = material("Warm sodium lamps", (0.65, 0.28, 0.08), 0.3, 0.0, (1.0, 0.28, 0.06), 4.0)
lane = material("Reflective lane paint", (0.38, 0.42, 0.43), 0.28, 0.15)

def cube(name, loc, scale, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        o.data.materials.append(mat)
    if bevel:
        mod = o.modifiers.new("Soft edge highlights", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return o

# Import complete downloaded glTF/GLB with supplied materials and textures.
ext = os.path.splitext(a.model)[1].lower()
if ext not in (".glb", ".gltf"):
    raise SystemExit("Use the Sketchfab .glb or .gltf download for this pipeline.")
bpy.ops.import_scene.gltf(filepath=os.path.abspath(a.model))
vehicle = [o for o in sc.objects if o.type == "MESH"]
if not vehicle:
    raise SystemExit("No mesh objects found after importing the vehicle.")

# Calculate model bounds and uniformly scale the complete imported assembly.
deps = bpy.context.evaluated_depsgraph_get()
points = []
for obj in vehicle:
    ev = obj.evaluated_get(deps)
    points.extend([ev.matrix_world @ Vector(c) for c in ev.bound_box])
lo = Vector((min(v.x for v in points), min(v.y for v in points), min(v.z for v in points)))
hi = Vector((max(v.x for v in points), max(v.y for v in points), max(v.z for v in points)))
dims = hi - lo
scale = 4.8 / max(dims.x, dims.y, dims.z, 0.001)
for obj in vehicle:
    obj.location = (obj.location - lo) * scale
    obj.scale *= scale

deps = bpy.context.evaluated_depsgraph_get()
points = []
for obj in vehicle:
    ev = obj.evaluated_get(deps)
    points.extend([ev.matrix_world @ Vector(c) for c in ev.bound_box])
lo = Vector((min(v.x for v in points), min(v.y for v in points), min(v.z for v in points)))
hi = Vector((max(v.x for v in points), max(v.y for v in points), max(v.z for v in points)))
center = (lo + hi) * 0.5
for obj in vehicle:
    obj.location.x -= center.x
    obj.location.y -= center.y
    obj.location.z -= lo.z

# Wet boulevard, raised sidewalks, and dashed reflective lane markings.
cube("Main wet boulevard", (0, 0, -0.16), (19, 78, 0.28), asphalt)
cube("Left sidewalk", (-10.0, 0, -0.02), (1.3, 78, 0.42), concrete, 0.06)
cube("Right sidewalk", (10.0, 0, -0.02), (1.3, 78, 0.42), concrete, 0.06)
for y in range(-34, 38, 7):
    cube("Dashed lane marking", (0, y, -0.005), (0.13, 2.7, 0.018), lane, 0.015)
for side in (-1, 1):
    for i in range(9):
        y = -32 + i * 8
        h = 8 + (i % 4) * 2.4
        x = side * (14.0 + (i % 2) * 1.5)
        cube("City block silhouette", (x, y, h/2), (8, 7, h), building, 0.08)
        # Sparse glowing windows facing the camera-side street.
        for z in (2.0, 4.2, 6.4, 8.6):
            if z < h:
                wx = side * 9.92
                cube("Lit building window", (wx, y, z), (0.035, 0.85, 0.55), cyan if i % 2 else amber, 0.015)

# Street lamps with warm pools and visible poles.
for side in (-1, 1):
    for y in (-24, -8, 8, 24):
        x = side * 8.1
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.065, depth=6.6, location=(x, y, 3.3))
        pole = bpy.context.object
        pole.name = "Street lamp pole"
        pole.data.materials.append(concrete)
        cube("Street lamp arm", (x - side*0.42, y, 6.45), (0.9, 0.08, 0.08), concrete)
        bpy.ops.object.light_add(type="AREA", location=(x - side*0.72, y, 6.15))
        lamp = bpy.context.object
        lamp.name = "Warm street light"
        lamp.data.energy = 720
        lamp.data.shape = "DISK"
        lamp.data.size = 3.2
        lamp.data.color = (1.0, 0.48, 0.24)
        lamp.rotation_euler = (0, 0, 0)

# Large soft key/rim lights reveal the vehicle's real materials.
target = Vector((0, 0, 1.15))
for loc, energy, color, size in [
    ((-6, -5, 7), 1850, (0.25, 0.62, 1.0), 5.5),
    ((5, 4, 6), 2100, (0.05, 1.0, 0.52), 4.5),
    ((0, -1, 9), 1250, (1.0, 0.52, 0.27), 4.0),
]:
    bpy.ops.object.light_add(type="AREA", location=loc)
    light = bpy.context.object
    light.name = "Cinematic vehicle softbox"
    light.data.energy = energy
    light.data.color = color
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (target - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

# Smooth low-angle orbit with a slight push-in, 6 seconds at 24 fps.
bpy.ops.object.empty_add(type="PLAIN_AXES", location=target)
look = bpy.context.object
look.name = "Vehicle camera focus"
bpy.ops.object.camera_add(location=(8, -12, 4.5))
cam = bpy.context.object
cam.name = "Cinematic orbit camera"
sc.camera = cam
cam.data.lens = 48
track = cam.constraints.new(type="TRACK_TO")
track.target = look
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"
for frame, angle, radius in ((1, -0.92, 12.8), (72, 0.0, 11.8), (144, 0.92, 12.8)):
    cam.location = (math.sin(angle)*radius, math.cos(angle)*radius, 4.2 + 0.35*math.sin(angle*2))
    cam.keyframe_insert(data_path="location", frame=frame)
if cam.animation_data and cam.animation_data.action:
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"

# Restrained highlight bloom.
sc.use_nodes = True
nodes = sc.node_tree.nodes
nodes.clear()
rl = nodes.new("CompositorNodeRLayers")
glare = nodes.new("CompositorNodeGlare")
glare.glare_type = "FOG_GLOW"
glare.threshold = 1.8
glare.quality = "HIGH"
comp = nodes.new("CompositorNodeComposite")
sc.node_tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
sc.node_tree.links.new(glare.outputs["Image"], comp.inputs["Image"])

sc.frame_set(1)
sc.render.image_settings.file_format = "PNG"
# Pack downloaded glTF textures/images into the .blend before the temporary
# download directory is removed by the API downloader.
bpy.ops.file.pack_all()
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))
print("Saved Blender scene:", a.out)
if a.preview:
    os.makedirs(os.path.dirname(os.path.abspath(a.preview)), exist_ok=True)
    sc.render.filepath = os.path.abspath(a.preview)
    sc.render.resolution_x = 960
    sc.render.resolution_y = 540
    sc.render.resolution_percentage = 100
    sc.cycles.samples = min(a.samples, 24)
    bpy.ops.render.render(write_still=True)
    print("Saved preview:", a.preview)
