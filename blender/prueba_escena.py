"""Prueba de Blender (bpy 5.0, sin pantalla): globos 3D + Coco del canal como imagen plana, render con Cycles en CPU."""
import bpy, math, sys
OUT = sys.argv[-1] if sys.argv[-1].endswith('.png') else '/root/estudio/blender-prueba/prueba.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'   # colores vivos, como los dibujitos
# mundo celeste
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.82, 0.97, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
def mat(name, rgb, rough=0.4):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    return m
# pasto
bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(mat('pasto', (0.3, 0.6, 0.15), 0.9))
# globos
for k, (x, col) in enumerate(((-2.2, (0.9, 0.15, 0.15)), (-0.7, (1.0, 0.8, 0.0)), (0.8, (0.1, 0.45, 0.9)), (2.2, (0.55, 0.15, 0.6)))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.6, location=(x, 1.5, 3.2 + 0.3 * math.sin(k * 2)), segments=48, ring_count=24)
    o = bpy.context.object; o.scale = (1, 1, 1.2); bpy.ops.object.shade_smooth(); o.data.materials.append(mat(f'g{k}', col, 0.25))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.01, depth=2.6, location=(x, 1.5, 1.4)); bpy.context.object.data.materials.append(mat(f'h{k}', (0.2, 0.12, 0.07)))
# torta
bpy.ops.mesh.primitive_cylinder_add(radius=0.9, depth=0.7, location=(1.8, -0.5, 0.35)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(mat('torta', (1.0, 0.85, 0.45)))
bpy.ops.mesh.primitive_cylinder_add(radius=0.95, depth=0.15, location=(1.8, -0.5, 0.75)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(mat('crema', (1, 0.97, 0.9)))
# Coco del canal como imagen (personaje NO se redibuja)
img = bpy.data.images.load('/root/estudio/lemo-prueba/img/coco.png')
m = bpy.data.materials.new('coco'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img
nt.links.new(tex.outputs['Color'], b.inputs['Base Color']); nt.links.new(tex.outputs['Alpha'], b.inputs['Alpha'])
b.inputs['Roughness'].default_value = 1.0
bpy.ops.mesh.primitive_plane_add(size=1, location=(-1.2, -0.6, 1.3), rotation=(math.pi / 2, 0, 0))
o = bpy.context.object; o.scale = (420 / 560 * 2.6, 2.6, 1); o.data.materials.append(m)
# luz y cámara
bpy.ops.object.light_add(type='SUN', location=(4, -4, 8)); bpy.context.object.data.energy = 3.5; bpy.context.object.rotation_euler = (0.7, 0.2, 0.6)
bpy.ops.object.camera_add(location=(0, -9, 2.6), rotation=(math.radians(84), 0, 0)); sc.camera = bpy.context.object
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('listo', OUT)
