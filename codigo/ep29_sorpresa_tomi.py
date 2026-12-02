"""Episodio 29 — ¡Sorpresa para Tomi! (185 s). Aventurita con DIÁLOGOS (Malena hace al narrador y a cada amigo).
Es el cumple de Tomi. Los amigos arman una fiesta sorpresa: Tito infla globos (uno se escapa y Pipa lo atrapa con
su cuello largo), Pipa cuelga la guirnalda, Lola ensaya una canción y Mamá Coco trae una torta de bananas.
Coco tiene que entretener a Tomi... ¡pero no se puede quedar quieto! Al final: ¡SORPRESA! Tomi se esconde en el
caparazón, se asoma, y festejan todos juntos. Enseñanza: lo más lindo de un cumple es compartirlo con los amigos.

Movimiento con resortes (idea de Lemo-Opuscar, aplicada a los cuerpos de cuerpos.py): cada personaje sigue su
posición objetivo con un resorte amortiguado, así anticipa, se pasa un poquito y frena solo; se inclina hacia donde
va y se aplasta/estira con la aceleración vertical.

Uso:  python3 ep29_sorpresa_tomi.py [range a b] | stills 20 70 | srt 5.5 | guion"""
import cairo, math, sys
import cuerpos as K
from amigos import hexc, ellipse, fill, OUT
from logos import word, sparkle
from ep02_puente_del_rio import kf, ss, K_back, music_note, palm
from ep03_donde_esta_tomi import bubble
from ep09_semilla_magica import cloud, srt
from ep14_bananas_papa import heart

W, H, FPS = 1920, 1080, 30
DUR = 185.0
GROUND = 900
WW = 3840                     # mundo: claro (0-1920) + camino (1920-3840)
BUSH = (1250, GROUND)         # arbusto para esconderse
STUMP = (620, GROUND)         # tronco con la torta
BAL_TREE = 170                # árbol donde se atan los globos

# (inicio, fin, quién, texto) — tiempos sin la intro
DIALOGO = [
    (6.5, 12.5, 'Narradora', 'Hoy es un día muy especial en la selva... ¡es el cumpleaños de Tomi!'),
    (13.5, 17.0, 'Coco', '¡Amigos, amigos! ¡Hoy Tomi cumple años!'),
    (18.0, 21.5, 'Lola', '¡Hagamos una fiesta sorpresa!'),
    (23.0, 27.0, 'Pipa', '¡Sí! Pero Tomi no se tiene que enterar.'),
    (28.5, 32.0, 'Tito', 'Yo inflo los globos con mi trompa.'),
    (33.0, 37.0, 'Pipa', 'Y yo cuelgo la guirnalda, ¡que llego bien alto!'),
    (38.0, 41.0, 'Lola', '¡Y yo preparo una canción!'),
    (42.0, 45.5, 'Coco', '¿Y quién se queda con Tomi?'),
    (46.5, 50.0, 'Coco', 'Está bien... ¡voy yo!'),
    (53.0, 58.0, 'Narradora', 'Coco fue a buscar a Tomi, que caminaba despacito, como siempre.'),
    (59.0, 62.5, 'Coco', '¡Hola, Tomi! ¿Vamos a pasear?'),
    (64.0, 67.5, 'Tomi', 'Bueno... pero despacito, ¿eh?'),
    (69.0, 73.5, 'Narradora', 'Coco tenía tantas ganas de que llegara la fiesta, ¡que no se podía quedar quieto!'),
    (74.5, 78.0, 'Tomi', '¿Por qué tanto apuro, Coco?'),
    (79.5, 82.5, 'Coco', '¡Por nada! ¡Por nada!'),
    (87.0, 92.5, 'Narradora', 'Mientras tanto, en el claro, los amigos preparaban todo.'),
    (93.5, 97.0, 'Tito', '¡Uno, dos... y tres!'),
    (98.0, 100.5, 'Tito', '¡Uy, se me escapa!'),
    (102.0, 106.0, 'Pipa', '¡Lo tengo! Para eso tengo el cuello largo.'),
    (107.0, 112.5, 'Narradora', 'Y Mamá Coco trajo una torta de bananas, ¡con velitas!'),
    (114.0, 118.0, 'Pipa', '¡Shh! ¡Ya vienen! ¡Todos a esconderse!'),
    (121.0, 124.5, 'Tomi', 'Escucho ruidos... ¿qué es eso?'),
    (125.5, 129.5, 'Coco', '¡Son los pajaritos! Tomi... cerrá los ojitos.'),
    (130.5, 133.5, 'Tomi', '¿Ya puedo abrirlos?'),
    (134.5, 136.5, 'Coco', '¡Ahora sí!'),
    (137.5, 139.5, 'Todos', '¡¡Sorpresa!!'),
    (140.5, 145.0, 'Narradora', 'Tomi se asustó tanto... ¡que se escondió en su caparazón!'),
    (146.0, 150.0, 'Tomi', '¿Todo esto... es para mí?'),
    (151.0, 154.5, 'Todos', '¡Feliz cumpleaños, Tomi!'),
    (156.0, 161.0, 'Narradora', 'Lola cantó la canción del cumple, y todos aplaudieron.'),
    (163.5, 167.5, 'Tomi', '¡Gracias, amigos! ¡Es el mejor cumpleaños!'),
    (168.5, 175.0, 'Narradora', 'Porque lo más lindo de un cumpleaños... es festejarlo con los amigos.'),
]
NARRACION = [(a, b, txt) for a, b, _, txt in DIALOGO]

# ---------------- resortes ----------------
class Spring:
    """Sigue target(t) con un resorte amortiguado (frecuencia f en Hz, amortiguación z<1 = se pasa un poquito).
    Se simula una sola vez desde t=0, así cualquier tramo del render da exactamente lo mismo."""
    def __init__(self, target, f=2.2, z=0.55, sub=8):
        n = int(DUR * FPS) + 2; dt = 1.0 / (FPS * sub)
        w = 2 * math.pi * f
        x = target(0.0); v = 0.0
        self.x, self.v, self.a = [x], [0.0], [0.0]
        for i in range(1, n):
            for k in range(sub):
                t = (i - 1) / FPS + k * dt
                acc = w * w * (target(t) - x) - 2 * z * w * v
                v += acc * dt; x += v * dt
            self.x.append(x); self.v.append(v); self.a.append(acc)
    def _i(self, t): return max(0, min(len(self.x) - 1, int(round(t * FPS))))
    def __call__(self, t): return self.x[self._i(t)]
    def vel(self, t): return self.v[self._i(t)]
    def acc(self, t): return self.a[self._i(t)]

def K_(keys): return lambda t: kf(t, keys)

# posiciones objetivo (x) de cada uno
COCO_X = Spring(K_([(0, -200), (10.0, -200), (13.0, 780), (46.5, 780), (49.0, 780), (51.0, 2500), (52.5, 2600), (58.5, 2600),
                    (60.0, 3000), (68.0, 3000), (70.0, 2880), (71.0, 2640), (72.0, 2840), (73.0, 2580), (74.0, 2800), (77.0, 2780),
                    (83.0, 2700), (84.0, 2700), (119.5, 2700), (121.0, 2100), (125.0, 1820), (137.0, 1820), (138.0, 1840),
                    (150.0, 1840), (152.0, 1180), (185, 1180)]), f=1.8, z=0.5)
TOMI_X = Spring(K_([(0, 3500), (60.0, 3500), (62.0, 3500), (68.0, 3200), (83.0, 2800), (119.5, 2780), (121.0, 2250),
                    (125.0, 1660), (150.0, 1660), (153.0, 830), (185, 830)]), f=1.2, z=0.8)
TITO_X = Spring(K_([(0, 330), (88.0, 330), (114.0, 330), (118.5, 1120), (137.2, 1120), (137.6, 1120), (150, 1120), (153, 330), (185, 330)]), f=1.6, z=0.55)
PIPA_X = Spring(K_([(0, 1520), (100.0, 1520), (100.8, 1300), (104.0, 1300), (106.0, 1560), (114.0, 1560), (118.5, 1430),
                    (137.2, 1430), (137.6, 1430), (150, 1430), (153, 1560), (185, 1560)]), f=1.8, z=0.5)
MAMA_X = Spring(K_([(0, -300), (106.5, -300), (110.0, 770), (113.5, 770), (114.0, 770), (119.0, 1300), (137.2, 1300),
                    (137.6, 1300), (150, 1300), (153, 1010), (185, 1010)]), f=1.6, z=0.6)
# saltos: objetivo vertical (negativo = arriba). Agacharse antes = anticipación.
def coco_jump_target(t):
    y = 0.0
    for (t0, h) in ((12.6, 110), (49.4, 110), (71.0, 70), (73.0, 70), (138.0, 0), (152.5, 120), (176.0, 140), (179.0, 140), (182.0, 140)):
        if t0 - 0.25 < t < t0: y = 25           # se agacha
        elif t0 < t < t0 + 0.28: y = -h         # salta
    return y
def surprise_target(t, dt=0.0):
    t0 = 137.5 + dt
    if t0 - 0.35 < t < t0: return 30
    if t0 < t < t0 + 0.32: return -190
    for t1 in (176.0, 179.0, 182.0):
        if t1 - 0.25 + dt < t < t1 + dt: return 20
        if t1 + dt < t < t1 + 0.28 + dt: return -110
    return 0
COCO_Y = Spring(coco_jump_target, f=3.0, z=0.35)
TITO_Y = Spring(lambda t: surprise_target(t, 0.0), f=2.6, z=0.35)
PIPA_Y = Spring(lambda t: surprise_target(t, 0.05), f=2.6, z=0.35)
MAMA_Y = Spring(lambda t: surprise_target(t, 0.1), f=2.6, z=0.35)
LOLA_Y = Spring(lambda t: surprise_target(t, -0.05), f=2.6, z=0.35)
PIPA_NECK = Spring(K_([(0, 300), (100.4, 300), (101.0, 520), (104.0, 520), (105.0, 300), (106.5, 300), (107.0, 470), (113.5, 470),
                       (114.0, 300), (118.5, 300), (119.5, 70), (137.3, 70), (137.6, 320), (185, 320)]), f=2.0, z=0.45)
SHELL = Spring(K_([(0, 0), (138.0, 0), (138.4, 1), (142.0, 1), (145.5, 0), (185, 0)]), f=1.6, z=0.6)
BALLOONS = [Spring(K_([(0, 0), (t0, 0), (t0 + 0.9, 1)]), f=2.0, z=0.3) for t0 in (93.6, 95.0, 96.4)]

def lean(sp, t, k=0.00022, lim=0.16): return max(-lim, min(lim, sp.vel(t) * k))
def squash(spy, t): return max(0.82, min(1.18, 1 - spy.acc(t) * 0.00012))

# ---------------- escenario ----------------
def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc('#7FD3F7')[:3]); g.add_color_stop_rgb(1, *hexc('#D9F3FF')[:3])
    c.set_source(g); c.paint()
    for k, (col, base, amp) in enumerate((('#A5D6A7', 640, 70), ('#81C784', 720, 50))):
        c.move_to(0, H)
        for x in range(0, WW + 40, 40):
            c.line_to(x, base - amp * math.sin(x / (380 + 90 * k) + k) - 30 * math.sin(x / 150 + 2 * k))
        c.line_to(WW, H); c.close_path(); c.set_source_rgba(*hexc(col)); c.fill()
    c.rectangle(0, GROUND - 30, WW, H); c.set_source_rgba(*hexc('#7CB342')); c.fill()
    c.move_to(0, GROUND - 30); c.line_to(WW, GROUND - 30); c.set_source_rgba(*hexc('#558B2F')); c.set_line_width(6); c.stroke()
    # camino de tierra (segunda mitad)
    c.move_to(1700, H); c.curve_to(2200, GROUND - 10, 2800, GROUND + 40, WW, GROUND - 10); c.line_to(WW, H); c.close_path()
    c.set_source_rgba(*hexc('#D7B98E')); c.fill()
    for k in range(60):   # matitas y florcitas
        x = (k * 173) % WW; y = GROUND + 20 + (k * 47) % 140
        for d in (-1, 0, 1):
            c.move_to(x, y); c.line_to(x + 12 * d, y - 26); c.set_source_rgba(*hexc('#33691E')); c.set_line_width(5); c.stroke()
        if k % 3 == 0:
            ellipse(c, x + 18, y - 14, 9, 9); fill(c, hexc(('#FF80AB', '#FFF176', '#B39DDB')[k % 3 // 1 % 3]), OUT, 3)
    return s
BG = make_bg()

def big_tree(c, x, t, s=1.0):
    c.save(); c.translate(x, GROUND - 20); c.scale(s, s)
    c.move_to(-45, 0); c.curve_to(-35, -200, -50, -380, -20, -520); c.line_to(20, -520); c.curve_to(50, -380, 35, -200, 45, 0); c.close_path()
    fill(c, hexc('#8D5524'), OUT, 6)
    sw = 6 * math.sin(t * 0.9)
    for (cx, cy, r, col) in ((-120, -560, 140, '#388E3C'), (110, -580, 150, '#43A047'), (0, -700, 170, '#4CAF50'), (-40, -560, 120, '#66BB6A')):
        ellipse(c, cx + sw, cy, r, r * 0.85); fill(c, hexc(col), OUT, 6)
    c.restore()

def bush(c, x, y, w, t):
    for k in range(5):
        bx = x - w / 2 + w * (k + 0.5) / 5; r = w / 5 * 0.85 + 18 * (k % 2)
        ellipse(c, bx, y - r * 0.8 + 4 * math.sin(t * 1.3 + k), r, r * 0.9); fill(c, hexc('#43A047' if k % 2 else '#388E3C'), OUT, 6)

def stump(c, x, y):
    c.rectangle(x - 90, y - 120, 180, 120); fill(c, hexc('#8D5524'), OUT, 6)
    ellipse(c, x, y - 120, 90, 26); fill(c, hexc('#D7A86E'), OUT, 6)
    for r in (55, 32): ellipse(c, x, y - 120, r, r * 0.29); c.set_source_rgba(*hexc('#A1774A')); c.set_line_width(3); c.stroke()

def cake(c, x, y, s, t, lit=True, blown=None):
    """Torta de bananas con 3 velitas. y = base."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.rectangle(-95, -90, 190, 90); fill(c, hexc('#FFE082'), OUT, 6)
    c.move_to(-95, -90)
    for k in range(9): c.curve_to(-95 + 21 * k + 5, -60, -95 + 21 * k + 16, -60, -95 + 21 * (k + 1), -90)
    c.line_to(95, -100); c.line_to(-95, -100); c.close_path(); fill(c, hexc('#FFF8E1'), OUT, 5)
    for k, bx in enumerate((-55, 0, 55)):
        K.banana(c, bx, -40, 0.55, 0.3 * (k - 1))
    for k, cx in enumerate((-45, 0, 45)):
        c.rectangle(cx - 9, -160, 18, 62); fill(c, hexc(('#F48FB1', '#81D4FA', '#C5E1A5')[k]), OUT, 4)
        on = lit and (blown is None or t < blown + 0.15 * k)
        if on:
            fl = 1 + 0.12 * math.sin(t * 17 + k)
            c.save(); c.translate(cx, -172); c.scale(1, fl)
            c.move_to(0, -26); c.curve_to(14, -10, 10, 8, 0, 8); c.curve_to(-10, 8, -14, -10, 0, -26); c.close_path()
            fill(c, hexc('#FFB300'), hexc('#E65100'), 3); c.restore()
        elif blown is not None and t < blown + 2.5:   # humito
            q = (t - blown - 0.15 * k) / 2.0
            if 0 < q < 1:
                c.move_to(cx, -170 - 60 * q); c.curve_to(cx + 15, -190 - 60 * q, cx - 15, -205 - 60 * q, cx, -225 - 60 * q)
                c.set_source_rgba(0.6, 0.6, 0.6, 1 - q); c.set_line_width(5); c.stroke()
    c.restore()

BAL_COLS = ['#E53935', '#FFD600', '#1E88E5', '#8E24AA', '#43A047']
def balloon(c, x, y, s, col, t, ph=0.0, string_to=None):
    if s <= 0.02: return
    bx = x + 8 * math.sin(t * 1.3 + ph); by = y + 6 * math.sin(t * 1.7 + ph)
    if string_to:
        c.move_to(bx, by + 70 * s); c.curve_to(bx + 10, by + 150, string_to[0] - 10, string_to[1] - 80, *string_to)
        c.set_source_rgba(*OUT); c.set_line_width(3); c.stroke()
    ellipse(c, bx, by, 58 * s, 70 * s); fill(c, hexc(col), OUT, 5)
    c.move_to(bx - 8 * s, by + 70 * s); c.line_to(bx + 8 * s, by + 70 * s); c.line_to(bx, by + 82 * s); c.close_path(); fill(c, hexc(col), OUT, 3)
    ellipse(c, bx - 20 * s, by - 28 * s, 12 * s, 18 * s); c.set_source_rgba(1, 1, 1, 0.55); c.fill()

GARLAND = [(260, 330), (1700, 300)]
def garland(c, t, n_show):
    (x0, y0), (x1, y1) = GARLAND
    pts = lambda u: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 130 * math.sin(math.pi * u))
    u_end = n_show
    if u_end <= 0: return
    c.move_to(*pts(0))
    for k in range(1, 41):
        u = k / 40 * u_end; c.line_to(*pts(u))
    c.set_source_rgba(*OUT); c.set_line_width(5); c.stroke()
    N = 14
    for k in range(N):
        u = (k + 0.5) / N
        if u > u_end: break
        px, py = pts(u); sw = 0.08 * math.sin(t * 2 + k)
        c.save(); c.translate(px, py); c.rotate(sw)
        c.move_to(-34, 0); c.line_to(34, 0); c.line_to(0, 70); c.close_path(); fill(c, hexc(BAL_COLS[k % 5]), OUT, 4)
        c.restore()

def confetti(c, t, t0, n=70):
    if t < t0: return
    for k in range(n):
        q = t - t0 - (k % 7) * 0.05
        if q < 0: continue
        x = (k * 263) % W + 60 * math.sin(q * 2 + k); y = -40 + ((80 + (k * 37) % 120) * q + (k * 53) % 300) % (H + 80)
        c.save(); c.translate(x, y); c.rotate(q * 3 + k)
        c.rectangle(-9, -5, 18, 10); c.set_source_rgba(*hexc(BAL_COLS[k % 5])); c.fill(); c.restore()

# ---------------- personajes ----------------
def tomi_mood(t):
    if 137.6 < t < 146.0: return 'o'
    return 'smile'

def draw_world(c, t):
    c.set_source_surface(BG, 0, 0); c.paint()
    for (x0, y0, s, sp) in ((150, 140, 0.9, 9), (900, 90, 0.7, 6), (2300, 150, 0.9, 8), (3200, 100, 0.8, 7)):
        cloud(c, (x0 + sp * t) % (WW + 300) - 200, y0, s)
    big_tree(c, BAL_TREE, t, 0.95); big_tree(c, 1760, t, 1.05)
    palm(c, 2300, GROUND - 20, 420, 1, t); palm(c, 3550, GROUND - 20, 460, -1, t); big_tree(c, 3050, t, 0.85)
    garland(c, t, ss(106.0, 113.5, t))
    # globos atados al árbol (los que ya infló Tito)
    tie = (BAL_TREE + 60, GROUND - 260)
    for k, sp in enumerate(BALLOONS):
        s = sp(t)
        if k == 2 and 97.5 < t < 104.5:   # el que se escapa
            continue
        if k == 2 and t >= 104.5:          # vuelve atado
            balloon(c, tie[0] + 60, tie[1] - 260, 1.0, BAL_COLS[k], t, k, string_to=tie); continue
        if t < 93.6 + 1.3 * k + 1.0:       # todavía en la trompa
            continue
        balloon(c, tie[0] - 40 + 70 * k, tie[1] - 230 - 40 * (k % 2), min(1.2, s), BAL_COLS[k], t, k, string_to=tie)
    for k, col in enumerate(('#FFD600', '#E53935')):  # globos de la fiesta (aparecen con la guirnalda)
        s = ss(110 + k, 111 + k, t)
        balloon(c, 1640 + 80 * k, GROUND - 520 - 30 * k, s, col, t, 3 + k, string_to=(1700, GROUND - 330))
    if t > 137.55: bush(c, BUSH[0], BUSH[1] + 10, 520, t)   # ¡salen de atrás del arbusto!
    stump(c, *STUMP)
    if t > 113.5:
        cake(c, STUMP[0], STUMP[1] - 125, 0.9, t, blown=164.0)

def draw_chars(c, t):
    party = t > 174.0
    # ---- Tito ----
    tx = TITO_X(t); ty = GROUND + TITO_Y(t)
    reach = None
    if 92.8 < t < 97.6: reach = 260
    tip = K.put(c, K.tito, tx, ty, 0.62, rot=lean(TITO_X, t), sq=squash(TITO_Y, t), t=t,
                look=(1, -0.4) if 97 < t < 104 else (1, 0), reach=reach, walk=t * 7 if abs(TITO_X.vel(t)) > 40 else 0,
                lid=0.0)
    # globo que se infla en la punta de la trompa
    for k, sp in enumerate(BALLOONS):
        t0 = 93.6 + 1.4 * k
        if t0 - 0.2 < t < t0 + 1.0 and reach:
            s = max(0.05, sp(t))
            balloon(c, tx + 0.62 * tip[0] + 50 * s, ty + 0.62 * tip[1] - 60 * s, s, BAL_COLS[k], t, k)
    # ---- Pipa ----
    px = PIPA_X(t); py = GROUND + PIPA_Y(t)
    neck = PIPA_NECK(t)
    look_p = (-1, 0)
    if 98 < t < 104: look_p = (-1, -0.8)
    if 113.5 < t < 118: look_p = (1, -0.3)
    hx, hy = K.put(c, K.pipa, px, py, 0.6, flip=True, rot=lean(PIPA_X, t), sq=squash(PIPA_Y, t), t=t, neck=neck,
                   look=look_p, walk=t * 7 if abs(PIPA_X.vel(t)) > 40 else 0)
    # el globo que se escapa: sube en zigzag y Pipa lo agarra con la boca
    if 97.5 < t < 104.5:
        hpx, hpy = px - 0.6 * hx, py + 0.6 * hy + 60
        if t < 101.0:
            q = (t - 97.5) / 3.5
            bx = kf(t, [(97.5, tx + 0.62 * 290), (101.0, hpx)]) + 70 * math.sin(q * 9)
            by = kf(t, [(97.5, ty - 120), (101.0, hpy - 60)])
            balloon(c, bx, by, 1.0, BAL_COLS[2], t, 2)
            c.move_to(bx, by + 70); c.curve_to(bx + 20, by + 120, bx - 20, by + 150, bx + 5 * math.sin(t * 8), by + 190)
            c.set_source_rgba(*OUT); c.set_line_width(3); c.stroke()
        else:
            balloon(c, hpx - 10, hpy - 210, 1.0, BAL_COLS[2], t, 2, string_to=(hpx, hpy - 20))
    # ---- Mamá Coco (trae la torta) ----
    mx = MAMA_X(t); my = GROUND + MAMA_Y(t)
    carrying = 106.5 < t < 113.5
    ar, al = (math.radians(-62), math.radians(-118)) if carrying else (math.radians(70 + 5 * math.sin(t * 2)), math.radians(110 - 5 * math.sin(t * 2)))
    if party or 151 < t < 155: ar, al = math.radians(-55 + 20 * math.sin(t * 8)), math.radians(-125 - 20 * math.sin(t * 8))
    K.put(c, K.mama, mx, my, 0.74, rot=lean(MAMA_X, t), sq=squash(MAMA_Y, t), t=t, arm_r=ar, arm_l=al,
          look=(1, 0) if t < 119 else (1, -0.1), walk=t * 8 if abs(MAMA_X.vel(t)) > 40 else 0)
    if carrying:
        cake(c, mx, my - 0.74 * 470, 0.75, t)
    # ---- Lola ----
    if t < 114:
        lx = 900 + 220 * math.sin(t * 0.35); ly = 330 + 20 * math.sin(t * 3)
    elif t < 119:
        lx = kf(t, [(114, 900 + 220 * math.sin(114 * 0.35)), (119, 1250)]); ly = kf(t, [(114, 330), (119, GROUND - 170)])
    elif t < 150:
        lx, ly = 1250, GROUND - 170 + (LOLA_Y(t) * 1.4 if t > 137 else 0)
    else:
        lx = kf(t, [(150, 1250), (155, 780)]) + 30 * math.sin(t * 2); ly = kf(t, [(150, GROUND - 170), (155, 400)]) + 15 * math.sin(t * 3)
    hide_lola = 119.5 < t < 137.4
    if not hide_lola:
        K.put(c, K.lola, lx, ly, 0.5, t=t, flap=20, look=(0.6, 0.3))
    # ---- Coco ----
    cx = COCO_X(t); cy = GROUND + COCO_Y(t)
    mood, look = 'smile', (1, 0)
    ar, al = math.radians(65 + 6 * math.sin(t * 2)), math.radians(115 - 6 * math.sin(t * 2))
    vx = COCO_X.vel(t)
    flip = False
    if vx < -60 or (59 < t < 150 and not 46 < t < 52): flip = True   # mira a la izquierda (camina con Tomi hacia el claro)
    if 13.5 < t < 17.0: ar, al = math.radians(-55 + 20 * math.sin(t * 9)), math.radians(-125 - 20 * math.sin(t * 9))
    if 42.0 < t < 45.5: mood = 'o'
    if 46.5 < t < 49.0: ar = math.radians(-100)   # saludo de "voy yo"
    if 79.5 < t < 83.0: mood = 'closed'            # se hace el distraído
    if 125.5 < t < 137.0:
        mood = 'smile'; ar, al = math.radians(-20), math.radians(200)
    if party or 151 < t < 155: ar, al = math.radians(-58 + 25 * math.sin(t * 9)), math.radians(-122 - 25 * math.sin(t * 9))
    walking = abs(vx) > 40 and abs(COCO_Y(t)) < 5
    K.put(c, K.coco, cx, cy, 0.62, flip=flip, rot=lean(COCO_X, t) * (-1 if flip else 1), sq=squash(COCO_Y, t),
          t=t, mood=mood, look=look, arm_r=ar, arm_l=al, walk=t * 9 if walking else 0)
    if 79.5 < t < 83.0:   # silbido
        for k in range(2):
            ph = (t * 0.8 + k / 2) % 1
            music_note(c, cx - 60 - 40 * ph, cy - 330 - 80 * ph, math.sin(math.pi * ph), ['#1E88E5', '#E91E63'][k])
    # ---- Tomi ----
    tmx = TOMI_X(t)
    vt = TOMI_X.vel(t)
    K.put(c, K.tomi, tmx, GROUND, 0.6, flip=True, t=t, look=(1, 0) if t < 150 else (1, -0.2),
          walk=t * 4 if abs(vt) > 15 else 0, hide=SHELL(t), lid=1.0 if 129.5 < t < 135.0 else 0.0, mood=tomi_mood(t))
    return dict(coco=(cx, cy), tomi=tmx, tito=(tx, ty), pipa=(px - 0.6 * hx, py + 0.6 * hy), mama=(mx, my), lola=(lx, ly))

def front(c, t, P):
    if t <= 137.55: bush(c, BUSH[0], BUSH[1] + 10, 520, t)
    if t > 137.5: confetti(c, t, 137.6, 60)
    if t > 173.5: confetti(c, t, 173.6, 90)
    if 156.0 < t < 175.0:   # Lola canta
        lx, ly = P['lola']
        for k in range(3):
            ph = (t * 0.7 + k / 3) % 1
            music_note(c, lx + 40 + 70 * ph, ly - 90 - 150 * ph, math.sin(math.pi * ph), ['#E91E63', '#1E88E5', '#FFD600'][k])
    if 146.0 < t < 150.0:
        q = (t - 146) / 4; heart(c, P['tomi'] - 20, GROUND - 320 - 90 * q, 1.2, math.sin(math.pi * q))
    if 163.5 < t < 168.0:
        for k in range(3):
            q = ((t - 163.5) / 4.5 + k / 3) % 1
            heart(c, P['tomi'] - 60 + 60 * k, GROUND - 300 - 120 * q, 0.9, math.sin(math.pi * q))
    # globitos de diálogo (texto corto)
    cx, cy = P['coco']; tm = P['tomi']; tx, ty = P['tito']; pxh, pyh = P['pipa']; lx, ly = P['lola']
    B = [(13.5, 3.5, cx, cy - 340, '¡Hoy cumple Tomi!', 46), (18.0, 3.5, lx, ly - 110, '¡Fiesta sorpresa!', 46),
         (23.0, 4.0, pxh, pyh - 60, '¡Shh! Que no se entere', 42), (28.5, 3.5, tx + 40, ty - 400, '¡Yo inflo globos!', 44),
         (33.0, 4.0, pxh, pyh - 60, '¡Yo llego bien alto!', 42), (38.0, 3.0, lx, ly - 110, '¡Yo canto!', 46),
         (42.0, 3.5, cx, cy - 340, '¿Y quién va con Tomi?', 44), (46.5, 3.0, cx, cy - 340, '¡Voy yo!', 52),
         (59.0, 3.5, cx, cy - 340, '¡Hola, Tomi!', 48), (64.0, 3.5, tm, GROUND - 260, 'Despacito, ¿eh?', 44),
         (74.5, 3.5, tm, GROUND - 260, '¿Por qué tanto apuro?', 42), (79.5, 3.0, cx, cy - 340, '¡Por nada!', 50),
         (93.5, 3.5, tx + 40, ty - 400, '¡Uno, dos, tres!', 44), (98.0, 2.5, tx + 40, ty - 400, '¡Se me escapa!', 46),
         (102.0, 4.0, pxh, pyh - 230, '¡Lo tengo!', 50), (114.0, 4.0, pxh, pyh - 60, '¡Shh! ¡Ya vienen!', 46),
         (121.0, 3.5, tm, GROUND - 260, '¿Qué es ese ruido?', 42), (125.5, 4.0, cx, cy - 340, '¡Cerrá los ojitos!', 44),
         (130.5, 3.0, tm, GROUND - 260, '¿Ya puedo?', 46), (134.5, 2.0, cx, cy - 340, '¡Ahora sí!', 50),
         (146.0, 4.0, tm, GROUND - 260, '¿Es para mí?', 46), (163.5, 4.0, tm, GROUND - 260, '¡Gracias, amigos!', 46)]
    for (t0, d, x, y, txt, sz) in B:
        bubble(c, x, y, txt, (t - t0) / d, sz)

# ---------------- cámara y títulos ----------------
CAM = [(0, 1.0, 960, 540), (50.0, 1.0, 960, 540), (54.0, 1.0, 2880, 540), (83.5, 1.0, 2880, 540), (87.0, 1.0, 960, 540),
       (92.5, 1.0, 960, 540), (93.5, 1.35, 700, 560), (97.3, 1.35, 700, 560), (98.5, 1.0, 960, 540),
       (139.0, 1.0, 960, 540), (140.5, 1.45, 1600, 640), (150.0, 1.45, 1550, 640), (151.5, 1.0, 960, 540),
       (162.5, 1.0, 960, 540), (163.5, 1.3, 800, 620), (168.0, 1.3, 800, 620), (169.5, 1.0, 960, 540)]
def camera(t):
    z = kf(t, [(a, b) for a, b, _, _ in CAM]); x = kf(t, [(a, d) for a, _, d, _ in CAM]); y = kf(t, [(a, e) for a, _, _, e in CAM])
    return z, max(W / (2 * z), min(WW - W / (2 * z), x)), max(H / (2 * z), min(H - H / (2 * z), y))

def overlay(c, t):
    if t < 5.6:
        a = 1 - ss(4.8, 5.5, t)
        c.push_group()
        word(c, '¡Sorpresa', W / 2, 230, 130 * K_back((t - 0.5) / 0.6) + 0.01, colors=['#E53935', '#FFD600', '#1E88E5', '#8E24AA'], tilt=0.05, outline=10)
        word(c, 'para Tomi!', W / 2, 370, 130 * K_back((t - 0.9) / 0.6) + 0.01, colors=['#7CCB5B', '#FF4081', '#FFD600'], start=2, tilt=0.05, outline=10)
        c.pop_group_to_source(); c.paint_with_alpha(a)
    if 137.5 < t < 141.0:
        q = t - 137.5
        word(c, '¡SORPRESA!', W / 2, 260, 170 * K_back(q / 0.35) * (1 - ss(3.0, 3.5, q)) + 0.01,
             colors=['#E53935', '#FFD600', '#1E88E5', '#8E24AA', '#43A047'], tilt=0.06, outline=12)
        for k in range(16):
            a = k * math.pi / 8 + q; r = 150 + 500 * min(1, q / 1.2)
            sparkle(c, W / 2 + r * math.cos(a), 220 + 0.6 * r * math.sin(a), 30 * (1 - min(1, q / 1.5)) + 3, BAL_COLS[k % 5])
    if t > 175.0:
        s = K_back((t - 175.0) / 0.7)
        word(c, '¡Feliz cumple,', W / 2, 160, 110 * s + 0.01, colors=['#E53935', '#FFD600', '#1E88E5'], tilt=0.04, outline=10)
        word(c, 'Tomi!', W / 2, 290, 130 * s + 0.01, colors=['#7CCB5B', '#FF4081', '#FFD600'], tilt=0.04, outline=10)
    a = max(1 - ss(0, 0.8, t), ss(DUR - 2.0, DUR, t))
    if a > 0: c.set_source_rgba(1, 1, 1, a); c.paint()

def full(c, t):
    z, cx, cy = camera(t)
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)
    draw_world(c, t); P = draw_chars(c, t); front(c, t, P)
    c.restore(); overlay(c, t)

def guion():
    """Dos partes: quién dice cada frase (para Gino) y el TEXTO PARA PEGAR en ElevenLabs, SIN nombres
    (si se pegan los nombres, Malena los lee en voz alta)."""
    out = ['GUION PARA MALENA — ¡Sorpresa para Tomi!', '',
           '1) QUIÉN HABLA (solo para que sepas; NO lo pegues en ElevenLabs):']
    for _, _, who, txt in DIALOGO: out.append(f'   {who}: {txt}')
    out += ['', '2) TEXTO PARA PEGAR EN ELEVENLABS (copiá desde acá hasta el final; deja una línea vacía entre frases):', '']
    for _, _, _, txt in DIALOGO: out += [txt, '']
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
            c.save(); full(c, t); c.restore(); surf.write_to_png(f'ep29_{t}.png')
    else:
        t0, t1 = (float(args[1]), float(args[2])) if args and args[0] == 'range' else (0, DUR)
        out = sys.stdout.buffer
        for i in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
            c.save(); full(c, i / FPS); c.restore(); surf.flush(); out.write(surf.get_data())
