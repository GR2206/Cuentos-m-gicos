"""Escenario 3D animado: claro de la selva con charco, árboles que se mecen, flores, mariposas y luz de sol.
Estilo dibujito (formas redondas, colores vivos, view 'Standard'). Los personajes NO van acá: se dibujan planos en 2D
encima (codigo/prueba_3d.py). Render: Cycles CPU con pocas muestras + denoise.
Uso:  ~/blender-venv/bin/python claro_selva.py <carpeta_salida> [primer_cuadro ultimo_cuadro] [--still N]"""
import bpy, math, sys, random
args = [a for a in sys.argv[1:]]
OUT = args[0] if args else '/tmp/claro'
FPS, DUR = 30, 6.5
F0, F1 = (int(args[1]), int(args[2])) if len(args) >= 3 and not args[1].startswith('--') else (1, int(FPS * DUR))
STILL = int(args[args.index('--still') + 1]) if '--still' in args else None
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
sc.render.resolution_x, sc.render.resolution_y = 960, 540   # se escala a 1920x1080 al componer
sc.view_settings.view_transform = 'Standard'
sc.render.fps = FPS; sc.frame_start, sc.frame_end = F0, F1; sc.frame_step = 2   # fondo a 15 cuadros/s (se mueve lento)
sc.render.image_settings.file_format = 'PNG'

def mat(name, rgb, rough=0.6, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def hexrgb(h): h = h.lstrip('#'); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))

# cielo con degradé
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
nt = w.node_tree; bgn = nt.nodes['Background']
grad = nt.nodes.new('ShaderNodeTexGradient'); grad.gradient_type = 'LINEAR'
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.pi / 2, 0)
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (*hexrgb('#D9F3FF'), 1); ramp.color_ramp.elements[1].color = (*hexrgb('#6EC6F5'), 1)
nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], grad.inputs['Vector'])
nt.links.new(grad.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bgn.inputs['Color'])
bgn.inputs['Strength'].default_value = 1.0

def smooth(o): bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth(); o.select_set(False)

# suelo con lomitas suaves
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 10, 0)); g = bpy.context.object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=40); bpy.ops.object.mode_set(mode='OBJECT')
for v in g.data.vertices:
    x, y = v.co.x, v.co.y
    v.co.z = 0.35 * math.sin(x * 0.35) * math.sin(y * 0.3) * max(0, (y - 2) / 10)
smooth(g); g.data.materials.append(mat('pasto', hexrgb('#7CC243'), 0.9))
# colinas del fondo
for k, (x, y, r, col) in enumerate(((-14, 30, 12, '#8BCF5A'), (2, 34, 15, '#77BF4C'), (18, 30, 12, '#8BCF5A'))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, -r * 0.55), segments=48, ring_count=24)
    o = bpy.context.object; smooth(o); o.data.materials.append(mat(f'col{k}', hexrgb(col), 0.95))

# charco con agua que ondula
bpy.ops.mesh.primitive_circle_add(vertices=64, radius=2.4, fill_type='NGON', location=(3.4, 3.5, 0.03))
p = bpy.context.object; p.scale = (1.3, 0.75, 1)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=12); bpy.ops.object.mode_set(mode='OBJECT')
wm = bpy.data.materials.new('agua'); wm.use_nodes = True; n = wm.node_tree.nodes; L = wm.node_tree.links
b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (*hexrgb('#4FC3F7'), 1); b.inputs['Roughness'].default_value = 0.08
noise = n.new('ShaderNodeTexNoise'); noise.noise_dimensions = '4D'; noise.inputs['Scale'].default_value = 6
bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25
L.new(noise.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], b.inputs['Normal'])
noise.inputs['W'].default_value = 0
noise.inputs['W'].keyframe_insert('default_value', frame=1)
noise.inputs['W'].default_value = 2.0; noise.inputs['W'].keyframe_insert('default_value', frame=int(FPS * DUR))
p.data.materials.append(wm)
for k in range(9):   # piedritas en el borde
    a = k / 9 * 2 * math.pi
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.22 + 0.08 * (k % 3), subdivisions=2, location=(3.4 + 3.2 * math.cos(a), 3.5 + 1.85 * math.sin(a), 0.05))
    o = bpy.context.object; o.scale.z = 0.55; smooth(o); o.data.materials.append(mat(f'pi{k}', hexrgb('#B0A08A'), 0.9))

def linear(obj):
    if obj.animation_data and obj.animation_data.action:
        for fc in getattr(obj.animation_data.action, 'fcurves', []):
            for kp in fc.keyframe_points: kp.interpolation = 'SINE'

def tree(x, y, s, ph):
    root = bpy.data.objects.new('arbol', None); bpy.context.collection.objects.link(root); root.location = (x, y, 0)
    bpy.ops.mesh.primitive_cone_add(radius1=0.35 * s, radius2=0.22 * s, depth=3.2 * s, location=(x, y, 1.6 * s))
    t = bpy.context.object; smooth(t); t.data.materials.append(mat('tronco', hexrgb('#8D5524'), 0.8)); t.parent = root; t.location = (0, 0, 1.6 * s)
    for k, (dx, dz, r, col) in enumerate(((-0.6, 3.4, 1.2, '#3E9B3A'), (0.7, 3.5, 1.3, '#4CAF50'), (0, 4.4, 1.5, '#5BBF55'), (-0.2, 3.2, 1.0, '#66BB6A'))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * s, location=(0, 0, 0), segments=32, ring_count=16)
        o = bpy.context.object; smooth(o); o.data.materials.append(mat(f'hoja{k}', hexrgb(col), 0.85)); o.parent = root; o.location = (dx * s, 0, dz * s)
    # se mece suave
    for f in range(1, int(FPS * DUR) + 2, 15):
        root.rotation_euler = (0, 0.025 * math.sin(f / FPS * 1.6 + ph), 0); root.keyframe_insert('rotation_euler', frame=f)
    return root
for (x, y, s, ph) in ((-8.5, 8, 1.25, 0), (-4.5, 14, 1.0, 1), (7.5, 9, 1.3, 2), (11, 16, 1.0, 3), (0.5, 20, 1.1, 4), (-12, 18, 1.0, 5)):
    tree(x, y, s, ph)
# arbustos
for k, (x, y) in enumerate(((-6, 4), (-2.5, 6.5), (8.5, 5), (5.5, 9.5))):
    for j in range(3):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.7 + 0.2 * j, location=(x + 0.7 * (j - 1), y, 0.35 + 0.1 * j), segments=24, ring_count=12)
        o = bpy.context.object; smooth(o); o.data.materials.append(mat(f'ar{k}{j}', hexrgb(('#43A047', '#388E3C', '#4CAF50')[j]), 0.85))
# flores que se mecen
for k in range(22):
    x = random.uniform(-9, 10); y = random.uniform(1.2, 9)
    if (x - 3.4) ** 2 / 9 + (y - 3.5) ** 2 / 3.6 < 1.3: continue
    stem = bpy.data.objects.new('flor', None); bpy.context.collection.objects.link(stem); stem.location = (x, y, 0)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.6, location=(0, 0, 0.3)); o = bpy.context.object
    o.data.materials.append(mat('tallo', hexrgb('#2E7D32'))); o.parent = stem; o.location = (0, 0, 0.3)
    col = random.choice(['#FF80AB', '#FFF176', '#B39DDB', '#FF8A65', '#FFFFFF'])
    for j in range(5):
        a = j / 5 * 2 * math.pi
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(0, 0, 0)); pt = bpy.context.object; smooth(pt)
        pt.data.materials.append(mat('pet' + col, hexrgb(col), 0.5)); pt.parent = stem; pt.location = (0.1 * math.cos(a), 0.1 * math.sin(a), 0.62)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07); c = bpy.context.object; smooth(c); c.data.materials.append(mat('centro', hexrgb('#FFB300'))); c.parent = stem; c.location = (0, 0, 0.64)
    ph = random.uniform(0, 6)
    for f in range(1, int(FPS * DUR) + 2, 10):
        stem.rotation_euler = (0.08 * math.sin(f / FPS * 2.2 + ph), 0.06 * math.sin(f / FPS * 1.7 + ph), 0); stem.keyframe_insert('rotation_euler', frame=f)
# mariposas (dos alas que aletean y vuelan en curva)
for k, (cx, cy, cz, col) in enumerate(((-1.5, 4.0, 2.2, '#FF7043'), (5.5, 6.0, 2.8, '#AB47BC'))):
    body = bpy.data.objects.new('mariposa', None); bpy.context.collection.objects.link(body)
    wings = []
    for side in (-1, 1):
        bpy.ops.mesh.primitive_circle_add(vertices=16, radius=0.34, fill_type='NGON'); wg = bpy.context.object
        wg.data.materials.append(mat('ala' + col, hexrgb(col), 0.4, emit=0.3)); wg.parent = body; wg.location = (side * 0.2, 0, 0); wg.scale = (1, 0.7, 1)
        wings.append((wg, side))
    for f in range(1, int(FPS * DUR) + 2, 2):
        t = f / FPS
        body.location = (cx + 1.6 * math.sin(t * 0.9 + k), cy + 0.8 * math.cos(t * 0.7 + k), cz + 0.35 * math.sin(t * 2.3 + k))
        body.keyframe_insert('location', frame=f)
        for wg, side in wings:
            wg.rotation_euler = (math.pi / 2, 0, side * (0.2 + 1.0 * abs(math.sin(t * 14 + k)))); wg.keyframe_insert('rotation_euler', frame=f)

# luz cálida de sol + relleno
bpy.ops.object.light_add(type='SUN', location=(6, -6, 10)); sun = bpy.context.object
sun.data.energy = 3.8; sun.data.color = (1.0, 0.95, 0.85); sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35)); sun.data.angle = math.radians(8)
# cámara: travelling lento hacia adelante
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 32
for f, y, z in ((1, -9.5, 2.1), (int(FPS * DUR), -8.2, 1.95)):
    cam.location = (0.6, y, z); cam.rotation_euler = (math.radians(83), 0, 0); cam.keyframe_insert('location', frame=f)
for fc in getattr(cam.animation_data.action, 'fcurves', []) if cam.animation_data else []:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

sc.render.filepath = OUT.rstrip('/') + '/f_'
if STILL:
    sc.frame_set(STILL); sc.render.filepath = OUT.rstrip('/') + f'/still_{STILL:04d}.png'; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
