"""Episodio 32 — ¿Dónde termina el arcoíris? (168 s). Escenario 3D nuevo (blender/arroyo_arcoiris_loop.py: arroyo, puentecito,
hongos, colinas y arcoíris) con los personajes planos en 2D. Malena narra todo.
Después de la lluvia sale un arcoíris. Lola dice que donde termina hay un tesoro; Pipa ve desde arriba que termina
detrás de la colina. Salen a buscarlo: Tito lleva a Tomi en la espalda, Tito tiene miedo de cruzar el puentecito pero
los amigos lo animan. Del otro lado, el arcoíris siempre parece estar más lejos... Tomi les hace ver que el tesoro
fue la aventura que vivieron juntos.

Perspectiva: cada personaje tiene (x, y, escala) en coordenadas de la imagen; lejos = más arriba y más chiquito.
Uso:  python3 ep32_arcoiris.py [range a b] | stills 20 70 | srt 5.5 | guion      (FONDO=/tmp/arroyo)"""
import cairo, math, sys, os
import cuerpos as K
from amigos import hexc, ellipse, fill, OUT
from logos import word, sparkle
from ep02_puente_del_rio import kf, ss, K_back, music_note
from ep03_donde_esta_tomi import bubble
from ep09_semilla_magica import srt
from ep14_bananas_papa import heart
from ep31_barquito import butterfly, shadow

W, H, FPS = 1920, 1080, 30
DUR = 168.0
FONDO = os.environ.get('FONDO', '/tmp/arroyo')

# (inicio, fin, quién, texto, indicación para Malena)
DIALOGO = [
    (6.0, 11.5, 'Narradora', 'Después de la lluvia, el cielo de la selva se llenó de colores.', 'softly'),
    (12.5, 15.5, 'Coco', '¡Miren, amigos! ¡Un arcoíris!', 'excited'),
    (16.5, 21.5, 'Lola', 'Dicen que donde termina el arcoíris... ¡hay un tesoro escondido!', 'mysterious'),
    (22.5, 27.5, 'Pipa', '¡Desde acá arriba lo veo! ¡Termina detrás de aquella colina!', 'excited'),
    (28.5, 31.5, 'Coco', '¡Vamos a buscarlo!', 'cheerfully'),
    (32.5, 35.5, 'Tomi', 'Espérenme... yo camino despacito.', 'calmly'),
    (36.5, 40.0, 'Tito', '¡Subite a mi espalda, Tomi! Yo te llevo.', 'warmly'),
    (44.0, 50.0, 'Narradora', 'Y así salieron todos juntos, rumbo a la colina del arcoíris.', 'curious'),
    (62.0, 67.0, 'Narradora', 'Pero para llegar, tenían que cruzar el puentecito del arroyo.', 'softly'),
    (74.0, 77.0, 'Coco', '¡Yo paso primero!', 'cheerfully'),
    (81.0, 84.0, 'Pipa', '¡Ahora yo! ¡Es fácil!', 'happy'),
    (86.0, 90.0, 'Tito', 'Ay... ¿y si el puente se rompe? Soy muy grandote.', 'nervous'),
    (91.0, 95.5, 'Coco', '¡Vos podés, Tito! Pasá despacito, nosotros te esperamos.', 'encouraging'),
    (102.5, 106.5, 'Tito', '¡Lo logré! ¡Crucé el puente!', 'proud'),
    (109.0, 116.0, 'Narradora', 'Caminaron y caminaron... pero cada vez que se acercaban, el arcoíris parecía estar más lejos.', 'gently'),
    (117.0, 120.5, 'Pipa', '¡Sigue estando lejísimos!', 'tired'),
    (121.5, 125.0, 'Coco', 'Entonces... ¿no vamos a encontrar el tesoro?', 'sad'),
    (126.5, 132.0, 'Tomi', 'Pensemos, amigos. Hoy cruzamos el arroyo, nos ayudamos y nos animamos...', 'wise'),
    (133.0, 137.5, 'Tomi', '¿No les parece que ese es el mejor tesoro?', 'warmly'),
    (138.5, 142.5, 'Lola', '¡Sí! ¡Una aventura todos juntos!', 'joyful'),
    (146.0, 153.0, 'Narradora', 'Y esa tarde, los amigos descubrieron que el tesoro más lindo... es tenerse unos a otros.', 'warm'),
]
NARRACION = [(a, b, txt) for a, b, _, txt, _ in DIALOGO]

# ---------------- resortes suaves ----------------
class Spring:
    def __init__(self, target, f=1.2, z=0.85, sub=6):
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

BRIDGE_X = 690
def bridge(u):
    """Punto sobre el puentecito: u=0 orilla de acá, u=1 orilla de allá -> (x, y, escala)."""
    return BRIDGE_X, 645 - 175 * u - 30 * math.sin(math.pi * u), 0.30 - 0.08 * u

class Path:
    """Camino con (t, x, y, escala); x, y y escala siguen cada uno su resorte suave."""
    def __init__(self, keys, f=1.0):
        self.sx = Spring(lambda t: kf(t, [(a, x) for a, x, _, _ in keys]), f)
        self.sy = Spring(lambda t: kf(t, [(a, y) for a, _, y, _ in keys]), f)
        self.ss = Spring(lambda t: kf(t, [(a, s) for a, _, _, s in keys]), f)
    def __call__(self, t): return self.sx(t), self.sy(t), self.ss(t)
    def moving(self, t): return abs(self.sx.vel(t)) + abs(self.sy.vel(t)) > 25

def cross(t0, t1, n=6):
    return [(t0 + (t1 - t0) * k / n, *bridge(k / n)) for k in range(n + 1)]
FAR = {'coco': (1000, 482, 0.2), 'pipa': (1120, 476, 0.19), 'tito': (900, 488, 0.21)}
COCO = Path([(0, -150, 1000, 0.62), (2.0, -150, 1000, 0.62), (7.0, 560, 1000, 0.62), (50.0, 560, 1000, 0.62),
             (60.0, 640, 660, 0.30), (73.5, 640, 660, 0.30), (74.0, *bridge(0))] + cross(74.5, 79.5)[1:] +
            [(81.0, 760, 465, 0.22), (96.0, 760, 465, 0.22), (108.0, *FAR['coco']), (168, *FAR['coco'])])
PIPA = Path([(0, 1350, 1000, 0.6), (50.0, 1350, 1000, 0.6), (60.0, 790, 640, 0.28), (80.5, 790, 640, 0.28),
             (81.0, *bridge(0))] + cross(81.5, 86.0)[1:] + [(87.5, 820, 462, 0.21), (96.0, 820, 462, 0.21),
             (108.5, *FAR['pipa']), (168, *FAR['pipa'])])
TITO = Path([(0, 950, 1010, 0.62), (50.0, 950, 1010, 0.62), (61.0, 560, 665, 0.30), (96.5, 560, 665, 0.30),
             (97.0, *bridge(0))] + cross(97.5, 102.5)[1:] + [(104.0, 640, 470, 0.22), (106.5, 640, 470, 0.22),
             (109.0, *FAR['tito']), (168, *FAR['tito'])], f=0.9)
TOMI_WALK = Path([(0, 2100, 1000, 0.6), (20.0, 2100, 1000, 0.6), (30.0, 1600, 1000, 0.6), (168, 1600, 1000, 0.6)], f=0.7)

# ---------------- fondo ----------------
_cache = {}
def bg(c, t):
    f = 1 + 2 * (int(t * 15) % 120)
    if f not in _cache:
        _cache.clear(); _cache[f] = cairo.ImageSurface.create_from_png(os.path.join(FONDO, f'f_{f:04d}.png'))
    img = _cache[f]
    c.save(); c.scale(W / img.get_width(), H / img.get_height()); c.set_source_surface(img, 0, 0)
    c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()

def drops(c, t):
    """Gotitas brillantes en el pasto (acaba de llover) y algún charquito."""
    for k in range(14):
        x = (k * 397) % W; y = 760 + (k * 131) % 300
        a = 0.5 + 0.5 * math.sin(t * 2 + k)
        if t < 40: sparkle(c, x, y, 7 + 5 * a, '#E3F6FF')
    for (x, y, rx) in ((300, 1040, 110), (1500, 920, 90)):
        ellipse(c, x, y, rx, rx * 0.18); c.set_source_rgba(*hexc('#90CAF9')[:3], 0.7); c.fill()
        ellipse(c, x - rx * 0.3, y - 3, rx * 0.4, rx * 0.06); c.set_source_rgba(1, 1, 1, 0.5); c.fill()

# ---------------- personajes ----------------
def draw_chars(c, t):
    P = {}
    items = []
    # Coco
    x, y, s = COCO(t)
    def d_coco(x=x, y=y, s=s):
        mood = 'smile'; ar, al = math.radians(65 + 6 * math.sin(t * 2)), math.radians(115 - 6 * math.sin(t * 2))
        if 12.5 < t < 15.5: ar = math.radians(-60)                                   # señala el arcoíris
        if 28.5 < t < 31.5 or 102.5 < t < 106.5 or t > 140: ar, al = math.radians(-55 + 20 * math.sin(t * 8)), math.radians(-125 - 20 * math.sin(t * 8))
        if 121.5 < t < 126.5: mood = 'sad'
        shadow(c, x, y + 6, 190 * s)
        K.put(c, K.coco, x, y, s, t=t, mood=mood, look=(0.5, -0.6) if 11 < t < 28 else (1, 0), arm_r=ar, arm_l=al,
              walk=t * 8 if COCO.moving(t) else 0)
    items.append((y, d_coco)); P['coco'] = (x, y, s)
    # Pipa
    x, y, s = PIPA(t)
    def d_pipa(x=x, y=y, s=s):
        neck = 300 + 160 * ss(21.5, 23.0, t) * (1 - ss(27.5, 29.0, t)) + 140 * ss(116.0, 117.5, t) * (1 - ss(120.5, 122.0, t))
        shadow(c, x, y + 6, 180 * s)
        hx, hy = K.put(c, K.pipa, x, y, s, flip=True, t=t, neck=neck, look=(1, -0.8) if 21 < t < 28 or 116 < t < 121 else (-1, 0),
                       walk=t * 7 if PIPA.moving(t) else 0)
        P['pipa_head'] = (x - s * hx, y + s * hy)
    items.append((y, d_pipa)); P['pipa'] = (x, y, s)
    # Tito (con Tomi en la espalda desde que lo levanta)
    x, y, s = TITO(t)
    on_back = t > 39.0
    def d_tito(x=x, y=y, s=s):
        nervous = 86.0 < t < 97.0
        shadow(c, x, y + 6, 280 * s)
        wob = 0.03 * math.sin(t * 9) if nervous else 0
        K.put(c, K.tito, x, y, s, t=t, rot=wob, look=(1, 0.3) if nervous else (1, 0), lid=0.0,
              umbrella=0.1 * (0.5 + 0.5 * math.sin(t * 6)) if 102.5 < t < 106.5 else 0.0,
              walk=t * 5 if TITO.moving(t) else 0)
        if on_back:
            up = kf(t, [(37.5, 0), (39.0, 1)])
            K.put(c, K.tomi, x - 120 * s, y - (215 * up) * s, s * 0.62, t=t, look=(1, 0), mood='smile')   # en la espalda, sin tapar la cara
    items.append((y, d_tito)); P['tito'] = (x, y, s)
    # Tomi caminando (antes de subirse a Tito)
    if not on_back:
        if t < 37.5:
            x2, y2, s2 = TOMI_WALK(t)
        else:
            q = ss(37.5, 39.0, t); x2, y2, s2 = TOMI_WALK(37.5)[0] * (1 - q) + (x - 120 * s) * q, 1000 - 215 * s * q, 0.6 * (1 - q) + 0.62 * s * q
        def d_tomi(x2=x2, y2=y2, s2=s2):
            shadow(c, x2, y2 + 6, 180 * s2)
            K.put(c, K.tomi, x2, y2, s2, flip=True, t=t, look=(1, 0), mood='smile', walk=t * 4 if TOMI_WALK.moving(t) else 0)
        items.append((y2, d_tomi)); P['tomi'] = (x2, y2, s2)
    else:
        P['tomi'] = (x - 120 * s, y - 215 * s, s * 0.62)
    for _, fn in sorted(items, key=lambda it: it[0]):
        fn()
    # Lola vuela cerca del grupo
    cx, cy, cs = P['coco']
    lx = cx + 260 * cs / 0.62 + 40 * math.sin(t * 0.6); ly = cy - 520 * cs / 0.62 + 20 * math.sin(t * 2.4)
    if t < 16: lx, ly = kf(t, [(0, 2100), (14.0, 1100), (16, 1000)]), kf(t, [(0, 300), (14.0, 520), (16, 540)])
    ls = 0.5 * cs / 0.62 + 0.0
    K.put(c, K.lola, lx, ly, max(0.18, ls), t=t, flap=20, look=(-0.5, 0.3))
    P['lola'] = (lx, ly, ls)
    return P

def front(c, t, P):
    # mariposas
    for k, (x0, y0, col, col2) in enumerate(((500, 300, '#FF8A65', '#FFCC80'), (1500, 380, '#4FC3F7', '#B3E5FC'))):
        x = x0 + 200 * math.sin(t * 0.33 + k * 2) + 50 * math.sin(t * 1.2 + k); y = y0 + 50 * math.sin(t * 0.7 + k) + 20 * math.sin(t * 2.4 + k)
        butterfly(c, x, y, 0.5, t, col, col2, k)
    if 16.5 < t < 21.5:   # destellitos de "tesoro"
        for k in range(5):
            a = k * 1.25 + t * 1.5; sparkle(c, 1150 + 180 * math.cos(a), 220 + 60 * math.sin(a), 18, ['#FFD54F', '#FFF59D', '#FFB300'][k % 3])
    if 138.5 < t < 160:
        lx, ly, ls = P['lola']
        for k in range(3):
            ph = (t * 0.7 + k / 3) % 1
            music_note(c, lx + 40 + 70 * ph, ly - 80 - 150 * ph, math.sin(math.pi * ph), ['#E91E63', '#1E88E5', '#FFD600'][k])
    if 133.0 < t < 140:
        q = (t - 133) / 7
        for k, key in enumerate(('coco', 'pipa', 'tito')):
            x, y, s = P[key]; heart(c, x, y - 480 * s - 60 * q, 0.6, math.sin(math.pi * q))
    def head(key, up=1.0):
        x, y, s = P[key]; return x, y - (560 if key != 'tito' else 560) * s * up
    B = [(12.5, 3.0, 'coco', '¡Un arcoíris!', 48), (28.5, 3.0, 'coco', '¡Vamos!', 52), (74.0, 3.0, 'coco', '¡Primero yo!', 46),
         (91.0, 4.5, 'coco', '¡Vos podés!', 48), (121.5, 3.5, 'coco', '¿Y el tesoro?', 46),
         (32.5, 3.0, 'tomi', 'Despacito...', 44), (126.5, 5.5, 'tomi', 'Pensemos...', 46), (133.0, 4.5, 'tomi', '¡El mejor tesoro!', 44),
         (36.5, 3.5, 'tito', '¡Yo te llevo!', 46), (86.0, 4.0, 'tito', '¿Y si se rompe?', 44), (102.5, 4.0, 'tito', '¡Lo logré!', 50),
         (81.0, 3.0, 'pipa', '¡Es fácil!', 48), (117.0, 3.5, 'pipa', '¡Lejísimos!', 48)]
    for (t0, d, key, txt, sz) in B:
        if not (t0 - 0.2 < t < t0 + d + 0.2): continue
        x, y, s = P[key]
        top = y - 560 * s if key != 'pipa' else P.get('pipa_head', (x, y - 600 * s))[1] - 40 * s / 0.6
        bubble(c, x, top, txt, (t - t0) / d, sz * max(0.75, min(1.0, s / 0.4)))
    for (t0, d, txt, sz) in ((16.5, 5.0, '¡Hay un tesoro!', 46), (22.5, 5.0, '¡Detrás de la colina!', 42), (138.5, 4.0, '¡Todos juntos!', 48)):
        key = 'lola' if t0 != 22.5 else 'pipa'
        if not (t0 - 0.2 < t < t0 + d + 0.2): continue
        if key == 'lola':
            lx, ly, ls = P['lola']; bubble(c, lx, ly - 110 * ls / 0.5, txt, (t - t0) / d, sz)
        else:
            hx, hy = P.get('pipa_head', (1350, 500)); bubble(c, hx, hy - 50, txt, (t - t0) / d, sz)

CAM = [(0, 1.0, 960, 540), (52.0, 1.0, 960, 540), (62.0, 1.55, 700, 560), (106.0, 1.55, 760, 520),
       (108.0, 1.5, 900, 470), (112.0, 1.6, 1000, 440), (145.0, 1.6, 1000, 440), (150.0, 1.0, 960, 540)]
def camera(t):
    z = kf(t, [(a, b) for a, b, _, _ in CAM]); x = kf(t, [(a, d) for a, _, d, _ in CAM]); y = kf(t, [(a, e) for a, _, _, e in CAM])
    return z, max(W / (2 * z), min(W - W / (2 * z), x)), max(H / (2 * z), min(H - H / (2 * z), y))

def overlay(c, t):
    if t < 5.6:
        a = 1 - ss(4.8, 5.5, t)
        c.push_group()
        word(c, '¿Dónde termina', W / 2, 220, 120 * K_back((t - 0.5) / 0.6) + 0.01, colors=['#E53935', '#FB8C00', '#FDD835', '#43A047'], tilt=0.05, outline=10)
        word(c, 'el arcoíris?', W / 2, 360, 130 * K_back((t - 0.9) / 0.6) + 0.01, colors=['#1E88E5', '#3949AB', '#8E24AA', '#E53935'], tilt=0.05, outline=10)
        c.pop_group_to_source(); c.paint_with_alpha(a)
    if t > 158.5:
        s = K_back((t - 158.5) / 0.7)
        word(c, '¡El mejor tesoro', W / 2, 170, 110 * s + 0.01, colors=['#E53935', '#FB8C00', '#FDD835', '#43A047'], tilt=0.04, outline=10)
        word(c, 'son los amigos!', W / 2, 300, 110 * s + 0.01, colors=['#1E88E5', '#8E24AA', '#E91E63'], tilt=0.04, outline=10)
    a = max(1 - ss(0, 0.8, t), ss(DUR - 2.0, DUR, t))
    if a > 0: c.set_source_rgba(1, 1, 1, a); c.paint()

def full(c, t):
    z, cx, cy = camera(t)
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)
    bg(c, t); drops(c, t); P = draw_chars(c, t); front(c, t, P)
    c.restore(); overlay(c, t)

def guion():
    out = ['GUION PARA MALENA — ¿Dónde termina el arcoíris?', '',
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
            c.save(); full(c, t); c.restore(); surf.write_to_png(f'ep32_{t}.png')
    else:
        t0, t1 = (float(args[1]), float(args[2])) if args and args[0] == 'range' else (0, DUR)
        out = sys.stdout.buffer
        for i in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
            c.save(); full(c, i / FPS); c.restore(); surf.flush(); out.write(surf.get_data())
