"""Episodio 30 — miniatura y short vertical.
Uso: python3 ep29_extras.py miniatura | short [a b] | stills 0 20 | audio [voz.mp3]
El audio del short es la música del episodio en los mismos tramos (+ la voz de Malena si se pasa)."""
import cairo, sys
import ep30_hipo_tito as E
from logos import word
from short_montage import montage, cli

def draw(c, t): E.full(c, t)

# (inicio en el short, inicio en el episodio, x de cámara)
# tramos elegidos para que ninguna frase de Malena quede cortada
SEGS = [(0.0, 13.3, 900), (4.0, 22.5, 1000), (7.0, 41.5, 1250), (10.4, 51.5, 1150), (15.1, 66.5, 620),
        (18.7, 75.2, 620), (26.5, 115.5, 1000), (34.5, 144.8, 600)]
TT = [(0, '¡Tito tiene', 'hipo!'), (4.0, '¿Cómo', 'se quita?'), (7.0, '¡Agüita!', None), (10.4, '¡Hip!', '¡Una fuente!'),
      (15.1, '¡Un susto!', None), (18.7, '¡Buuu!', None), (26.5, '¿Se fue', 'el hipo?'), (34.5, '¿Y ahora?', '¡Coco!')]
STORY = 41.7
frame, DUR = montage(draw, SEGS, TT, STORY, ('#81D4FA', '#C5E1A5'))

def audio(voz=None, out='ep30_short_audio.wav'):
    import numpy as np, subprocess
    SR = 48000
    def load(p):
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    # con voz: se usa el audio del episodio ya narrado (mismos tramos, +5.5 s de la intro)
    off = 0.0
    if voz:
        mus = load(voz); off = 5.5
    else:
        mus = load('ep30_musica.wav')
    endm = load('ep21_short_musica.wav')
    total = int(DUR * SR); bed = np.zeros((total, 2), np.float32); xf = int(0.25 * SR)
    for k, (s0, e0, _) in enumerate(SEGS):
        s1 = SEGS[k + 1][0] if k + 1 < len(SEGS) else STORY
        a, n = int(s0 * SR), int((s1 - s0) * SR) + xf
        piece = mus[int((e0 + off) * SR): int((e0 + off) * SR) + n].copy()
        if len(piece) < n: piece = np.pad(piece, ((0, n - len(piece)), (0, 0)))
        ramp = np.linspace(0, 1, xf)[:, None]
        if k > 0: piece[:xf] *= ramp
        piece[-xf:] *= ramp[::-1]
        end = min(total, a + n); bed[a:end] += piece[:end - a]
    tail = endm[int(38.5 * SR): int(38.5 * SR) + total - int(STORY * SR)]
    bed[int(STORY * SR): int(STORY * SR) + len(tail)] += tail
    mix = bed / max(1e-6, np.abs(bed).max()) * 0.9
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                    '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ar', str(SR), out], input=mix.astype(np.float32).tobytes(), check=True)

def miniatura(path):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1280, 720); c = cairo.Context(s)
    c.save(); c.scale(1.25, 1.25); c.translate(-560, -330)
    E.draw_world(c, 55.0); P = E.draw_chars(c, 55.0); c.restore()
    word(c, '¡Tito tiene', 360, 115, 95, colors=['#8FB8E8', '#1E88E5', '#FFD600', '#E91E63'], tilt=0.05, outline=10)
    word(c, 'hipo!', 360, 230, 120, colors=['#E91E63', '#FFD600', '#43A047'], start=1, tilt=0.06, outline=10)
    s.write_to_png(path)

if __name__ == '__main__':
    if sys.argv[1:2] == ['audio']: audio(sys.argv[2] if len(sys.argv) > 2 else None)
    else: cli(frame, DUR, 'ep30', miniatura)
