"""Episodio 30 — ¡Tito tiene hipo! (168 s). Aventurita con diálogos (Malena hace al narrador y a cada amigo).
Tito tiene hipo y cada amigo prueba su remedio: Lola canta, Pipa le da agüita (¡y el hipo la convierte en una fuente
que moja a todos!), Coco le da un susto (pero Tito lo ve detrás del arbusto). Llega Tomi y le enseña a respirar
despacito... y el hipo se va. Final: ¡ahora el que tiene hipo es Coco!
Enseñanza: cuando algo nos pasa, calmarse y respirar ayuda.

Movimiento con resortes SUAVES (regla del canal): saltitos bajos y bien amortiguados.
Uso:  python3 ep30_hipo_tito.py [range a b] | stills 20 70 | srt 5.5 | guion"""
import cairo, math, sys
import cuerpos as K
from amigos import hexc, ellipse, fill, OUT
from logos import word, sparkle
from ep02_puente_del_rio import kf, ss, K_back, music_note
from ep03_donde_esta_tomi import bubble
from ep09_semilla_magica import cloud, srt
from ep14_bananas_papa import heart
from ep29_sorpresa_tomi import BG, big_tree, bush

W, H, FPS = 1920, 1080, 30
DUR = 168.0
GROUND = 900
POND = (1330, GROUND + 75)
BUSH_X = 300

DIALOGO = [
    (6.5, 12.0, 'Narradora', 'Una mañana tranquila en la selva, Tito jugaba con sus amigos, cuando de pronto...'),
    (13.5, 17.5, 'Tito', '¡Hip! ¡Ay, no! ¡Tengo hipo! ¡Hip!'),
    (18.5, 21.5, 'Coco', '¡Tito tiene hipo!'),
    (22.5, 26.5, 'Lola', '¡Yo sé cómo se quita! ¡Cantando!'),
    (33.5, 36.5, 'Tito', 'La, la, la... ¡hip!'),
    (37.5, 40.5, 'Lola', 'Mmm... no funcionó.'),
    (41.5, 46.0, 'Pipa', '¡Probá tomar agüita del charco, despacito!'),
    (51.5, 54.5, 'Tito', 'Glu, glu, glu... ¡hip!'),
    (56.5, 61.0, 'Narradora', '¡Y el agua salió volando como una fuente! Todos quedaron mojaditos.'),
    (62.0, 65.5, 'Pipa', '¡Ja, ja! ¡Nos mojaste a todos!'),
    (66.5, 71.0, 'Coco', '¡Ya sé! Dicen que el hipo se va con un susto.'),
    (75.5, 77.0, 'Coco', '¡Buuu!'),
    (78.0, 82.5, 'Tito', 'Ji, ji. Coco, te vi detrás del arbusto... ¡hip!'),
    (83.5, 86.5, 'Coco', '¡Uf! Tampoco funcionó.'),
    (88.0, 92.5, 'Narradora', 'Entonces llegó Tomi, despacito, como siempre.'),
    (94.0, 98.5, 'Tomi', 'Tito, cerrá los ojitos y respirá conmigo, despacito.'),
    (99.5, 104.5, 'Tomi', 'Tomamos aire... uno, dos, tres... y lo soltamos... despacito.'),
    (105.5, 110.0, 'Narradora', 'Tito respiró una vez... y otra vez... muy tranquilo.'),
    (115.5, 118.5, 'Lola', '¿Y? ¿Y? ¿Se fue?'),
    (120.0, 123.5, 'Tito', 'Se fue... ¡se me fue el hipo!'),
    (124.5, 126.5, 'Todos', '¡Bieeen!'),
    (128.0, 131.5, 'Tito', '¡Gracias, Tomi! ¡Gracias, amigos!'),
    (132.5, 138.0, 'Tomi', 'Cuando algo nos pasa, lo mejor es calmarse y respirar.'),
    (139.5, 143.0, 'Narradora', 'Y justo cuando todos se reían...'),
    (145.0, 146.5, 'Coco', '¡Hip!'),
    (148.0, 152.0, 'Todos', '¡Ja, ja, ja! ¡A respirar, Coco!'),
    (153.5, 159.5, 'Narradora', 'Y así, respirando despacito, los amigos aprendieron a calmarse.'),
]
NARRACION = [(a, b, txt) for a, b, _, txt in DIALOGO]

HIPS_TITO = [13.6, 16.6, 20.0, 25.2, 29.0, 35.6, 39.4, 54.6, 64.2, 72.5, 81.6, 86.0, 91.0, 96.5]
HIPS_COCO = [145.1, 150.2, 155.0, 160.0]
SPRAY = 54.6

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

TITO_X = Spring(K_([(0, 900), (46.0, 900), (48.5, 1160), (56.0, 1160), (57.0, 1160), (60.0, 900), (168, 900)]), f=1.2, z=0.8)
TITO_Y = Spring(hops(HIPS_TITO + [124.6, 126.0], 40), f=2.6, z=0.7)
COCO_X = Spring(K_([(0, 620), (71.0, 620), (72.5, BUSH_X), (75.2, BUSH_X), (76.0, 600), (88.0, 600),
                    (124.0, 600), (168, 600)]), f=1.5, z=0.75)
COCO_Y = Spring(hops([75.4, 124.6, 126.0] + HIPS_COCO, 45), f=2.6, z=0.7)
TOMI_X = Spring(K_([(0, 2150), (87.5, 2150), (93.0, 1190), (168, 1190)]), f=1.0, z=0.9)
PIPA_Y = Spring(hops([124.7, 126.1], 35), f=2.6, z=0.7)
PIPA_NECK = Spring(K_([(0, 300), (110.0, 300), (111.5, 230), (118.0, 230), (119.5, 300), (168, 300)]), f=1.5, z=0.8)

def hip_amount(t, times):
    """0→1→0 en cada hipo (para orejas, textito y sonido)."""
    a = 0.0
    for t0 in times:
        if t0 - 0.02 < t < t0 + 0.6: a = max(a, math.sin(math.pi * min(1, (t - t0 + 0.02) / 0.6)))
    return a

# ---------------- escenario ----------------
def pond(c, t):
    x, y = POND
    ellipse(c, x, y, 230, 52); fill(c, hexc('#4FC3F7'), OUT, 6)
    ellipse(c, x - 40, y - 8, 150, 26); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
    for k in range(3):   # ondas
        q = (t * 0.5 + k / 3) % 1
        ellipse(c, x + 60 - 120 * k, y + 8, 30 + 60 * q, (30 + 60 * q) * 0.22)
        c.set_source_rgba(1, 1, 1, 0.5 * (1 - q)); c.set_line_width(3); c.stroke()
    for k, (dx, h) in enumerate(((-250, 80), (-225, 110), (240, 95), (262, 70))):   # juncos
        c.move_to(x + dx, y + 10); c.curve_to(x + dx + 5, y - h / 2, x + dx - 5, y - h, x + dx + 3 * math.sin(t + k), y - h)
        c.set_source_rgba(*hexc('#33691E')); c.set_line_width(7); c.stroke()

def draw_world(c, t):
    c.set_source_surface(BG, 0, 0); c.paint()
    for (x0, y0, s, sp) in ((150, 140, 0.9, 9), (900, 90, 0.7, 6), (1500, 170, 0.8, 7)):
        cloud(c, (x0 + sp * t) % (W + 300) - 200, y0, s)
    big_tree(c, 160, t, 0.95); big_tree(c, 1770, t, 1.05)
    pond(c, t)

def spray(c, t, tip):
    """Fuente de agua que sale de la trompa con el hipo, y gotitas que caen sobre todos."""
    q = t - SPRAY
    if not (0 < q < 6.0): return
    x0, y0 = tip
    for k in range(40):
        a = -math.pi / 2 + (k / 39 - 0.5) * 2.4
        sp = 900 + 180 * ((k * 37) % 7) / 7
        tt = q - (k % 5) * 0.04
        if tt <= 0: continue
        x = x0 + math.cos(a) * sp * tt * 0.9; y = y0 + math.sin(a) * sp * tt + 700 * tt * tt
        if y > GROUND + 40: continue
        ellipse(c, x, y, 11, 15); c.set_source_rgba(*hexc('#4FC3F7')[:3], max(0, 1 - q / 6)); c.fill()

def drips(c, x, y, t, t0):
    """Gotitas cayendo de un amigo mojado."""
    if not (t0 < t < t0 + 9): return
    a = 1 - ss(t0 + 7, t0 + 9, t)
    for k in range(4):
        q = ((t - t0) * 0.8 + k / 4) % 1
        ellipse(c, x - 50 + 33 * k, y + 120 * q, 7, 10); c.set_source_rgba(*hexc('#4FC3F7')[:3], a * (1 - q)); c.fill()

def hip_text(c, x, y, a):
    if a <= 0.02: return
    c.save(); c.translate(x, y - 40 * a); c.scale(0.6 + 0.4 * a, 0.6 + 0.4 * a)
    word(c, '¡hip!', 0, 0, 64, colors=['#E91E63', '#1E88E5', '#FFD600'], tilt=0.08, outline=7)
    c.restore()

def draw_chars(c, t):
    P = {}
    # ---- Tito ----
    tx = TITO_X(t); ty = GROUND + TITO_Y(t)
    hipT = hip_amount(t, HIPS_TITO)
    breathing = 98.5 < t < 112.0
    sq = 1.0 + (0.035 * math.sin((t - 98.5) * 2 * math.pi / 4.5) if breathing else 0) - 0.04 * hipT
    reach = 230 if 49.0 < t < 55.5 else None
    lid_t = 1.0 if breathing else (1.0 if 126.5 < t < 128 else 0.0)
    look_t = (1, 0.4) if reach else ((-1, 0) if 74 < t < 84 else (0.4, 0))
    tip = K.put(c, K.tito, tx, ty, 0.64, sq=sq, t=t, look=look_t, reach=reach, umbrella=0.2 * hipT, lid=lid_t,
                walk=t * 6 if abs(TITO_X.vel(t)) > 30 else 0)
    tipw = (tx + 0.64 * tip[0], ty + 0.64 * tip[1])
    P['tito'] = (tx, ty)
    # ---- Pipa ----
    px = 1640; py = GROUND + PIPA_Y(t); neck = PIPA_NECK(t)
    look_p = (-1, 0.3) if 110 < t < 119 else (-1, 0)
    hx, hy = K.put(c, K.pipa, px, py, 0.6, flip=True, t=t, neck=neck, look=look_p, lid=0.0)
    P['pipa'] = (px - 0.6 * hx, py + 0.6 * hy)
    # ---- Coco ----
    cx = COCO_X(t); cy = GROUND + COCO_Y(t)
    hipC = hip_amount(t, HIPS_COCO)
    mood = 'smile'; ar, al = math.radians(65 + 6 * math.sin(t * 2)), math.radians(115 - 6 * math.sin(t * 2))
    if 18.5 < t < 21.5: mood = 'o'
    if 75.4 < t < 77.5: ar, al = math.radians(-60), math.radians(-120)          # ¡Buuu!
    if 83.5 < t < 86.5: mood = 'sad'
    if 98.5 < t < 112: mood = 'closed'                                         # respira con ellos
    if 124.5 < t < 127.5: ar, al = math.radians(-55 + 20 * math.sin(t * 8)), math.radians(-125 - 20 * math.sin(t * 8))
    if 145.0 < t < 147.5: mood = 'o'
    if t > 148.0: mood = 'closed' if hipC < 0.2 else 'o'
    if t > 161.0: mood = 'smile'
    if 72.6 < t < 75.3: cy = GROUND + 80          # agachado detrás del arbusto: solo asoma la cabeza
    hide = 72.6 < t < 75.3
    if hide: c.save(); c.rectangle(0, 0, W, GROUND - 40); c.clip()
    if True:
        K.put(c, K.coco, cx, cy, 0.62, flip=cx > 700 and False, t=t, mood=mood, look=(1, 0), arm_r=ar, arm_l=al,
              sq=1 - 0.04 * hipC, walk=t * 8 if abs(COCO_X.vel(t)) > 40 and abs(COCO_Y(t)) < 4 else 0)
    if hide: c.restore()
    P['coco'] = (cx, cy)
    # ---- Lola ----
    if 26.5 < t < 33.5:      # canta cerca de Tito
        lx, ly = tx + 170 + 20 * math.sin(t * 2), 430 + 15 * math.sin(t * 3)
    elif 113.0 < t < 119.5:  # se acerca a mirar
        lx, ly = tx + 160, 520 + 8 * math.sin(t * 4)
    elif t > 159.0:          # se corre para no tapar el título final
        lx = kf(t, [(159, 1150 + 160 * math.sin(159 * 0.3)), (161, 1480)]); ly = kf(t, [(159, 380), (161, 500)]) + 15 * math.sin(t * 3)
    else:
        lx = 1150 + 160 * math.sin(t * 0.3); ly = 360 + 20 * math.sin(t * 2.6)
    K.put(c, K.lola, lx, ly, 0.5, t=t, flap=20, look=(-0.6, 0.3), lid=1.0 if 99 < t < 110 else 0.0)
    P['lola'] = (lx, ly)
    # ---- Tomi ----
    tmx = TOMI_X(t)
    K.put(c, K.tomi, tmx, GROUND, 0.6, flip=True, t=t, look=(1, 0), walk=t * 4 if abs(TOMI_X.vel(t)) > 15 else 0,
          lid=1.0 if 99.5 < t < 110 else 0.0, mood='smile')
    P['tomi'] = tmx
    # agua: sorbos que suben del charco a la trompa, y la fuente del hipo (sale siempre del mismo punto)
    t0x = TITO_X(SPRAY); tp = K.tito_trunk_tip(230); org = (t0x + 0.64 * tp[0], GROUND + 0.64 * tp[1])
    if 50.0 < t < 54.5:
        for k in range(4):
            q = ((t - 50.0) * 1.3 + k / 4) % 1
            ellipse(c, org[0] + 10 * math.sin(k + t * 5), POND[1] - 10 + (org[1] - POND[1] + 10) * q, 7, 9)
            c.set_source_rgba(*hexc('#4FC3F7')[:3], 0.9); c.fill()
    spray(c, t, org)
    for (x, y, d) in ((P['coco'][0], GROUND - 330, 0.0), (P['pipa'][0], P['pipa'][1] + 40, 0.3), (tx, ty - 330, 0.1)):
        drips(c, x, y, t, SPRAY + 1.0 + d)
    hip_text(c, tx + 140, ty - 400, hipT)
    hip_text(c, cx + 110, cy - 360, hipC)
    return P

def front(c, t, P):
    bush(c, BUSH_X, GROUND + 15, 360, t)
    if 26.5 < t < 33.5:   # Lola canta
        lx, ly = P['lola']
        for k in range(3):
            ph = (t * 0.7 + k / 3) % 1
            music_note(c, lx + 40 + 70 * ph, ly - 90 - 150 * ph, math.sin(math.pi * ph), ['#E91E63', '#1E88E5', '#FFD600'][k])
    if 98.5 < t < 112.0:  # aire tranquilo
        tx, ty = P['tito']
        for k in range(3):
            q = ((t - 98.5) / 4.5 + k / 3) % 1
            c.move_to(tx + 110 + 40 * q, ty - 300 - 160 * q)
            c.curve_to(tx + 150 + 40 * q, ty - 330 - 160 * q, tx + 90 + 40 * q, ty - 360 - 160 * q, tx + 130 + 40 * q, ty - 390 - 160 * q)
            c.set_source_rgba(1, 1, 1, 0.8 * math.sin(math.pi * q)); c.set_line_width(7); c.stroke()
    if 128.0 < t < 132.0:
        q = (t - 128) / 4; tx, ty = P['tito']; heart(c, tx, ty - 430 - 90 * q, 1.2, math.sin(math.pi * q))
    cx, cy = P['coco']; tx, ty = P['tito']; pxh, pyh = P['pipa']; lx, ly = P['lola']; tm = P['tomi']
    B = [(13.5, 4.0, tx - 60, ty - 420, '¡Tengo hipo!', 46), (18.5, 3.0, cx, cy - 340, '¡Tito tiene hipo!', 44),
         (22.5, 4.0, lx, ly - 110, '¡Cantando se quita!', 42), (37.5, 3.0, lx, ly - 110, 'No funcionó...', 44),
         (41.5, 4.5, pxh, pyh - 60, '¡Tomá agüita!', 46), (62.0, 3.5, pxh, pyh - 60, '¡Nos mojaste!', 46),
         (66.5, 4.5, cx, cy - 340, '¡Un susto!', 50), (75.5, 1.8, cx, cy - 340, '¡Buuu!', 56),
         (78.0, 4.5, tx - 60, ty - 420, '¡Te vi, Coco!', 46), (83.5, 3.0, cx, cy - 340, 'Tampoco...', 46),
         (94.0, 4.5, tm, GROUND - 270, 'Respirá conmigo', 44), (99.5, 5.0, tm, GROUND - 270, 'Uno, dos, tres...', 44),
         (115.5, 3.0, lx, ly - 110, '¿Se fue?', 50), (120.0, 3.5, tx - 60, ty - 420, '¡Se me fue!', 50),
         (132.5, 5.5, tm, GROUND - 270, 'Calma y respirar', 44), (148.0, 4.0, pxh, pyh - 60, '¡A respirar, Coco!', 42)]
    for (t0, d, x, y, txt, sz) in B:
        bubble(c, x, y, txt, (t - t0) / d, sz)

CAM = [(0, 1.0, 960, 540), (12.8, 1.0, 960, 540), (13.6, 1.3, 920, 620), (17.8, 1.3, 920, 620), (19.0, 1.0, 960, 540),
       (49.0, 1.0, 960, 540), (50.0, 1.25, 1150, 620), (54.2, 1.25, 1150, 620), (55.0, 1.0, 960, 540),
       (73.0, 1.0, 960, 540), (74.0, 1.3, 620, 640), (82.8, 1.3, 620, 640), (84.0, 1.0, 960, 540),
       (98.0, 1.0, 960, 540), (99.5, 1.3, 1030, 640), (118.8, 1.3, 1030, 640), (120.0, 1.0, 960, 540),
       (144.0, 1.0, 960, 540), (145.0, 1.4, 620, 640), (147.5, 1.4, 620, 640), (148.5, 1.0, 960, 540)]
def camera(t):
    z = kf(t, [(a, b) for a, b, _, _ in CAM]); x = kf(t, [(a, d) for a, _, d, _ in CAM]); y = kf(t, [(a, e) for a, _, _, e in CAM])
    return z, max(W / (2 * z), min(W - W / (2 * z), x)), max(H / (2 * z), min(H - H / (2 * z), y))

def overlay(c, t):
    if t < 5.6:
        a = 1 - ss(4.8, 5.5, t)
        c.push_group()
        word(c, '¡Tito tiene', W / 2, 230, 130 * K_back((t - 0.5) / 0.6) + 0.01, colors=['#8FB8E8', '#1E88E5', '#FFD600', '#E91E63'], tilt=0.05, outline=10)
        word(c, 'hipo!', W / 2, 380, 150 * K_back((t - 0.9) / 0.6) + 0.01, colors=['#E91E63', '#FFD600', '#43A047'], start=1, tilt=0.06, outline=10)
        c.pop_group_to_source(); c.paint_with_alpha(a)
    if t > 160.5:
        s = K_back((t - 160.5) / 0.7)
        word(c, '¡Respirá', W / 2, 170, 120 * s + 0.01, colors=['#1E88E5', '#43A047', '#FFD600'], tilt=0.04, outline=10)
        word(c, 'despacito!', W / 2, 310, 120 * s + 0.01, colors=['#E91E63', '#8FB8E8', '#FFD600'], tilt=0.04, outline=10)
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
    out = ['GUION PARA MALENA — ¡Tito tiene hipo!', '',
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
            c.save(); full(c, t); c.restore(); surf.write_to_png(f'ep30_{t}.png')
    else:
        t0, t1 = (float(args[1]), float(args[2])) if args and args[0] == 'range' else (0, DUR)
        out = sys.stdout.buffer
        for i in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
            c.save(); full(c, i / FPS); c.restore(); surf.flush(); out.write(surf.get_data())
