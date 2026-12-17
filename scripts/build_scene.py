"""Build a cinematic, non-impact night street showcase around a real Sketchfab car model.

Run from repository root:
  blender -b -P scripts/build_scene.py -- --model models/<downloaded-model-folder>/<file>.gltf --out renders/road_scene.blend
Optional preview:
  blender -b -P scripts/build_scene.py -- --model ... --out renders/road_scene.blend --preview renders/road_preview.png

This is a static parked-car scene with an animated camera orbit. It intentionally
does not simulate collisions, fuel cylinders, fires, or explosions.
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

# Clear only this newly generated scene; never touch existing preview files.
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.resolution_percentage = 100
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 120
sc.view_settings.view_transform = "AgX"

world = bpy.data.worlds.new("Midnight city"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.006, 0.012, 0.02, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.22

def material(name, color, rough=0.5, metal=0.0, emission=None, strength=0.0):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1); m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if emission:
        key = "Emission Color" if "Emission Color" in bs.inputs else "Emission"
        bs.inputs[key].default_value = (*emission, 1)
        bs.inputs["Emission Strength"].default_value = strength
    return m

asphalt = material("Rain-dark asphalt", (0.018, 0.025, 0.03), 0.22, 0.28)
curbmat = material("Concrete", (0.09, 0.11, 0.12), 0.8)
buildingmat = material("Distant charcoal buildings", (0.025, 0.04, 0.05), 0.9)
cyan = material("Cyan neon", (0.01, 0.25, 0.28), 0.25, 0.25, (0.0, 0.7, 0.8), 3.0)
green = material("Neon green", (0.02, 0.22, 0.08), 0.25, 0.1, (0.05, 0.8, 0.18), 2.0)
warm = material("Warm street lamps", (0.8, 0.45, 0.18), 0.3, 0.0, (1.0, 0.42, 0.12), 5.0)

def cube(name, loc, scale, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat: o.data.materials.append(mat)
    return o

# Road, sidewalks and restrained urban silhouettes.
cube("Road", (0,0,-0.12), (18,70,0.2), asphalt)
cube("Left sidewalk", (-9.5,0,0), (1.2,70,0.35), curbmat)
cube("Right sidewalk", (9.5,0,0), (1.2,70,0.35), curbmat)
for side in (-1,1):
    for i in range(7):
        y= -24+i*8
        h=5+(i%3)*2
        b=cube("Distant building", (side*14,y,h/2), (7,6,h), buildingmat)
        # Small lit windows facing the street.
        for z in (1.5,3.0,4.5):
            if z < h:
                cube("Window glow", (side*10.45,y,z), (0.025,1.1,0.65), cyan if i%2 else warm)

# Import the complete Sketchfab glTF/GLB, including its PBR materials/textures.
ext=os.path.splitext(a.model)[1].lower()
if ext == ".glb" or ext == ".gltf":
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(a.model))
else:
    raise SystemExit("Please provide a .glb or .gltf downloaded from Sketchfab.")
cars=[o for o in sc.objects if o.type=="MESH" and o.name not in ("Road","Left sidewalk","Right sidewalk")]
if not cars: raise SystemExit("No mesh objects found after importing model.")

# Determine imported model bounds and normalize it to a typical 4.4 m car length.
deps=bpy.context.evaluated_depsgraph_get()
pts=[]
for o in cars:
    ev=o.evaluated_get(deps)
    pts.extend([ev.matrix_world @ Vector(c) for c in ev.bound_box])
lo=Vector((min(v.x for v in pts),min(v.y for v in pts),min(v.z for v in pts)))
hi=Vector((max(v.x for v in pts),max(v.y for v in pts),max(v.z for v in pts)))
dims=hi-lo
longest=max(dims.x,dims.y,dims.z)
scale=4.4/max(longest,0.001)
for o in cars:
    o.location = (o.location - lo) * scale
    o.scale *= scale
# Recalculate bounds after scaling, then ground the car.
deps=bpy.context.evaluated_depsgraph_get(); pts=[]
for o in cars:
    ev=o.evaluated_get(deps)
    pts.extend([ev.matrix_world @ Vector(c) for c in ev.bound_box])
lo=Vector((min(v.x for v in pts),min(v.y for v in pts),min(v.z for v in pts)))
hi=Vector((max(v.x for v in pts),max(v.y for v in pts),max(v.z for v in pts)))
center=(lo+hi)*0.5
for o in cars:
    o.location.x -= center.x
    o.location.y -= center.y
    o.location.z -= lo.z
# Model faces along its own forward axis; place it centered on the street.

# Lane markings.
line_mat=material("Lane paint",(0.45,0.48,0.42),0.7,0.0,(0.15,0.18,0.12),0.2)
for y in range(-28,30,6):
    cube("Broken lane marking",(0,y,0.002),(0.12,2.2,0.012),line_mat)

# Street lamps with warm pools of light.
for side in (-1,1):
    for y in (-18,-4,10,24):
        x=side*7.5
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.075, depth=6, location=(x,y,3))
        pole=bpy.context.object; pole.name="Street lamp pole"; pole.data.materials.append(curbmat)
        cube("Lamp arm",(x-side*0.45,y,5.85),(0.95,0.09,0.09),curbmat)
        bpy.ops.object.light_add(type="AREA", location=(x-side*0.8,y,5.65))
        light=bpy.context.object; light.name="Warm street light"
        light.data.energy=850; light.data.shape="DISK"; light.data.size=3
        light.data.color=(1.0,0.55,0.28)
        light.rotation_euler=(0,0,0)

# Soft cinematic key and rim lights around the parked car.
car_target=Vector((0,0,1.0))
for loc, energy, color, size in [
    ((-5,-6,7),1500,(0.25,0.75,1.0),5),
    ((4,5,6),1900,(0.05,1.0,0.32),4),
    ((0,-1,8),1100,(1.0,0.55,0.28),3)]:
    bpy.ops.object.light_add(type="AREA", location=loc)
    l=bpy.context.object; l.data.energy=energy; l.data.color=color; l.data.shape="DISK"; l.data.size=size
    l.rotation_euler=(car_target-Vector(loc)).to_track_quat("-Z","Y").to_euler()

# Camera performs a smooth, slow orbit around the parked car.
bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0,0,1.0))
target=bpy.context.object; target.name="Camera target"
bpy.ops.object.camera_add(location=(7,-10,4.2))
cam=bpy.context.object; cam.name="Cinematic orbit camera"; sc.camera=cam
cam.data.lens=42
track=cam.constraints.new(type="TRACK_TO"); track.target=target; track.track_axis="TRACK_NEGATIVE_Z"; track.up_axis="UP_Y"
for frame, angle in ((1,-0.95),(120,0.95)):
    radius=11.5
    cam.location=(math.sin(angle)*radius, math.cos(angle)*radius, 4.0+0.35*math.sin(angle*2))
    cam.keyframe_insert(data_path="location",frame=frame)
if cam.animation_data and cam.animation_data.action:
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation="BEZIER"

# Subtle bloom from bright lights.
sc.use_nodes=True
nt=sc.node_tree; nt.nodes.clear()
rl=nt.nodes.new("CompositorNodeRLayers")
gl=nt.nodes.new("CompositorNodeGlare"); gl.glare_type="FOG_GLOW"; gl.threshold=1.5; gl.quality="MEDIUM"
out=nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Image"],gl.inputs["Image"]); nt.links.new(gl.outputs["Image"],out.inputs["Image"])

sc.frame_set(1)
sc.render.image_settings.file_format="PNG"
os.makedirs(os.path.dirname(os.path.abspath(a.out)),exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))
print("Saved Blender scene:",a.out)
if a.preview:
    os.makedirs(os.path.dirname(os.path.abspath(a.preview)),exist_ok=True)
    sc.render.filepath=os.path.abspath(a.preview)
    sc.render.resolution_x=960; sc.render.resolution_y=540; sc.cycles.samples=min(a.samples,24)
    bpy.ops.render.render(write_still=True)
    print("Saved preview:",a.preview)
