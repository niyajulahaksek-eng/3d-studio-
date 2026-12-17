"""Glossy reflective 3D cube on a mirror-like floor (Blender / bpy).

Run (Blender installed):   blender -b -P glossy_cube.py -- --out cube.png
Run (pip install bpy):     python3 glossy_cube.py --out cube.png
Options: --samples 128  --res 1920 1080  --color 0.9 0.05 0.05  --turntable 120
"""
import sys, math, argparse
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="glossy_cube.png")
ap.add_argument("--samples", type=int, default=128)
ap.add_argument("--res", type=int, nargs=2, default=[1920, 1080])
ap.add_argument("--color", type=float, nargs=3, default=[0.85, 0.04, 0.04])
ap.add_argument("--turntable", type=int, default=0, help="frames for a 360 spin video (0 = single image)")
a = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- render settings ----------
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 12
sc.cycles.glossy_bounces = 8
sc.render.resolution_x, sc.render.resolution_y = a.res
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "Filmic" if "Filmic" in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items.keys() else "AgX"
sc.view_settings.look = "None"

# ---------- world: dark studio gradient ----------
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
bg = nt.nodes.new("ShaderNodeBackground"); out = nt.nodes.new("ShaderNodeOutputWorld")
bg.inputs["Color"].default_value = (0.012, 0.014, 0.02, 1); bg.inputs["Strength"].default_value = 1.0
nt.links.new(bg.outputs[0], out.inputs[0])

# ---------- materials ----------
def principled(name, base, rough, metal=0.0, coat=0.0, coat_rough=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in (("Coat Weight", coat), ("Clearcoat", coat)):
        if k in b.inputs: b.inputs[k].default_value = v
    for k, v in (("Coat Roughness", coat_rough), ("Clearcoat Roughness", coat_rough)):
        if k in b.inputs: b.inputs[k].default_value = v
    return m

cube_mat = principled("GlossyCube", a.color, rough=0.08, metal=0.0, coat=1.0, coat_rough=0.02)
floor_mat = principled("MirrorFloor", (0.02, 0.02, 0.025), rough=0.04, metal=0.0, coat=0.0)

# ---------- objects ----------
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
floor = bpy.context.object; floor.data.materials.append(floor_mat)

bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1.0))
cube = bpy.context.object; cube.data.materials.append(cube_mat)
bev = cube.modifiers.new("Bevel", "BEVEL"); bev.width = 0.07; bev.segments = 8; bev.limit_method = "ANGLE"
bpy.ops.object.shade_smooth()
cube.rotation_euler[2] = math.radians(35)

# ---------- lights: soft boxes (these make the glossy highlights) ----------
def area(name, loc, size, energy, color=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object; l.name = name
    l.data.size = size[0]; l.data.size_y = size[1]; l.data.energy = energy; l.data.color = color
    d = Vector((0, 0, 1.0)) - Vector(loc)
    l.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return l

area("Key",  (-5, -4, 6), (4, 4), 900, (1.0, 0.96, 0.9))
area("Rim",  (5, 5, 4),   (2, 6), 700, (0.7, 0.85, 1.0))
area("Fill", (6, -5, 2.5), (3, 3), 250, (1.0, 1.0, 1.0))

# ---------- camera ----------
bpy.ops.object.camera_add(location=(7.5, -8.5, 3.6))
cam = bpy.context.object; sc.camera = cam
cam.data.lens = 60
cam.data.dof.use_dof = True; cam.data.dof.focus_object = cube; cam.data.dof.aperture_fstop = 8.0
cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()

# ---------- output ----------
if a.turntable > 0:
    sc.frame_start, sc.frame_end = 1, a.turntable
    cube.rotation_euler[2] = 0; cube.keyframe_insert("rotation_euler", frame=1)
    cube.rotation_euler[2] = math.radians(360); cube.keyframe_insert("rotation_euler", frame=a.turntable + 1)
    for fc in cube.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
    sc.render.fps = 24
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"
    sc.render.filepath = a.out if a.out.endswith(".mp4") else a.out.rsplit(".", 1)[0] + ".mp4"
    bpy.ops.render.render(animation=True)
else:
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = a.out
    bpy.ops.render.render(write_still=True)

print("DONE ->", sc.render.filepath)
