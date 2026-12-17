"""Import a glTF/GLB into Blender, stand it on a ground plane, light it and render a preview.
Usage: python3 scripts/preview_model.py <model.gltf|glb> <out.png> [--samples 48] [--res 960 540]
"""
import sys, math, argparse
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("model"); ap.add_argument("out")
ap.add_argument("--samples", type=int, default=48)
ap.add_argument("--res", type=int, nargs=2, default=[960, 540])
a = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = a.res
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bgn = w.node_tree.nodes["Background"]; bgn.inputs["Color"].default_value = (0.35, 0.4, 0.5, 1); bgn.inputs["Strength"].default_value = 0.8

bpy.ops.import_scene.gltf(filepath=a.model)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
if not meshes: sys.exit("No meshes found in model")
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
size = hi - lo; print("model size (m):", tuple(round(v, 3) for v in size))
ctr = (lo + hi) / 2; h = max(size.z, 0.01); big = max(size)
for o in bpy.context.scene.objects:
    if o.parent is None: o.location -= Vector((ctr.x, ctr.y, lo.z))
bpy.ops.mesh.primitive_plane_add(size=big * 20)
gm = bpy.data.materials.new("G"); gm.use_nodes = True; gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.25, 0.25, 0.27, 1)
bpy.context.object.data.materials.append(gm)
d = big * 2.4; tgt = Vector((0, 0, size.z * 0.5))
bpy.ops.object.camera_add(location=(d * 0.7, -d, size.z * 0.6 + big * 0.2)); cam = bpy.context.object; sc.camera = cam
cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 50
for loc, e in (((d, -d * 0.6, d), 2.5), ((-d, -d, d * 0.6), 1.0), ((0, d, d), 1.2)):
    bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object
    l.data.energy = e * big * big * 400; l.data.size = big * 2
    l.rotation_euler = (tgt - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = a.out; sc.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True); print("DONE", a.out)
