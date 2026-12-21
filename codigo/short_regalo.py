"""Short — ¿Qué hay en el regalo? (vertical, sin voz, 36 s + tarjeta final). Navidad en la selva, de noche.
Abajo del arbolito (la palmera decorada del ep. 15) hay un regalo que... ¡se mueve solo! Coco se acerca de puntitas
y el regalo salta; Tito lo huele con la trompa y el regalo se escapa; Pipa mira desde arriba: ¡tiene patitas!
Lola tira del moño con el pico... ¡y sale Tomi con gorrito navideño! "¡Feliz Navidad!" Luces, abrazo y estrella.
Movimientos suaves (saltitos bajos, resortes amortiguados).
Uso: python3 short_regalo.py [short a b] | stills 0 12 | portada"""
import cairo, math, sys
import cuerpos as K
from amigos import hexc, ellipse, fill, OUT
from logos import word, sparkle
from ep02_puente_del_rio import kf, ss, K_back
from ep03_donde_esta_tomi import bubble
from ep14_bananas_papa import heart
import ep15_navidad as N
from short_kit import SW, SH, FPS, END, top_title, end_card, logo_band

STORY = 36.0
DUR = STORY + END
FLOOR = 1480
HOPS = [1.2, 2.4, 5.6, 6.2, 10.4, 11.0, 11.6, 16.0, 19.5, 20.1]          # saltitos del regalo
BOX_X = [(0, 540), (5.5, 540), (6.6, 620), (10.2, 620), (11.9, 470), (22.0, 470), (27.0, 480)]
OPEN = 26.4

def hop_y(t):
    y = 0.0
    for h in HOPS:
        if h < t < h + 0.32: y = max(y, 45 * math.sin(math.pi * (t - h) / 0.32))
    return y
def wiggle(t):
    return 0.08 * math.sin(t * 22) * max(0.0, math.sin(t * 1.7)) if t < OPEN else 0.0

def bg(c, t):
    g = cairo.LinearGradient(0, 0, 0, SH)
    g.add_color_stop_rgb(0, *hexc('#0D1B4C')[:3]); g.add_color_stop_rgb(0.6, *hexc('#283593')[:3])
    g.add_color_stop_rgb(0.61, *hexc('#2E5E2E')[:3]); g.add_color_stop_rgb(1, *hexc('#1B3D1B')[:3])
    c.set_source(g); c.paint()
    for k in range(40):
        x = (k * 263) % SW; y = 380 + (k * 157) % 700
        sparkle(c, x, y, 5 + 4 * (0.5 + 0.5 * math.sin(t * 2 + k)), '#FFF9C4')
    ellipse(c, 880, 480, 70, 70); c.set_source_rgba(*hexc('#FFF8E1')); c.fill()      # luna
    ellipse(c, 905, 465, 60, 60); c.set_source_rgba(*hexc('#0D1B4C')); c.fill()
    for (x, y, r) in ((80, 1180, 300), (1000, 1160, 320)):
        ellipse(c, x, y, r, r * 0.4); c.set_source_rgba(*hexc('#24502A')); c.fill()
    # nieve de mentira (copitos lentos)
    for k in range(30):
        x = (k * 97 + 30 * math.sin(t * 0.6 + k)) % SW; y = (k * 211 + 60 * t) % 1500 + 380
        ellipse(c, x, y, 5, 5); c.set_source_rgba(1, 1, 1, 0.7); c.fill()

def tree(c, t):
    lit = 0.6 + 0.4 * (0.5 + 0.5 * math.sin(t * 3))
    if t > OPEN: lit = 1.0
    s = 0.95
    c.save(); c.translate(540 - N.TX * s, FLOOR - 10 - N.GROUND * s); c.scale(s, s)
    N.xmas_palm(c, t, 0); N.garland(c, 100.0); N.ornaments(c, 100.0, lit)
    tx, ty = N.TOP
    N.star(c, t, (tx, ty - 70), 1.0, 0.4 + 0.6 * ss(OPEN, OPEN + 1.0, t))
    c.restore()

def gift(c, x, y, t, lid_open=0.0):
    c.save(); c.translate(x, y); c.rotate(wiggle(t))
    c.rectangle(-150, -230, 300, 230); fill(c, hexc('#E53935'), OUT, 7)
    c.rectangle(-25, -230, 50, 230); fill(c, hexc('#FFD600'), OUT, 5)
    c.restore()
    # tapa y moño (la tapa sale volando al abrir)
    lx = x + 220 * lid_open; ly = y - 240 - 360 * math.sin(math.pi * min(1, lid_open)) * 0.8 - 300 * lid_open
    c.save(); c.translate(lx, ly); c.rotate(wiggle(t) + 1.2 * lid_open)
    c.rectangle(-170, -45, 340, 55); fill(c, hexc('#C62828'), OUT, 7)
    c.rectangle(-25, -45, 50, 55); fill(c, hexc('#FFD600'), OUT, 5)
    ribbon = 1 - ss(21.5, 25.5, t)     # Lola lo desata de a poco
    if ribbon > 0:
        for side in (-1, 1):
            c.save(); c.scale(side * ribbon, ribbon)
            c.move_to(0, -45); c.curve_to(40, -130, 110, -100, 70, -45); c.close_path(); fill(c, hexc('#FFD600'), OUT, 5); c.restore()
        ellipse(c, 0, -48, 20 * ribbon + 0.1, 16 * ribbon + 0.1); fill(c, hexc('#FFB300'), OUT, 4)
    c.restore()

def feet(c, x, y, t):
    """Patitas verdes que asoman abajo del regalo (¡es Tomi!)."""
    for k, dx in enumerate((-80, 80)):
        step = 8 * math.sin(t * 9 + k * math.pi)
        ellipse(c, x + dx + step, y + 6, 34, 20); fill(c, hexc('#7CCB5B'), OUT, 5)

def frame(c, t):
    if t >= STORY:
        end_card(c, t - STORY); return
    bg(c, t); tree(c, t)
    gx = kf(t, BOX_X); gy = FLOOR + 20 - hop_y(t)
    opened = t > OPEN
    # Pipa (atrás, a la derecha) estira el cuello para mirar
    neck = 300 + 260 * ss(14.0, 15.2, t) * (1 - ss(19.0, 20.0, t))
    hx, hy = K.put(c, K.pipa, 985, FLOOR - 60, 0.62, flip=True, t=t, neck=neck,
                   look=(-1, 0.9) if 14.5 < t < 20 else (-1, 0.1))
    # Tito (derecha)
    tx = kf(t, [(0, 830), (7.0, 830), (8.0, 770), (11.0, 770), (12.0, 830)])
    reach = 140 + 20 * math.sin(t * 6) if 8.3 < t < 10.4 else None
    surprised = 10.4 < t < 12.5
    K.put(c, K.tito, tx, FLOOR + 40, 0.7, flip=True, t=t, reach=reach, look=(1, 0.5) if reach else (1, 0),
          umbrella=0.15 if surprised else 0.0, lid=0.0)
    # el regalo y lo que hay adentro
    if t > 15.0 and not opened: feet(c, gx, gy, t)
    if opened:
        rise = ss(OPEN, OPEN + 0.6, t)
        bob = 10 * math.sin(t * 5) if t > OPEN + 1 else 0
        c.save()
        if rise < 1: c.rectangle(0, 0, SW, gy - 20 + 260 * (1 - rise)); c.clip()
        K.put(c, K.tomi, gx, gy - 150 * rise - bob, 0.72, t=t, look=(1, 0), mood='smile', walk=0)
        c.restore()
        N.santa_hat(c, gx - 10, gy - 150 * rise - bob - 205, 0.9, -0.15)
    gift(c, gx, gy, t, lid_open=ss(OPEN - 0.2, OPEN + 0.8, t))
    # Coco (izquierda): se acerca de puntitas, salta para atrás
    cx = kf(t, [(0, 150), (3.0, 150), (5.4, 300), (5.8, 300), (6.6, 170), (24.0, 170), (27.5, 250)])
    jump = 40 * math.sin(math.pi * min(1, max(0, (t - 5.7) / 0.45))) if 5.7 < t < 6.15 else 0
    tip = 3.0 < t < 5.5
    mood = 'o' if 5.6 < t < 8.0 or 26.4 < t < 27.4 else 'smile'
    party = t > 27.4
    ar = math.radians(-58 + 25 * math.sin(t * 9)) if party else math.radians(65 + 6 * math.sin(t * 2))
    al = math.radians(-122 - 25 * math.sin(t * 9)) if party else math.radians(115 - 6 * math.sin(t * 2))
    K.put(c, K.coco, cx, FLOOR + 40 - jump - (12 * abs(math.sin(t * 6)) if tip else 0), 0.7, t=t, mood=mood,
          look=(1, 0.3), arm_r=ar, arm_l=al, walk=t * 6 if tip else 0)
    # Lola baja a desatar el moño
    if 20.5 < t < 26.0:
        lx = kf(t, [(20.5, 1150), (21.5, gx + 60), (26.0, gx + 60)]) + 10 * math.sin(t * 8)
        ly = kf(t, [(20.5, 500), (21.5, gy - 330), (26.0, gy - 330)])
    else:
        lx, ly = (1150, 500) if t < 20.5 else (gx + 260 + 30 * math.sin(t), gy - 560 + 20 * math.sin(t * 3))
    K.put(c, K.lola, lx, ly, 0.5, t=t, flap=20, look=(-0.6, 0.6))
    # confeti y corazones al abrir
    if opened:
        q = t - OPEN
        for k in range(60):
            a = k * 2.4; sp = 300 + (k * 37) % 300
            x = gx + math.cos(a) * sp * min(q, 1.4); y = gy - 300 + math.sin(a) * sp * 0.6 * min(q, 1.4) + 260 * max(0, q - 0.8) ** 2
            if y > FLOOR + 80: continue
            c.save(); c.translate(x, y); c.rotate(q * 4 + k)
            c.rectangle(-9, -5, 18, 10); c.set_source_rgba(*hexc(['#E53935', '#FFD600', '#43A047', '#1E88E5', '#FF80AB'][k % 5])); c.fill(); c.restore()
        if t > 30.0:
            for k in range(3):
                ph = ((t - 30.0) * 0.5 + k / 3) % 1
                heart(c, 260 + 280 * k, FLOOR - 640 - 200 * ph, 1.0, math.sin(math.pi * ph))
    # globitos (sin voz: todo con textos cortos)
    bubble(c, gx, gy - 420, '¿?', (t - 0.3) / 2.6 if t > 0.3 else 0.84, 110)
    bubble(c, cx + 30, FLOOR - 470, '¡Ay!', (t - 5.7) / 1.8, 62)
    bubble(c, tx - 40, FLOOR - 560, '¡Se escapó!', (t - 10.6) / 2.0, 50)
    bubble(c, min(820, 985 - 0.62 * hx), FLOOR - 60 + 0.62 * hy - 70, '¡Tiene patitas!', (t - 15.4) / 3.4, 46)
    bubble(c, lx, ly - 110, '¡Tiro del moño!', (t - 21.7) / 2.8, 46)
    bubble(c, gx, gy - 520, '¡Feliz Navidad!', (t - 27.0) / 4.5, 58)
    # títulos
    if t < 8.0: top_title(c, t, 0, '¿Qué hay en', 'el regalo?', first=True)
    elif t < 15.0: top_title(c, t, 8.0, '¡Se mueve', 'solo!')
    elif t < 26.4: top_title(c, t, 15.0, '¿Quién', 'será?')
    else: top_title(c, t, 26.4, '¡Feliz', 'Navidad!')
    logo_band(c)

if __name__ == '__main__':
    args = sys.argv[1:] or ['short']
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW, SH); c = cairo.Context(surf)
    if args[0] == 'stills':
        for t in map(float, args[1:]):
            c.save(); frame(c, t); c.restore(); surf.write_to_png(f'regalo_{t}.png')
    elif args[0] == 'portada':
        frame(c, 15.8); surf.write_to_png('short_regalo_portada.png')
    else:
        a0, a1 = (float(args[1]), float(args[2])) if len(args) > 2 else (0, DUR)
        out = sys.stdout.buffer
        for i in range(int(round(a0 * FPS)), int(round(a1 * FPS))):
            c.save(); frame(c, i / FPS); c.restore(); surf.flush(); out.write(surf.get_data())
