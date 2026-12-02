"""Prueba (6.5 s): escenario 3D de Blender (blender/claro_selva.py) + personajes planos 2D del canal encima,
con voces, música de instrumentos reales y sonido ambiente.
Uso:  python3 prueba_3d.py video <carpeta_cuadros_blender> | ffmpeg ...      (cuadros crudos BGRA 1920x1080)
      python3 prueba_3d.py stills <carpeta> 1 3
      ~/lemo-opuscar/.venv/bin/python prueba_3d.py audio <carpeta_voces> salida.wav"""
import math, sys, os
FPS, DUR, W, H = 30, 6.5, 1920, 1080
GROUND = 960
# diálogo: (inicio, archivo de voz, quién)
VOCES = [(0.5, 'coco.wav'), (3.3, 'tito.wav')]

def ss(a, b, t):
    u = max(0.0, min(1.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)

def soft(u):   # resorte suave (regla del canal)
    u = max(0.0, min(1.0, u)); return 1 - math.exp(-5 * u) * math.cos(4 * u) * (1 - u)

def video(folder, t_list=None):
    import cairo
    import cuerpos as K
    from amigos import hexc
    from ep03_donde_esta_tomi import bubble
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    cache = {}
    def bg(t):
        f = 1 + 2 * int(t * FPS / 2)               # fondo a 15 cuadros/s
        f = min(f, 195)
        if f not in cache:
            cache.clear(); cache[f] = cairo.ImageSurface.create_from_png(os.path.join(folder, f'f_{f:04d}.png'))
        return cache[f]
    def shadow(x, y, rx):
        c.save(); c.translate(x, y); c.scale(1, 0.22)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, rx); g.add_color_stop_rgba(0, 0, 0, 0, 0.28); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.arc(0, 0, rx, 0, 2 * math.pi); c.fill(); c.restore()
    def frame(t):
        img = bg(t)
        c.save(); c.scale(W / img.get_width(), H / img.get_height()); c.set_source_surface(img, 0, 0)
        c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()
        # Coco entra caminando (resorte suave) y señala la mariposa
        cx = -150 + 820 * soft((t - 0.0) / 1.6)
        moving = t < 1.4
        point = t > 0.6
        ar = math.radians(-70 + 6 * math.sin(t * 3)) if point else math.radians(65)
        al = math.radians(115 - 6 * math.sin(t * 2))
        bob = 6 * abs(math.sin(t * 7)) if moving else 0
        shadow(cx, GROUND + 6, 120)
        K.put(c, K.coco, cx, GROUND - bob, 0.7, t=t, mood='o' if 0.6 < t < 2.4 else 'smile', arm_r=ar, arm_l=al,
              look=(0.6, -0.6) if point else (1, 0), walk=t * 9 if moving else 0)
        # Tito junto al charco: se da vuelta, mira arriba y mueve las orejas contento
        tx = 1420
        shadow(tx, GROUND + 6, 190)
        happy = ss(3.2, 3.6, t) * (1 - ss(5.6, 6.2, t))
        K.put(c, K.tito, tx, GROUND, 0.72, flip=True, t=t, look=(1, -0.7) if t > 2.6 else (1, 0),
              umbrella=0.15 * happy * (0.5 + 0.5 * math.sin(t * 8)), lid=0.0)
        bubble(c, cx + 40, GROUND - 440, '¡Una mariposa!', (t - 0.5) / 2.4, 50)
        bubble(c, tx - 40, GROUND - 470, '¡Qué linda!', (t - 3.3) / 2.2, 52)
        a = max(1 - ss(0, 0.35, t), ss(DUR - 0.5, DUR, t))
        if a > 0: c.set_source_rgba(1, 1, 1, a); c.paint()
    if t_list:
        for t in t_list:
            c.save(); frame(t); c.restore(); surf.write_to_png(f'prueba3d_{t}.png')
        return
    out = sys.stdout.buffer
    for i in range(int(DUR * FPS)):
        c.save(); frame(i / FPS); c.restore(); surf.flush(); out.write(surf.get_data())

def audio(vdir, out):
    """Música (marimba + kalimba + pizzicato reales) + ambiente (pájaros y agua, CC0) + voces + efectos."""
    LIB = os.path.expanduser('~/lemo-opuscar'); sys.path.insert(0, LIB)
    import numpy as np, soundfile as sf, soxr, subprocess
    from core.audio import sampler as S
    from core.audio.sfx import SR, add, limit, step
    N = int(DUR * SR); buf = np.zeros((N, 2), np.float32)
    def load(p, sr_from=None):
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    SFX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sfx')
    birds = load(os.path.join(SFX, '463903.mp3'))[int(12 * SR): int(12 * SR) + N] * 0.35
    water = load(os.path.join(SFX, '433589.mp3'))[int(5 * SR): int(5 * SR) + N] * 0.10
    water[:, 0] *= 0.6   # el charco está a la derecha
    flap = load(os.path.join(SFX, '498180.mp3'))[: int(0.8 * SR)] * 0.25
    buf += birds + water
    add(buf, flap[:, 0], 1.2, 0.8, -0.3); add(buf, flap[:, 0], 2.9, 0.6, 0.2)
    for k in range(5): add(buf, step(0.18), 0.15 + 0.28 * k, 1.0, -0.6)
    mel = ['E5', 'G5', 'C6', 'G5', 'A5', 'G5', 'E5', 'D5', 'E5', 'G5', 'A5', 'C6', 'G5', 'E5', 'D5', 'C5']
    score = [(0.3 + 0.38 * k, 'marimba', p, 0.35, 0.42, -0.15) for k, p in enumerate(mel)]
    score += [(0.3 + 0.76 * k, 'violins_pizz', ['C3', 'G3', 'A3', 'G3', 'F3', 'G3', 'C3', 'G3'][k], 0.3, 0.32, 0.2) for k in range(8)]
    score += [(3.3 + 0.12 * k, 'glockenspiel', p, 1.5, 0.3, 0.3) for k, p in enumerate(['C6', 'E6', 'G6'])]
    mus = S.room(S.render(score, dur=DUR), size=0.3, mix=0.15) * 0.45
    buf += mus[:N]
    for t0, f in VOCES:
        v, sr = sf.read(os.path.join(vdir, f))
        if v.ndim > 1: v = v.mean(axis=1)
        v = soxr.resample(v, sr, SR).astype(np.float32)
        add(buf, v, t0, 1.6, -0.2 if 'coco' in f else 0.25)
    fade = np.ones(N, np.float32); fade[:int(0.3 * SR)] = np.linspace(0, 1, int(0.3 * SR)); fade[-int(0.5 * SR):] = np.linspace(1, 0, int(0.5 * SR))
    buf *= fade[:, None]
    for ch in range(2): buf[:, ch] = limit(buf[:, ch])
    sf.write(out, buf, SR)
    print(S.credits(['marimba', 'violins_pizz', 'glockenspiel']))

if __name__ == '__main__':
    if sys.argv[1] == 'audio': audio(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'stills': video(sys.argv[2], [float(x) for x in sys.argv[3:]])
    else: video(sys.argv[2])
