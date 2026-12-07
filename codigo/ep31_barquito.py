"""Episodio 31 — ¡El barquito de Coco! (165 s). Aventurita en el escenario 3D (Blender, loop de 8 s) con los
personajes planos en 2D encima. Malena narra todo (también las frases de los amigos).
Coco hace un barquito con una hoja; el viento lo lleva al medio del charco. Pipa estira el cuello, Tito la trompa,
Lola intenta llevarlo volando... nadie llega. Tomi, que en la tierra es lento, ¡en el agua es rapidito! Nada y lo trae.
Enseñanza: cada uno es bueno en algo distinto, y juntos encuentran la solución.

Fondo: blender/claro_charco_loop.py -> cuadros f_0001.png ... f_0239.png (15 cuadros/s, loop de 8 s).
Uso:  python3 ep31_barquito.py [range a b] | stills 20 70 | srt 5.5 | guion     (FONDO=/tmp/charco por defecto)"""
import cairo, math, sys, os
import cuerpos as K
from amigos import hexc, ellipse, fill, OUT
from logos import word, sparkle
from ep02_puente_del_rio import kf, ss, K_back, music_note
from ep03_donde_esta_tomi import bubble
from ep09_semilla_magica import srt
from ep14_bananas_papa import heart

W, H, FPS = 1920, 1080, 30
DUR = 165.0
FONDO = os.environ.get('FONDO', '/tmp/charco')
POND = (1350, 848, 640, 108)          # centro y semiejes del agua en pantalla
GROUND = 1010                         # pies de los personajes de adelante
EDGE_L = (760, 880)                   # orilla izquierda del charco

# (inicio, fin, quién, texto, indicación para Malena)
DIALOGO = [
    (6.0, 12.0, 'Narradora', 'Una tarde de sol, Coco encontró una hoja grande y redonda junto al charco.', 'warm'),
    (12.5, 16.5, 'Coco', '¡Ya sé! ¡Voy a hacer un barquito!', 'excited'),
    (17.0, 22.0, 'Narradora', 'Le puso una ramita de mástil... y una florcita de vela.', 'softly'),
    (22.5, 26.5, 'Coco', '¡A navegar, barquito!', 'cheerfully'),
    (31.0, 36.0, 'Narradora', 'Pero de pronto sopló el viento... ¡y el barquito se fue al medio del charco!', 'surprised'),
    (37.0, 40.0, 'Coco', '¡Oh, no! ¡Mi barquito!', 'worried'),
    (41.0, 45.5, 'Pipa', '¡Yo te ayudo! ¡Tengo el cuello largo!', 'confident'),
    (47.0, 50.0, 'Pipa', '¡Uy! No llego...', 'disappointed'),
    (51.0, 55.0, 'Tito', '¡Probemos con mi trompa!', 'shy'),
    (57.0, 60.0, 'Tito', 'Mmm... tampoco llego.', 'sad'),
    (61.0, 65.0, 'Lola', '¡Yo vuelo y lo traigo!', 'excited'),
    (67.5, 70.5, 'Lola', '¡Uf! ¡Pesa mucho para mí!', 'tired'),
    (71.5, 77.5, 'Narradora', 'Los amigos estaban tristes... cuando llegó Tomi, despacito, como siempre.', 'gently'),
    (78.5, 81.5, 'Tomi', '¿Qué pasa, amigos?', 'calmly'),
    (82.5, 86.5, 'Coco', '¡Mi barquito está en el medio del charco!', 'sad'),
    (87.5, 92.0, 'Tomi', 'No se preocupen. ¡Yo sé nadar!', 'warmly'),
    (95.0, 101.0, 'Narradora', 'Tomi se metió al agua y nadó, despacito pero seguro, hasta el barquito.', 'curious'),
    (108.0, 114.0, 'Narradora', 'Y lo empujó con su naricita hasta la orilla.', 'happy'),
    (118.5, 122.5, 'Coco', '¡Gracias, Tomi! ¡Sos el mejor nadador!', 'joyful'),
    (123.5, 129.0, 'Tomi', 'En la tierra soy lento... ¡pero en el agua soy rapidito!', 'laughs'),
    (130.0, 136.5, 'Narradora', 'Cada amigo es bueno en algo distinto. ¡Y juntos siempre encuentran la solución!', 'warm'),
    (137.5, 141.0, 'Coco', '¡Ahora naveguemos todos juntos!', 'excited'),
    (152.0, 158.0, 'Narradora', 'Y así, el barquito de Coco navegó toda la tarde, con todos sus amigos.', 'softly'),
]
NARRACION = [(a, b, txt) for a, b, _, txt, _ in DIALOGO]

# ---------------- resortes suaves (regla del canal) ----------------
class Spring:
    def __init__(self, target, f=1.4, z=0.8, sub=8):
        n = int(DUR * FPS) + 2; dt = 1.0 / (FPS * sub); w = 2 * math.pi * f
        x = target(0.0); v = 0.0; self.x, self.v = [x], [0.0]
        for i in range(1, n):
            for k in range(sub):
                t = (i - 1) / FPS + k * dt
                v += (w * w * (target(t) - x) - 2 * z * w * v) * dt; x += v * dt
            self.x.append(x); self.v.append(v)
    def _i(self, t): return max(0, min(len(self.x) - 1, int(round(t * FPS))))
    def __call__(self, t): return self.x[self._i(t)]
    def vel(self, t): return self.v[self._i(t)]
def K_(keys): return lambda t: kf(t, keys)

COCO_X = Spring(K_([(0, -200), (1.0, -200), (5.5, 330), (22.0, 330), (23.5, 560), (27.0, 560), (28.5, 330), (117.0, 330),
                    (118.0, 450), (165, 450)]), f=1.1)
COCO_HOP = Spring(lambda t: -40 if any(t0 < t < t0 + 0.16 for t0 in (13.0, 119.0, 120.3, 138.0, 160.5, 162.0)) else 0, f=2.4, z=0.7)
BOAT_X = Spring(K_([(0, 690), (26.0, 690), (27.0, 860), (28.0, 860), (31.5, 1380), (104.0, 1380), (106.0, 1380), (116.5, 880),
                    (141.0, 880), (145.0, 1180), (165, 1180)]), f=0.5, z=0.9)
TITO_X = Spring(K_([(0, -300), (38.0, -300), (49.5, -300), (52.0, 720), (165, 720)]), f=0.9, z=0.85)
TOMI_X = Spring(K_([(0, -200), (71.0, -200), (78.0, 540), (92.5, 540), (95.0, 790), (165, 790)]), f=0.8, z=0.9)

def pond_y(x):
    """Y de la superficie del agua para una x (se usa para la línea de flotación)."""
    cx, cy, a, b = POND
    return cy + 0.15 * (x - cx)

# ---------------- fondo 3D ----------------
_cache = {}
def bg(c, t):
    f = 1 + 2 * (int(t * 15) % 120)
    if f not in _cache:
        _cache.clear(); _cache[f] = cairo.ImageSurface.create_from_png(os.path.join(FONDO, f'f_{f:04d}.png'))
    img = _cache[f]
    c.save(); c.scale(W / img.get_width(), H / img.get_height()); c.set_source_surface(img, 0, 0)
    c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()

def shadow(c, x, y, rx, a=0.28):
    c.save(); c.translate(x, y); c.scale(1, 0.22)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, rx); g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.arc(0, 0, rx, 0, 2 * math.pi); c.fill(); c.restore()

def ripples(c, x, y, s, t, a=1.0):
    for k in range(3):
        q = (t * 0.7 + k / 3) % 1
        ellipse(c, x, y, s * (60 + 110 * q), s * (60 + 110 * q) * 0.2)
        c.set_source_rgba(1, 1, 1, 0.55 * (1 - q) * a); c.set_line_width(4); c.stroke()

# ---------------- mariposas 2D con detalle (alas unidas, dibujito) ----------------
def butterfly(c, x, y, s, t, col, col2, ph=0.0):
    flap = 0.25 + 0.75 * abs(math.sin(t * 9 + ph))
    c.save(); c.translate(x, y); c.scale(s, s)
    for side in (-1, 1):
        c.save(); c.scale(side * flap, 1)
        # ala de arriba (grande) y de abajo (chica), unidas al cuerpo
        c.move_to(0, -6); c.curve_to(30, -60, 95, -55, 88, -12); c.curve_to(84, 8, 40, 10, 0, 2); c.close_path()
        fill(c, hexc(col), OUT, 4)
        c.move_to(0, 2); c.curve_to(35, 8, 70, 30, 52, 58); c.curve_to(38, 76, 10, 46, 0, 12); c.close_path()
        fill(c, hexc(col2), OUT, 4)
        for (dx, dy, r) in ((55, -30, 11), (70, -18, 6), (35, 38, 8)):   # lunares
            ellipse(c, dx, dy, r, r); c.set_source_rgba(1, 1, 1, 0.85); c.fill()
        c.restore()
    c.move_to(0, -24); c.curve_to(4, -10, 4, 30, 0, 40); c.curve_to(-4, 30, -4, -10, 0, -24); c.close_path()
    fill(c, hexc('#3B2314'), None, 0)
    for side in (-1, 1):
        c.move_to(0, -22); c.curve_to(side * 6, -40, side * 14, -48, side * 18, -52)
        c.set_source_rgba(*OUT); c.set_line_width(3); c.stroke()
        ellipse(c, side * 18, -52, 4, 4); fill(c, OUT, None, 0)
    c.restore()

def butterflies(c, t):
    for k, (x0, y0, col, col2) in enumerate(((600, 330, '#FF8A65', '#FFCC80'), (1400, 260, '#BA68C8', '#F48FB1'))):
        x = x0 + 220 * math.sin(t * 0.35 + k * 2) + 60 * math.sin(t * 1.3 + k)
        y = y0 + 60 * math.sin(t * 0.8 + k) + 25 * math.sin(t * 2.6 + k)
        butterfly(c, x, y, 0.55, t, col, col2, k)

# ---------------- barquito de hoja ----------------
def leaf(c, x, y, s, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.move_to(-70, 0); c.curve_to(-40, -45, 40, -45, 70, 0); c.curve_to(40, 45, -40, 45, -70, 0); c.close_path()
    fill(c, hexc('#66BB6A'), OUT, 5)
    c.move_to(-60, 0); c.line_to(60, 0); c.set_source_rgba(*hexc('#2E7D32')); c.set_line_width(4); c.stroke()
    for k in range(-2, 3):
        c.move_to(15 * k, 0); c.line_to(15 * k + 18, -22); c.move_to(15 * k, 0); c.line_to(15 * k + 18, 22); c.stroke()
    c.restore()

def boat(c, x, y, s, t, sail=1.0, rock=0.0):
    c.save(); c.translate(x, y); c.rotate(rock); c.scale(s, s)
    # casco: hoja doblada
    c.move_to(-95, -20); c.curve_to(-70, 30, 70, 30, 95, -20); c.curve_to(50, -5, -50, -5, -95, -20); c.close_path()
    fill(c, hexc('#4CAF50'), OUT, 5)
    c.move_to(-80, -14); c.curve_to(-40, 4, 40, 4, 80, -14); c.set_source_rgba(*hexc('#2E7D32')); c.set_line_width(4); c.stroke()
    if sail > 0:
        h = 120 * sail
        c.move_to(0, -8); c.line_to(0, -8 - h); c.set_source_rgba(*hexc('#8D5524')); c.set_line_width(7); c.stroke()
        c.save(); c.translate(0, -8 - h * 0.65); c.scale(sail, sail)
        for k in range(5):
            a = k / 5 * 2 * math.pi + 0.15 * math.sin(t * 2)
            ellipse(c, 34 * math.cos(a), 34 * math.sin(a), 26, 26); fill(c, hexc('#F48FB1'), OUT, 4)
        ellipse(c, 0, 0, 18, 18); fill(c, hexc('#FFD54F'), OUT, 4)
        c.restore()
    c.restore()

def boat_pos(t):
    if t < 22.5: return None                     # todavía es una hoja
    if t < 26.0:                                 # Coco la sostiene
        cx = COCO_X(t); return (cx + 95, GROUND - 175, 0.48, 0.0)
    x = BOAT_X(t)
    lift = 0.0
    if 64.5 < t < 67.5: lift = -55 * math.sin(math.pi * (t - 64.5) / 3.0)   # Lola lo levanta un poquito
    if t > 141.0: x = 1350 + 330 * math.cos((t - 141) * 0.35 - math.pi) ;
    y = pond_y(x) - 10 + 5 * math.sin(t * 1.6) + lift
    return (x, y, 0.62, 0.06 * math.sin(t * 1.3))

# ---------------- personajes ----------------
def draw_scene(c, t):
    bg(c, t)
    P = {}
    # ---- Tomi ----
    if t > 71.0:
        tmx = TOMI_X(t)
        if t > 95.0:      # nada: va hasta el barquito, lo empuja a la orilla y después navega con todos
            if t < 104.0: sx = kf(t, [(95.0, 790), (104.0, BOAT_X(104.0) + 100)])
            else:
                b_ = boat_pos(t); sx = (b_[0] if b_ else BOAT_X(t)) + 100
            wy = pond_y(sx)
            ripples(c, sx, wy + 8, 0.8, t)
            c.save(); c.rectangle(0, 0, W, wy + 6); c.clip()
            K.put(c, K.tomi, sx, wy + 70, 0.5, flip=t > 104.0 and t < 141.0, t=t, look=(1, 0), mood='smile', walk=t * 6)
            c.restore()
            P['tomi'] = (sx, wy - 160)
        else:
            ty = GROUND if t < 93.0 else kf(t, [(93.0, GROUND), (95.0, EDGE_L[1])])
            s = 0.6 if t < 93.0 else kf(t, [(93.0, 0.6), (95.0, 0.5)])
            shadow(c, tmx, ty + 6, 120 * s / 0.6)
            K.put(c, K.tomi, tmx, ty, s, flip=False, t=t, look=(1, 0), mood='smile', walk=t * 4 if abs(TOMI_X.vel(t)) > 12 else 0)
            P['tomi'] = (tmx, ty - 260 * s / 0.6)
    # ---- barquito (detrás de los de adelante) ----
    bp = boat_pos(t)
    if bp and t >= 26.0:
        ripples(c, bp[0], bp[1] + 12, 0.7, t, 0.8)
        boat(c, bp[0], bp[1], bp[2], t, rock=bp[3])
    # ---- Pipa (al fondo, del otro lado del charco) ----
    if t > 39.5:
        px = kf(t, [(39.5, 2100), (42.0, 1700)]); py = 728
        tilt = -0.32 * ss(45.0, 46.5, t) * (1 - ss(49.5, 51.0, t))
        neck = kf(t, [(0, 300), (45.0, 300), (46.5, 470), (49.5, 470), (51.0, 300)])
        shadow(c, px, py + 6, 110, 0.2)
        hx, hy = K.put(c, K.pipa, px, py, 0.42, flip=True, rot=tilt, t=t, neck=neck, look=(-1, 0.5) if 44 < t < 51 else (-1, 0),
                       walk=t * 7 if 39.5 < t < 42.0 else 0)
        P['pipa'] = (px - 0.42 * hx, py + 0.42 * hy)
    # ---- Lola ----
    if t > 59.0:
        if t < 64.0:   lx, ly = kf(t, [(59, 2050), (63.5, 1390)]), kf(t, [(59, 300), (63.5, 640)])
        elif t < 68.0: lx, ly = 1390 + 12 * math.sin(t * 9), 650 + (boat_pos(t)[1] - 840) * 0.9 + 8 * math.sin(t * 7)
        elif t < 71.0: lx, ly = kf(t, [(68, 1390), (71, 1000)]), kf(t, [(68, 650), (71, 420)])
        else:          lx, ly = 1000 + 150 * math.sin(t * 0.35), 400 + 20 * math.sin(t * 2.4)
        K.put(c, K.lola, lx, ly, 0.45, t=t, flap=20, look=(0.5, 0.6) if t < 71 else (-0.4, 0.3), flip=lx > 1500 and t < 64)
        P['lola'] = (lx, ly)
    # ---- Tito (orilla izquierda) ----
    if t > 49.5:
        tx = TITO_X(t); ty = 905
        reach = 300 if 54.5 < t < 60.5 else None
        shadow(c, tx, ty + 6, 170)
        K.put(c, K.tito, tx, ty, 0.55, t=t, reach=reach, look=(1, 0.3) if reach else (1, 0), lid=0.0,
              walk=t * 6 if abs(TITO_X.vel(t)) > 30 else 0)
        P['tito'] = (tx, ty)
    # ---- Coco ----
    cx = COCO_X(t); cy = GROUND + COCO_HOP(t)
    mood = 'smile'; ar, al = math.radians(65 + 6 * math.sin(t * 2)), math.radians(115 - 6 * math.sin(t * 2))
    holding = 8.0 < t < 26.2
    if holding: ar, al = math.radians(10), math.radians(170)
    if 36.5 < t < 71.0 or 82.5 < t < 87.0: mood = 'sad'
    if 37.0 < t < 40.0: mood = 'o'
    if 118.5 < t < 123.0 or 137.5 < t < 141.0 or t > 159.0:
        ar, al = math.radians(-55 + 20 * math.sin(t * 8)), math.radians(-125 - 20 * math.sin(t * 8))
    walking = abs(COCO_X.vel(t)) > 40 and abs(COCO_HOP(t)) < 4
    shadow(c, cx, GROUND + 6, 120)
    K.put(c, K.coco, cx, cy, 0.62, t=t, mood=mood, look=(1, 0.2) if t > 26 else (1, 0), arm_r=ar, arm_l=al,
          walk=t * 8 if walking else 0)
    P['coco'] = (cx, cy)
    # la hoja en las manos de Coco y la transformación en barquito
    if 6.0 < t < 22.5:
        if t < 17.0: leaf(c, cx + 95, cy - 175, 0.8, 0.1 * math.sin(t * 2))
        else:
            q = ss(17.0, 18.5, t)
            if q < 1: leaf(c, cx + 95, cy - 175, 0.8 * (1 - q) + 0.01)
            boat(c, cx + 95, cy - 175, 0.48 * q + 0.01, t, sail=ss(18.5, 21.0, t))
            if 18.0 < t < 21.5:
                for k in range(5):
                    a = k * 1.256 + t * 2
                    sparkle(c, cx + 95 + 110 * math.cos(a), cy - 220 + 70 * math.sin(a), 16, ['#FFD54F', '#F48FB1', '#81D4FA'][k % 3])
    elif bp and t < 26.0:
        boat(c, bp[0], bp[1], bp[2], t)
    # viento
    if 27.5 < t < 31.5:
        q = (t - 27.5) / 4
        for k in range(6):
            x = -200 + 2400 * ((q * 1.3 + k / 6) % 1); y = 640 + 60 * math.sin(k * 2 + t * 3)
            c.move_to(x, y); c.curve_to(x + 60, y - 20, x + 120, y + 20, x + 180, y)
            c.set_source_rgba(1, 1, 1, 0.7 * math.sin(math.pi * q)); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            leaf(c, x + 200, y - 30 + 20 * math.sin(t * 5 + k), 0.22, t * 4 + k)
    butterflies(c, t)
    return P

def front(c, t, P):
    if 118.5 < t < 123.0:
        q = (t - 118.5) / 4.5; cx, cy = P['coco']; heart(c, cx + 60, cy - 420 - 80 * q, 1.1, math.sin(math.pi * q))
    if 143.0 < t < 158.0 and 'lola' in P:
        lx, ly = P['lola']
        for k in range(3):
            ph = (t * 0.7 + k / 3) % 1
            music_note(c, lx + 40 + 70 * ph, ly - 80 - 150 * ph, math.sin(math.pi * ph), ['#E91E63', '#1E88E5', '#FFD600'][k])
    cx, cy = P['coco']
    B = [(12.5, 4.0, cx, cy - 360, '¡Un barquito!', 50), (22.5, 4.0, cx, cy - 360, '¡A navegar!', 50),
         (37.0, 3.0, cx, cy - 360, '¡Mi barquito!', 50), (82.5, 4.0, cx, cy - 360, '¡En el medio!', 48),
         (118.5, 4.0, cx, cy - 360, '¡Gracias, Tomi!', 48), (137.5, 3.5, cx, cy - 360, '¡Todos juntos!', 50)]
    if 'pipa' in P:
        px, py = P['pipa']; B += [(41.0, 4.5, px - 40, py - 50, '¡Cuello largo!', 42), (47.0, 3.0, px - 40, py - 50, 'No llego...', 44)]
    if 'tito' in P:
        tx, ty = P['tito']; B += [(51.0, 4.0, tx, ty - 380, '¡Con mi trompa!', 44), (57.0, 3.0, tx, ty - 380, 'Tampoco...', 44)]
    if 'lola' in P:
        lx, ly = P['lola']; B += [(61.0, 4.0, lx, ly - 100, '¡Lo traigo!', 46), (67.5, 3.0, lx, ly - 100, '¡Pesa mucho!', 44)]
    if 'tomi' in P:
        tx, ty = P['tomi']; B += [(78.5, 3.0, tx, ty - 20, '¿Qué pasa?', 46), (87.5, 4.5, tx, ty - 20, '¡Yo sé nadar!', 48),
                                  (123.5, 5.5, tx, ty - 20, '¡En el agua soy rapidito!', 40)]
    for (t0, d, x, y, txt, sz) in B:
        bubble(c, x, y, txt, (t - t0) / d, sz)

CAM = [(0, 1.0, 960, 540), (11.5, 1.0, 960, 540), (12.5, 1.2, 760, 640), (21.8, 1.2, 760, 640), (23.0, 1.0, 960, 540),
       (93.5, 1.0, 960, 540), (95.0, 1.15, 1100, 640), (116.0, 1.15, 1100, 640), (117.5, 1.0, 960, 540)]
def camera(t):
    z = kf(t, [(a, b) for a, b, _, _ in CAM]); x = kf(t, [(a, d) for a, _, d, _ in CAM]); y = kf(t, [(a, e) for a, _, _, e in CAM])
    return z, max(W / (2 * z), min(W - W / (2 * z), x)), max(H / (2 * z), min(H - H / (2 * z), y))

def overlay(c, t):
    if t < 5.6:
        a = 1 - ss(4.8, 5.5, t)
        c.push_group()
        word(c, '¡El barquito', W / 2, 220, 130 * K_back((t - 0.5) / 0.6) + 0.01, colors=['#43A047', '#1E88E5', '#FFD600', '#E91E63'], tilt=0.05, outline=10)
        word(c, 'de Coco!', W / 2, 370, 140 * K_back((t - 0.9) / 0.6) + 0.01, colors=['#A0582C', '#FF8A65', '#1E88E5'], tilt=0.05, outline=10)
        c.pop_group_to_source(); c.paint_with_alpha(a)
    if t > 158.5:
        s = K_back((t - 158.5) / 0.7)
        word(c, '¡Juntos', W / 2, 180, 120 * s + 0.01, colors=['#43A047', '#1E88E5', '#FFD600'], tilt=0.04, outline=10)
        word(c, 'es mejor!', W / 2, 320, 120 * s + 0.01, colors=['#E91E63', '#FF8A65', '#7CCB5B'], tilt=0.04, outline=10)
    a = max(1 - ss(0, 0.8, t), ss(DUR - 2.0, DUR, t))
    if a > 0: c.set_source_rgba(1, 1, 1, a); c.paint()

def full(c, t):
    z, cx, cy = camera(t)
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)
    P = draw_scene(c, t); front(c, t, P)
    c.restore(); overlay(c, t)

def guion():
    out = ['GUION PARA MALENA — ¡El barquito de Coco!', '',
           '1) QUIÉN HABLA (solo para que sepas; NO lo pegues en ElevenLabs):']
    for _, _, who, txt, _ in DIALOGO: out.append(f'   {who}: {txt}')
    out += ['', '2) TEXTO PARA PEGAR EN ELEVENLABS (desde acá hasta el final).',
            '   Lo que está entre [corchetes] NO se lee: es cómo decirlo. Dejá la línea vacía entre frases.', '']
    for _, _, who, txt, tag in DIALOGO: out += [f'[{tag}] {txt}', '']
    return '\n'.join(out)

if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'srt':
        print(srt(NARRACION, float(args[1]) if len(args) > 1 else 0.0)); sys.exit()
    if args and args[0] == 'guion':
        print(guion(), end=''); sys.exit()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    if args and args[0] == 'stills':
        for t in map(float, args[1:]):
            c.save(); full(c, t); c.restore(); surf.write_to_png(f'ep31_{t}.png')
    else:
        t0, t1 = (float(args[1]), float(args[2])) if args and args[0] == 'range' else (0, DUR)
        out = sys.stdout.buffer
        for i in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
            c.save(); full(c, i / FPS); c.restore(); surf.flush(); out.write(surf.get_data())
