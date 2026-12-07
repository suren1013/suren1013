"""Original satin-metal study. Blender --background --python this_file [-- --preview]."""
import math
import sys
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
preview = '--preview' in sys.argv
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32 if preview else 160
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
scene.render.resolution_x = 600 if preview else 1200
scene.render.resolution_y = scene.render.resolution_x
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'AgX'
scene.world.color = (0.12, 0.12, 0.12)
material = bpy.data.materials.new('Satin champagne')
material.use_nodes = True
bsdf = material.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.45, 0.36, 0.23, 1)
bsdf.inputs['Metallic'].default_value = 0.87
bsdf.inputs['Roughness'].default_value = 0.29
anisotropy = bsdf.inputs.get('Anisotropic IOR Level') or bsdf.inputs.get('Anisotropic')
if anisotropy is not None: anisotropy.default_value = 0.4

# Continuous full-twist band: an original mesh, not a stock model.
vertices, faces = [], []
segments, across = 512, 28
for i in range(segments + 1):
    t = i / segments * math.tau
    for j in range(across + 1):
        v = (j / across - 0.5) * 1.6
        r = 2.35 + v * math.cos(t)
        vertices.append((r * math.cos(t), r * math.sin(t), v * math.sin(t)))
for i in range(segments):
    for j in range(across):
        a = i * (across + 1) + j
        faces.append((a, a + 1, a + across + 2, a + across + 1))
mesh = bpy.data.meshes.new('Full-twist band')
mesh.from_pydata(vertices, [], faces)
mesh.update()
obj = bpy.data.objects.new('Study 01 / Continuity', mesh)
scene.collection.objects.link(obj)
obj.data.materials.append(material)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=0.001)
bpy.ops.object.mode_set(mode='OBJECT')
for polygon in mesh.polygons:
    polygon.use_smooth = True
solid = obj.modifiers.new('Machined thickness', 'SOLIDIFY')
solid.thickness = 0.07
bevel = obj.modifiers.new('Soft milled edges', 'BEVEL')
bevel.width = 0.035
bevel.segments = 3
obj.rotation_euler = (0.6, -0.25, -0.35)
lights = bpy.data.collections.new('COL_Lights')
scene.collection.children.link(lights)
def light(name, position, energy, size, color, shape='DISK', size_y=0):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy, data.size, data.color, data.shape = energy, size, color, shape
    if shape == 'RECTANGLE': data.size_y = size_y
    lamp = bpy.data.objects.new(name, data)
    lights.objects.link(lamp)
    lamp.location = position
    lamp.rotation_euler = (-lamp.location).to_track_quat('-Z', 'Y').to_euler()
light('LGT_Key_Softbox', (1, -5, 7), 1700, 7, (1.0, 0.94, 0.82), 'RECTANGLE', 4)
light('LGT_Fill_Silver', (-5, -2, 2), 900, 6, (0.74, 0.82, 1.0))
light('LGT_Rim_Strip', (3, 4, 5), 2000, 5, (1.0, 0.88, 0.66), 'RECTANGLE', 1.5)
cameras = bpy.data.collections.new('COL_Cameras')
scene.collection.children.link(cameras)
camera = bpy.data.objects.new('CAM_Study_01', bpy.data.cameras.new('Studio camera'))
cameras.objects.link(camera)
camera.location = (6.5, -9, 6)
camera.rotation_euler = (-camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 7.7
scene.camera = camera
output = ROOT / ('build/masthead-sample.png' if preview else 'assets/continuity-study.png')
output.parent.mkdir(parents=True, exist_ok=True)
scene.render.filepath = str(output)
bpy.ops.render.render(write_still=True)
