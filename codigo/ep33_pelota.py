"""Episodio 33 — ¡La pelota de Coco! (164 s). Aventurita con diálogos (Malena hace a la narradora y a cada amigo).
Coco estrena una pelota de colores y juega con Tito. De una patada fuerte, la pelota vuela y queda trabada en el árbol.
Coco salta (no llega), Lola la empuja con el piquito (está trabada), Pipa estira el cuello (¡casi!), Tito no alcanza
con la trompa. Llega Tomi: "¿y si lo intentamos todos juntos?". Coco se sube al lomo de Tito, Pipa lo sostiene con la
cabeza, Coco la toca y Lola le da el último empujoncito... ¡la pelota cae justito sobre el caparazón de Tomi!
Final: juegan todos juntos, pero bien bajito. Enseñanza: lo que uno solo no puede, entre todos sí se puede.

Movimiento con resortes SUAVES (regla del canal): saltitos bajos (≤ 60 px) y bien amortiguados.
Uso:  python3 ep33_pelota.py [range a b] | stills 20 70 | srt 5.5 | guion"""
import cairo, math, sys
import cuerpos as K
from amigos import hexc, ellipse, fill, OUT
from logos import word, sparkle
from ep02_puente_del_rio import kf, ss, K_back
from ep03_donde_esta_tomi import bubble
from ep09_semilla_magica import cloud, srt
from ep14_bananas_papa import heart
from ep29_sorpresa_tomi import BG, big_tree, bush

W, H, FPS = 1920, 1080, 30
DUR = 164.0
GROUND = 900
TREE_X = 1385
STUCK = (1265, 318)
BR = 42                      # radio de la pelota
YG = GROUND - BR + 6         # pelota apoyada en el pasto

DIALOGO = [
    (6.5, 12.0, 'Narradora', 'Una tarde soleada, Coco estrenaba su pelota nueva, de muchos colores.'),
    (13.0, 16.5, 'Coco', '¡Miren mi pelota nueva! ¡Juguemos, Tito!'),
    (17.5, 20.5, 'Tito', '¡Sí! ¡Pasámela, Coco!'),
    (24.5, 30.0, 'Narradora', 'Pero Coco pateó tan fuerte, tan fuerte, que la pelota voló... ¡y quedó trabada en el árbol!'),
    (31.0, 34.0, 'Coco', '¡Oh, no! ¡Mi pelota!'),
    (35.0, 38.0, 'Coco', '¡Yo la bajo! ¡Saltando!'),
    (43.5, 46.5, 'Coco', 'Uf... está muy alto.'),
    (47.5, 51.0, 'Lola', '¡Yo vuelo y la empujo con el piquito!'),
    (57.0, 60.0, 'Lola', '¡Uy! ¡Está muy trabada!'),
    (61.0, 64.5, 'Pipa', '¡Yo tengo el cuello más largo de la selva!'),
    (69.5, 72.5, 'Pipa', '¡Casi... casi! ¡No llego!'),
    (76.0, 79.5, 'Tito', 'Y yo, con la trompa, tampoco alcanzo.'),
    (80.5, 85.5, 'Narradora', 'Los amigos se pusieron tristes... hasta que llegó Tomi, despacito, como siempre.'),
    (88.5, 93.5, 'Tomi', 'Solos no llegamos... pero ¿y si lo intentamos todos juntos?'),
    (94.5, 96.5, 'Todos', '¡Todos juntos!'),
    (97.5, 102.5, 'Narradora', 'Tito se agachó, y Coco se subió a su lomo, bien arriba.'),
    (104.0, 107.0, 'Coco', '¡La toco! ¡Pero no sale!'),
    (108.0, 111.5, 'Coco', '¡Lola, ayudame! ¡Empujemos juntos!'),
    (115.0, 119.5, 'Narradora', '¡Y la pelota cayó... justito arriba de Tomi!'),
    (120.5, 124.0, 'Tomi', '¡Ay, qué susto! Ji, ji, ji.'),
    (125.0, 128.0, 'Coco', '¡Bajamos la pelota!'),
    (129.0, 131.0, 'Todos', '¡Bieeen!'),
    (132.0, 136.5, 'Coco', '¡Gracias, amigos! ¡Ahora juguemos todos juntos!'),
    (138.0, 143.5, 'Tomi', 'Lo que uno solo no puede... ¡entre todos sí se puede!'),
    (145.0, 151.0, 'Narradora', 'Y así, los amigos jugaron a la pelota toda la tarde... ¡pero bien bajito!'),
]
NARRACION = [(a, b, txt) for a, b, _, txt in DIALOGO]
TAGS = ['[tono dulce de cuento, tranquilo]', '[alegre, orgulloso]', '[entusiasmado]',
        '[con suspenso, acelerando] ... [sorprendida]', '[preocupado]', '[decidido]', '[cansado, suspira]',
        '[aguda, charlatana]', '[esforzándose] ... [sorprendida]', '[orgullosa, alegre]', '[estirándose, con esfuerzo]',
        '[tímido, bajito]', '[triste] ... [tierno, despacio]', '[lento y sabio, tranquilo]', '[todos a la vez, con alegría]',
        '[narrando, animada]', '[esforzándose]', '[pidiendo ayuda, entusiasmado]', '[con emoción] ... [riéndose]',
        '[sorprendida, después se ríe bajito]', '[feliz, gritando]', '[todos, festejando]', '[agradecido, alegre]',
        '[sabio, cálido]', '[cálido, cerrando el cuento, sonriendo]']
assert len(TAGS) == len(DIALOGO)

# ---------------- resortes suaves ----------------
class Spring:
    def __init__(self, target, f=1.6, z=0.75, sub=8):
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
def hops(times, h=36, d=0.16):
    def f(t):
        for t0 in times:
            if t0 < t < t0 + d: return -h
        return 0.0
    return f

COCO_JUMPS = [38.6, 39.6, 40.6, 41.6]
YAY = [129.1, 130.1]
COCO_X = Spring(K_([(0, 620), (22.0, 620), (35.5, 620), (37.5, 1150), (43.0, 1150), (47.0, 800), (96.0, 800),
                    (98.5, 1215), (121.0, 1215), (122.5, 1110), (126.0, 1110), (127.5, 620), (164, 620)]), f=1.3, z=0.8)
COCO_UP = Spring(K_([(0, 0), (99.0, 0), (101.0, 190), (121.0, 190), (122.6, 0), (164, 0)]), f=1.2, z=0.85)
COCO_Y = Spring(hops(COCO_JUMPS + YAY, 52, 0.2), f=2.4, z=0.72)
TITO_X = Spring(K_([(0, 1000), (73.5, 1000), (75.5, 1210), (96.0, 1210), (98.0, 1330), (123.0, 1330), (126.0, 900), (164, 900)]), f=1.1, z=0.85)
TITO_Y = Spring(hops(YAY, 36), f=2.4, z=0.72)
PIPA_X = Spring(K_([(0, 1690), (62.0, 1690), (64.0, 1330), (73.0, 1330), (75.0, 1650), (104.0, 1650), (106.0, 1450),
                    (124.0, 1450), (126.5, 1520), (164, 1520)]), f=1.0, z=0.85)
PIPA_NECK = Spring(K_([(0, 300), (65.0, 300), (67.5, 580), (73.0, 580), (75.0, 300), (106.5, 300), (108.5, 420),
                       (117.0, 420), (118.5, 300), (164, 300)]), f=1.1, z=0.85)
PIPA_Y = Spring(hops(YAY, 34), f=2.4, z=0.72)
TOMI_X = Spring(K_([(0, -250), (81.0, -250), (88.0, 560), (106.0, 560), (111.5, 1080), (164, 1080)]), f=0.8, z=0.95)

# ---------------- la pelota ----------------
# (t0, t1, (x0, y0), (x1, y1), altura del arco)
BALL = [(13.8, 15.0, (712, YG), (895, YG), 110), (19.0, 20.2, (895, YG), (712, YG), 110),
        (21.6, 22.8, (712, YG), (895, YG), 110), (22.8, 23.1, (895, YG), (712, YG), 0),
        (23.4, 25.0, (712, YG), STUCK, 380),
        (114.0, 114.9, STUCK, (1080, GROUND - 230), 40), (114.9, 115.9, (1080, GROUND - 230), (985, YG), 90),
        (115.9, 116.6, (985, YG), (900, YG), 30), (116.6, 117.6, (900, YG), (830, YG), 0),
        # todos juntos, bien bajito: Coco → Tito → Tomi → Pipa → Tomi → Tito → Coco …
        (137.0, 138.2, (830, YG), (700, YG), 0), (139.0, 140.4, (700, YG), (880, YG), 70),
        (141.5, 142.9, (880, YG), (1040, YG), 60), (144.0, 145.6, (1040, YG), (1450, YG), 70),
        (146.6, 148.2, (1450, YG), (1040, YG), 70), (149.2, 150.6, (1040, YG), (880, YG), 60),
        (151.6, 153.0, (880, YG), (700, YG), 70), (154.0, 155.4, (700, YG), (880, YG), 70),
        (156.4, 157.8, (880, YG), (700, YG), 60)]
WOBBLE = [(52.5, 55.5), (69.0, 72.0), (104.0, 107.5), (112.0, 114.0)]

def ball_pos(t):
    x, y = BALL[0][2]; spin = 0.0; moving = False
    for (t0, t1, p0, p1, h) in BALL:
        if t >= t1: x, y = p1; spin += (p1[0] - p0[0]) / BR
        elif t0 <= t < t1:
            u = (t - t0) / (t1 - t0); u2 = u if h else 1 - (1 - u) ** 2
            x = p0[0] + (p1[0] - p0[0]) * u2; y = p0[1] + (p1[1] - p0[1]) * u - 4 * h * u * (1 - u)
            spin += (p1[0] - p0[0]) * u2 / BR; moving = True; break
        else: break
    stuck = 25.0 <= t < 114.0
    if stuck:
        for (a, b) in WOBBLE:
            if a < t < b: x += 7 * math.sin((t - a) * 18) * math.sin(math.pi * (t - a) / (b - a))
    if 25.0 <= t < 25.8: y += 10 * math.sin((t - 25.0) * 20) * (1 - (t - 25.0) / 0.8)
    return x, y, spin, moving

def draw_ball(c, x, y, spin):
    ellipse(c, x, GROUND + 6, BR * 0.9 * max(0.3, 1 - (GROUND - y) / 700), 9); c.set_source_rgba(0, 0, 0, 0.12 * max(0, 1 - (GROUND - y) / 500)); c.fill()
    c.save(); c.translate(x, y); c.rotate(spin)
    cols = ['#E53935', '#FFD600', '#1E88E5', '#FFFFFF', '#43A047', '#FF80AB']
    for k in range(6):
        c.move_to(0, 0); c.arc(0, 0, BR, k * math.pi / 3, (k + 1) * math.pi / 3); c.close_path()
        c.set_source_rgba(*hexc(cols[k])); c.fill()
    ellipse(c, 0, 0, BR, BR); c.set_source_rgba(*hexc('#3B2314')); c.set_line_width(6); c.stroke()
    ellipse(c, 0, 0, 9, 9); fill(c, hexc('#FFFFFF'), OUT, 4)
    c.restore()
    ellipse(c, x - 14, y - 16, 12, 8); c.set_source_rgba(1, 1, 1, 0.55); c.fill()

# ---------------- escenario ----------------
def flowers(c, t):
    for k, x in enumerate((420, 560, 1130, 1600, 1830, 250)):
        y = GROUND + 40 + 18 * (k % 2); sw = 4 * math.sin(t * 1.5 + k)
        c.move_to(x, y); c.line_to(x + sw, y - 45); c.set_source_rgba(*hexc('#33691E')); c.set_line_width(5); c.stroke()
        for p in range(5):
            a = p * 2 * math.pi / 5 + t * 0.2
            ellipse(c, x + sw + 14 * math.cos(a), y - 45 + 14 * math.sin(a), 10, 10); fill(c, hexc(['#FF80AB', '#FFD54F', '#CE93D8'][k % 3]), OUT, 3)
        ellipse(c, x + sw, y - 45, 8, 8); fill(c, hexc('#FFB300'), OUT, 3)

def draw_world(c, t):
    c.set_source_surface(BG, 0, 0); c.paint()
    for (x0, y0, s, sp) in ((150, 140, 0.9, 9), (900, 90, 0.7, 6), (1500, 170, 0.8, 7)):
        cloud(c, (x0 + sp * t) % (W + 300) - 200, y0, s)
    big_tree(c, 150, t, 0.9)
    big_tree(c, TREE_X, t, 1.0)
    flowers(c, t)

def lola_home(t): return 820 + 170 * math.sin(t * 0.3), 330 + 20 * math.sin(t * 2.6)

def draw_chars(c, t):
    P = {}
    bx, by, spin, moving = ball_pos(t)
    ball_drawn = False
    def ball():
        nonlocal ball_drawn
        if not ball_drawn: draw_ball(c, bx, by, spin); ball_drawn = True
    stuck = 25.0 <= t < 114.0
    if stuck: ball()                                    # en el árbol queda detrás de todos
    # ---- Pipa (atrás) ----
    px = PIPA_X(t); py = GROUND + PIPA_Y(t); neck = PIPA_NECK(t)
    look_p = (-0.3, -1) if (66 < t < 73 or 108 < t < 117) else ((-1, -0.6) if 25 < t < 34 else (-1, 0.3 if t > 137 else 0))
    hx, hy = K.put(c, K.pipa, px, py, 0.6, flip=True, t=t, neck=neck, look=look_p,
                   walk=t * 5 if abs(PIPA_X.vel(t)) > 20 else 0)
    P['pipa'] = (px - 0.6 * hx, py + 0.6 * hy)
    # ---- Tito ----
    tx = TITO_X(t); ty = GROUND + TITO_Y(t)
    face_right = 73.0 < t < 124.0
    reach = None
    if 17.5 < t < 23.0 or 136.5 < t < 158: reach = 150 + 20 * math.sin(t * 3)
    if 76.0 < t < 80.0: reach = 200
    squat = 0.93 if 97.5 < t < 99.5 else 1.0                       # se agacha un poquito para que suba Coco
    sad = 80.5 < t < 87
    K.put(c, K.tito, tx, ty, 0.64, flip=not face_right, sq=squat, t=t, reach=reach,
          look=(1, -0.8) if face_right and (75 < t < 80 or 100 < t < 117) else (1, 0.3),
          walk=t * 6 if abs(TITO_X.vel(t)) > 30 else 0)
    P['tito'] = (tx, ty)
    # ---- Tomi ----
    tmx = TOMI_X(t)
    hide = ss(114.8, 115.2, t) * (1 - ss(118.5, 120.2, t))
    K.put(c, K.tomi, tmx, GROUND, 0.6, flip=True, t=t, look=(1, -0.4) if 108 < t < 114 else (1, 0),
          walk=t * 4 if abs(TOMI_X.vel(t)) > 15 else 0, hide=hide, mood='smile')
    P['tomi'] = tmx
    # ---- Coco ----
    cx = COCO_X(t); up = COCO_UP(t); cy = GROUND - up + COCO_Y(t)
    on_tito = up > 30
    if on_tito: cy -= 6 * math.sin(t * 2)                         # se balancea un poquito arriba de Tito
    mood = 'smile'; ar, al = math.radians(65 + 6 * math.sin(t * 2)), math.radians(115 - 6 * math.sin(t * 2))
    if 25.0 < t < 34.0: mood = 'o'
    if 43.5 < t < 47.0 or 80.5 < t < 87.0: mood = 'sad'
    if 38.4 < t < 42.4 or 103.0 < t < 114.0:                        # brazos arriba para alcanzarla
        ar, al = math.radians(-42 + 5 * math.sin(t * 6)), math.radians(-138 - 5 * math.sin(t * 6))
    if 114.0 < t < 116.0: mood = 'o'
    if 129.0 < t < 131.5 or t > 158.0: ar, al = math.radians(-55 + 20 * math.sin(t * 8)), math.radians(-125 - 20 * math.sin(t * 8))
    walking = abs(COCO_X.vel(t)) > 40 and abs(COCO_Y(t)) < 4 and not on_tito
    K.put(c, K.coco, cx, cy, 0.62, t=t, mood=mood, look=(1, -0.7) if (38 < t < 47 or 103 < t < 114) else (1, 0),
          arm_r=ar, arm_l=al, arm_len=140 if 103 < t < 114 else 115, walk=t * 8 if walking else 0)
    P['coco'] = (cx, cy)
    if not stuck: ball()                                             # en el pasto, delante de los amigos
    # ---- Lola ----
    if 50.0 < t < 57.0:                                              # vuela y empuja con el piquito
        q = ss(50.0, 52.0, t); lx = kf(t, [(50, lola_home(50)[0]), (52, STUCK[0] + 115)]) + 10 * math.sin(t * 9) * q
        ly = kf(t, [(50, lola_home(50)[1]), (52, STUCK[1] + 10)]) + 8 * math.sin(t * 7)
    elif 110.5 < t < 115.5:
        lx = kf(t, [(110.5, lola_home(110.5)[0]), (112.0, STUCK[0] + 115), (114.0, STUCK[0] + 100), (115.5, 1500)]) + 8 * math.sin(t * 9)
        ly = kf(t, [(110.5, lola_home(110.5)[1]), (112.0, STUCK[1] + 10), (114.0, STUCK[1] + 10), (115.5, 330)])
    elif t > 152.0:
        lx = kf(t, [(152, lola_home(152)[0]), (154, 1640)]); ly = kf(t, [(152, lola_home(152)[1]), (154, 470)]) + 15 * math.sin(t * 3)
    else:
        lx, ly = lola_home(t)
    K.put(c, K.lola, lx, ly, 0.5, flip=(50 < t < 57 or 110.5 < t < 115.5), t=t, flap=20, look=(-0.6, 0.3))
    P['lola'] = (lx, ly)
    return P

def front(c, t, P):
    bush(c, 1840, GROUND + 25, 300, t)
    bx, by, _, _ = ball_pos(t)
    if 24.8 < t < 26.4:                                              # hojitas que caen cuando se traba
        for k in range(6):
            q = t - 24.8; x = STUCK[0] - 60 + 25 * k + 20 * math.sin(q * 3 + k); y = STUCK[1] + 140 * q * (0.6 + 0.1 * k)
            c.save(); c.translate(x, y); c.rotate(q * 3 + k); ellipse(c, 0, 0, 13, 7); fill(c, hexc('#66BB6A'), OUT, 3); c.restore()
    if 114.8 < t < 116.5:                                            # ¡toc! sobre el caparazón
        q = (t - 114.8) / 1.7
        for k in range(5): sparkle(c, 1080 + 110 * math.cos(k * 1.26) * q, GROUND - 210 + 70 * math.sin(k * 1.26) * q, 16 * (1 - q), '#FFF59D')
    if 129.0 < t < 133.0:
        q = (t - 129) / 4
        for k in range(3): heart(c, 620 + 300 * k, GROUND - 430 - 90 * q, 1.1, math.sin(math.pi * q))
    cx, cy = P['coco']; tx, ty = P['tito']; pxh, pyh = P['pipa']; lx, ly = P['lola']; tm = P['tomi']
    B = [(13.0, 3.5, cx, cy - 340, '¡Mi pelota nueva!', 44), (17.5, 3.0, tx, ty - 330, '¡Pasámela!', 50),
         (31.0, 3.0, cx, cy - 340, '¡Mi pelota!', 50), (35.0, 3.0, cx, cy - 340, '¡Yo la bajo!', 48),
         (43.5, 3.0, cx, cy - 340, 'Está muy alto...', 44), (47.5, 3.5, lx, ly - 110, '¡Con el piquito!', 44),
         (57.0, 3.0, lx, ly - 110, '¡Está trabada!', 46), (61.0, 3.5, pxh, pyh - 60, '¡Mi cuello largo!', 44),
         (69.5, 3.0, pxh - 160, pyh + 40, '¡Casi... casi!', 46), (76.0, 3.5, tx, ty - 330, 'No alcanzo...', 46),
         (88.5, 5.0, tm, GROUND - 270, '¿Todos juntos?', 48), (94.5, 2.0, 960, 330, '¡Todos juntos!', 60),
         (104.0, 3.0, cx - 120, cy - 300, '¡La toco!', 46), (108.0, 3.5, cx - 150, cy - 300, '¡Ayudame, Lola!', 42),
         (120.5, 3.5, tm, GROUND - 270, '¡Qué susto!', 48), (125.0, 3.0, cx, cy - 340, '¡La bajamos!', 48),
         (132.0, 4.5, cx, cy - 340, '¡Juguemos todos!', 44), (138.0, 5.5, tm, GROUND - 270, '¡Juntos se puede!', 44)]
    for (t0, d, x, y, txt, sz) in B:
        bubble(c, x, y, txt, (t - t0) / d, sz)

CAM = [(0, 1.0, 960, 540), (13.0, 1.0, 960, 540), (14.0, 1.2, 820, 620), (22.0, 1.2, 820, 620), (23.4, 1.0, 960, 540),
       (36.5, 1.0, 960, 540), (38.0, 1.2, 1160, 520), (46.5, 1.2, 1160, 520), (48.0, 1.0, 960, 540),
       (65.5, 1.0, 960, 540), (67.0, 1.25, 1280, 460), (72.5, 1.25, 1280, 460), (74.0, 1.0, 960, 540),
       (100.0, 1.0, 960, 540), (102.0, 1.2, 1200, 480), (113.8, 1.2, 1200, 480), (115.5, 1.0, 960, 540),
       (119.5, 1.0, 960, 540), (120.5, 1.3, 1080, 660), (123.8, 1.3, 1080, 660), (125.0, 1.0, 960, 540)]
def camera(t):
    z = kf(t, [(a, b) for a, b, _, _ in CAM]); x = kf(t, [(a, d) for a, _, d, _ in CAM]); y = kf(t, [(a, e) for a, _, _, e in CAM])
    return z, max(W / (2 * z), min(W - W / (2 * z), x)), max(H / (2 * z), min(H - H / (2 * z), y))

def overlay(c, t):
    if t < 5.6:
        a = 1 - ss(4.8, 5.5, t)
        c.push_group()
        word(c, '¡La pelota', W / 2, 230, 130 * K_back((t - 0.5) / 0.6) + 0.01, colors=['#E53935', '#FFD600', '#1E88E5', '#43A047'], tilt=0.05, outline=10)
        word(c, 'de Coco!', W / 2, 380, 150 * K_back((t - 0.9) / 0.6) + 0.01, colors=['#A0582C', '#FF80AB', '#FFD600'], start=1, tilt=0.06, outline=10)
        c.pop_group_to_source(); c.paint_with_alpha(a)
    if t > 157.5:
        s = K_back((t - 157.5) / 0.7)
        word(c, '¡Juntos', W / 2, 170, 120 * s + 0.01, colors=['#1E88E5', '#43A047', '#FFD600'], tilt=0.04, outline=10)
        word(c, 'se puede!', W / 2, 310, 120 * s + 0.01, colors=['#E91E63', '#8FB8E8', '#FFD600'], tilt=0.04, outline=10)
    a = max(1 - ss(0, 0.8, t), ss(DUR - 2.0, DUR, t))
    if a > 0: c.set_source_rgba(1, 1, 1, a); c.paint()

def full(c, t):
    z, cx, cy = camera(t)
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)
    draw_world(c, t); P = draw_chars(c, t); front(c, t, P)
    c.restore(); overlay(c, t)

def guion():
    """Dos partes: quién dice cada frase (para Gino) y el TEXTO PARA PEGAR en ElevenLabs, SIN nombres."""
    out = ['GUION PARA MALENA — ¡La pelota de Coco!', '',
           '1) QUIÉN HABLA (solo para que sepas; NO lo pegues en ElevenLabs):']
    for _, _, who, txt in DIALOGO: out.append(f'   {who}: {txt}')
    out += ['', '2) TEXTO PARA PEGAR EN ELEVENLABS (voz Malena, eleven v4; copiá desde acá hasta el final):', '']
    for (_, _, _, txt), tg in zip(DIALOGO, TAGS):
        if ' ... ' in tg:                       # dos indicaciones: la primera al principio, la segunda en la mitad
            t1, t2 = tg.split(' ... '); cut = txt.find('...')
            txt = f'{t1} {txt[:cut + 3]} {t2} {txt[cut + 3:].strip()}' if cut > 0 else f'{t1} {txt}'
        else: txt = f'{tg} {txt}'
        out += [txt + ' [pausa larga]', '']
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
            c.save(); full(c, t); c.restore(); surf.write_to_png(f'ep33_{t}.png')
    else:
        t0, t1 = (float(args[1]), float(args[2])) if args and args[0] == 'range' else (0, DUR)
        out = sys.stdout.buffer
        for i in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
            c.save(); full(c, i / FPS); c.restore(); surf.flush(); out.write(surf.get_data())
