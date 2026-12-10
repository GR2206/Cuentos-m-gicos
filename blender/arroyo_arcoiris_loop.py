"""Escenario 3D en LOOP de 8 s: pradera después de la lluvia, con un arroyo que corre de izquierda a derecha,
un puentecito de madera, hongos, colinas y un arcoíris enorme que termina detrás de la colina de la derecha.
Agua, árboles y flores se mueven con período de 8 s exacto (el loop no se nota). Personajes: en 2D encima.
Uso:  ~/blender-venv/bin/python arroyo_arcoiris_loop.py <carpeta_salida> [--still N]"""
import bpy, math, sys, random
args = sys.argv[1:]
OUT = args[0] if args else '/tmp/arroyo'
STILL = int(args[args.index('--still') + 1]) if '--still' in args else None
FPS, DUR = 30, 8.0
NF = int(FPS * DUR)
random.seed(11)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.view_settings.view_transform = 'Standard'
sc.render.fps = FPS; sc.frame_start, sc.frame_end, sc.frame_step = 1, NF - 1, 2
sc.render.image_settings.file_format = 'PNG'

def hexrgb(h): h = h.lstrip('#'); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def mat(name, rgb, rough=0.6, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def smooth(o): bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth(); o.select_set(False)
def loop_keys(obj, prop, fn, step=10):
    for f in range(1, NF + 2, step):
        setattr(obj, prop, fn((f - 1) / NF)); obj.keyframe_insert(prop, frame=f)

# cielo después de la lluvia (más claro y limpio)
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
nt = w.node_tree; bgn = nt.nodes['Background']
grad = nt.nodes.new('ShaderNodeTexGradient'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
mp.inputs['Rotation'].default_value = (0, math.pi / 2, 0); ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (*hexrgb('#E3F6FF'), 1); ramp.color_ramp.elements[1].color = (*hexrgb('#7FCBF2'), 1)
nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], grad.inputs['Vector'])
nt.links.new(grad.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bgn.inputs['Color'])

# suelo
bpy.ops.mesh.primitive_plane_add(size=70, location=(0, 12, 0)); g = bpy.context.object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=50); bpy.ops.object.mode_set(mode='OBJECT')
def stream_y(x): return 4.2 + 0.7 * math.sin(x * 0.28)          # eje del arroyo
for v in g.data.vertices:
    x, y = v.co.x, v.co.y + 12
    d = abs(y - stream_y(x))
    v.co.z = -0.35 * max(0, 1 - d / 1.9) ** 2 + (0.25 * math.sin(x * 0.4) * math.sin(y * 0.33) * max(0, (y - 7) / 8))
smooth(g); g.data.materials.append(mat('pasto', hexrgb('#79C043'), 0.9))
# colinas (la de la derecha esconde el final del arcoíris)
for k, (x, y, r, col) in enumerate(((-16, 30, 12, '#8BCF5A'), (-2, 34, 14, '#77BF4C'), (13, 24, 9, '#6CB843'), (22, 32, 12, '#8BCF5A'))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, -r * 0.55), segments=48, ring_count=24)
    o = bpy.context.object; smooth(o); o.data.materials.append(mat(f'col{k}', hexrgb(col), 0.95))

# arroyo: tira curva con agua que corre (ondas en loop)
bpy.ops.mesh.primitive_plane_add(size=1); s = bpy.context.object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
import bmesh
bm = bmesh.new(); rows = []
for i in range(81):
    x = -22 + 44 * i / 80; y0 = stream_y(x)
    rows.append((bm.verts.new((x, y0 - 1.25, -0.06)), bm.verts.new((x, y0 + 1.25, -0.06))))
for i in range(80):
    bm.faces.new((rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]))
bm.to_mesh(s.data); bm.free()
wm = bpy.data.materials.new('agua'); wm.use_nodes = True; n = wm.node_tree.nodes; L = wm.node_tree.links
b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (*hexrgb('#4FC3F7'), 1); b.inputs['Roughness'].default_value = 0.06
wave = n.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'X'
wave.inputs['Scale'].default_value = 1.2; wave.inputs['Distortion'].default_value = 3.0
bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25
L.new(wave.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], b.inputs['Normal'])
wave.inputs['Phase Offset'].default_value = 0.0; wave.inputs['Phase Offset'].keyframe_insert('default_value', frame=1)
wave.inputs['Phase Offset'].default_value = -4 * math.pi; wave.inputs['Phase Offset'].keyframe_insert('default_value', frame=NF + 1)
for fc in getattr(wm.node_tree.animation_data.action, 'fcurves', []):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
s.data.materials.append(wm)
# piedritas en las orillas
for k in range(26):
    x = random.uniform(-14, 14); side = random.choice((-1, 1))
    if -3.2 < x < 0.2: continue
    bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.18, 0.38), subdivisions=2, location=(x, stream_y(x) + side * 1.05, 0.0))
    o = bpy.context.object; o.scale.z = 0.55; smooth(o); o.data.materials.append(mat(f'pi{k}', hexrgb('#B0A08A'), 0.9))

# puentecito de madera, un poco arqueado, cruzando el arroyo
BX = -1.5
wood, wood2 = mat('madera', hexrgb('#A1693A'), 0.8), mat('madera2', hexrgb('#8D5524'), 0.8)
for i in range(22):
    u = i / 21; y = stream_y(BX) - 2.0 + 4.0 * u; z = 0.12 + 0.55 * math.sin(math.pi * u)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BX, y, z)); o = bpy.context.object
    o.scale = (0.85, 0.15, 0.05); o.rotation_euler.x = -math.atan(0.55 * math.pi * math.cos(math.pi * u) / 4.0)
    o.data.materials.append(wood if i % 2 else wood2)
for side in (-1, 1):
    for i in range(5):
        u = i / 4; y = stream_y(BX) - 2.0 + 4.0 * u; z = 0.12 + 0.55 * math.sin(math.pi * u)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.7, location=(BX + side * 0.85, y, z + 0.35)); bpy.context.object.data.materials.append(wood2)
    pts = [(BX + side * 0.85, stream_y(BX) - 2.0 + 4.0 * i / 20, 0.12 + 0.55 * math.sin(math.pi * i / 20) + 0.68) for i in range(21)]
    cu = bpy.data.curves.new('baranda', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.045
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, (x, y, z) in zip(sp.points, pts): p.co = (x, y, z, 1)
    ob = bpy.data.objects.new('baranda', cu); bpy.context.collection.objects.link(ob); cu.materials.append(wood2)

# arcoíris: 7 bandas semitransparentes que brillan; termina detrás de la colina derecha
cols = ['#E53935', '#FB8C00', '#FDD835', '#43A047', '#1E88E5', '#3949AB', '#8E24AA']
for k, col in enumerate(cols):
    m = bpy.data.materials.new(f'arco{k}'); m.use_nodes = True; nn = m.node_tree.nodes; ll = m.node_tree.links
    out = nn['Material Output']; nn.remove(nn['Principled BSDF'])
    em = nn.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*hexrgb(col), 1); em.inputs['Strength'].default_value = 1.6
    tr = nn.new('ShaderNodeBsdfTransparent'); mix = nn.new('ShaderNodeMixShader'); mix.inputs['Fac'].default_value = 0.55
    ll.new(tr.outputs[0], mix.inputs[1]); ll.new(em.outputs[0], mix.inputs[2]); ll.new(mix.outputs[0], out.inputs['Surface'])
    bpy.ops.mesh.primitive_torus_add(major_radius=11.0 - 0.45 * k, minor_radius=0.22, major_segments=128, minor_segments=8,
                                     location=(4.0, 34.0, -3.5), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object; o.data.materials.append(m)

def tree(x, y, s, ph):
    root = bpy.data.objects.new('arbol', None); bpy.context.collection.objects.link(root); root.location = (x, y, 0)
    bpy.ops.mesh.primitive_cone_add(radius1=0.35 * s, radius2=0.22 * s, depth=3.2 * s)
    t = bpy.context.object; smooth(t); t.data.materials.append(mat('tronco', hexrgb('#8D5524'), 0.8)); t.parent = root; t.location = (0, 0, 1.6 * s)
    for k, (dx, dz, r, col) in enumerate(((-0.6, 3.4, 1.2, '#3E9B3A'), (0.7, 3.5, 1.3, '#4CAF50'), (0, 4.4, 1.5, '#5BBF55'), (-0.2, 3.2, 1.0, '#66BB6A'))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * s, segments=32, ring_count=16)
        o = bpy.context.object; smooth(o); o.data.materials.append(mat(f'hoja{k}', hexrgb(col), 0.85)); o.parent = root; o.location = (dx * s, 0, dz * s)
    loop_keys(root, 'rotation_euler', lambda u: (0, 0.025 * math.sin(2 * math.pi * u * 2 + ph), 0), 15)
for (x, y, s, ph) in ((-9.5, 9, 1.25, 0), (-6, 15, 1.0, 1), (8.0, 10, 1.2, 2), (-13, 19, 1.0, 3), (11.5, 15, 0.9, 4)):
    tree(x, y, s, ph)
# hongos (rojos con lunares)
for k, (x, y, s) in enumerate(((-6.5, 1.2, 1.0), (-5.6, 0.6, 0.7), (6.5, 1.5, 0.9), (7.3, 2.0, 0.6), (3.8, 7.5, 0.8), (-4.5, 8.0, 0.7))):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14 * s, depth=0.5 * s, location=(x, y, 0.25 * s)); o = bpy.context.object; smooth(o)
    o.data.materials.append(mat('pie', hexrgb('#FFF3E0'), 0.7))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42 * s, location=(x, y, 0.5 * s), segments=32, ring_count=16)
    o = bpy.context.object; o.scale.z = 0.6; smooth(o); o.data.materials.append(mat('somb', hexrgb('#E53935'), 0.5))
    for j in range(5):
        a = j * 1.3; bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07 * s, location=(x + 0.3 * s * math.cos(a), y + 0.3 * s * math.sin(a), 0.5 * s + 0.17 * s))
        bpy.context.object.data.materials.append(mat('lunar', hexrgb('#FFFFFF'), 0.5))
# flores
for k in range(24):
    x = random.uniform(-10, 10); y = random.uniform(-0.5, 10)
    if abs(y - stream_y(x)) < 1.6 or (abs(x - BX) < 1.4 and 1 < y < 8): continue
    stem = bpy.data.objects.new('flor', None); bpy.context.collection.objects.link(stem); stem.location = (x, y, 0)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.6); o = bpy.context.object
    o.data.materials.append(mat('tallo', hexrgb('#2E7D32'))); o.parent = stem; o.location = (0, 0, 0.3)
    col = random.choice(['#FF80AB', '#FFF176', '#B39DDB', '#FF8A65', '#FFFFFF'])
    for j in range(5):
        a = j / 5 * 2 * math.pi
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09); pt = bpy.context.object; smooth(pt)
        pt.data.materials.append(mat('pet' + col, hexrgb(col), 0.5)); pt.parent = stem; pt.location = (0.1 * math.cos(a), 0.1 * math.sin(a), 0.62)
    ph = random.uniform(0, 6)
    loop_keys(stem, 'rotation_euler', lambda u, ph=ph: (0.08 * math.sin(2 * math.pi * u * 3 + ph), 0.06 * math.sin(2 * math.pi * u * 2 + ph), 0), 10)

bpy.ops.object.light_add(type='SUN', location=(6, -6, 10)); sun = bpy.context.object
sun.data.energy = 3.8; sun.data.color = (1.0, 0.96, 0.88); sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35)); sun.data.angle = math.radians(8)
bpy.ops.object.camera_add(location=(0.6, -9.4, 2.15), rotation=(math.radians(82), 0, 0)); sc.camera = bpy.context.object; sc.camera.data.lens = 30

if STILL:
    sc.frame_set(STILL); sc.render.filepath = OUT.rstrip('/') + f'/still_{STILL:04d}.png'; bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = OUT.rstrip('/') + '/f_'; bpy.ops.render.render(animation=True)
