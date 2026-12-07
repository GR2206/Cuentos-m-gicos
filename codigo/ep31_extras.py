"""Episodio 31 — miniatura y short vertical.
Uso: python3 ep29_extras.py miniatura | short [a b] | stills 0 20 | audio [voz.mp3]
El audio del short es la música del episodio en los mismos tramos (+ la voz de Malena si se pasa)."""
import cairo, sys
import ep31_barquito as E
from logos import word
from short_montage import montage, cli

def draw(c, t): E.full(c, t)

# (inicio en el short, inicio en el episodio, x de cámara)
# tramos elegidos para que ninguna frase de Malena quede cortada (se ajustan cuando llega la voz)
SEGS = [(0.0, 22.5, 600), (4.0, 27.0, 1100), (9.0, 37.0, 800), (12.0, 41.0, 1500), (16.0, 51.0, 900),
        (20.0, 61.0, 1250), (24.0, 87.5, 700), (28.5, 95.0, 1100), (34.0, 118.5, 800), (38.0, 143.0, 1000)]
TT = [(0, '¡El barquito', 'de Coco!'), (4.0, '¡Uy!', '¡El viento!'), (9.0, '¡Mi barquito!', None), (12.0, '¿Quién', 'llega?'),
      (16.0, '¿Con la', 'trompa?'), (20.0, '¿Volando?', None), (24.0, '¡Yo sé', 'nadar!'), (28.5, '¡Vamos,', 'Tomi!'),
      (34.0, '¡Lo logró!', None), (38.0, '¡Todos', 'juntos!')]
STORY = 42.0
frame, DUR = montage(draw, SEGS, TT, STORY, ('#81D4FA', '#A5D6A7'))

def audio(voz=None, out='ep31_short_audio.wav'):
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
        mus = load('ep31_musica_amb.wav')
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
    c.save(); c.scale(0.72, 0.72); c.translate(-120, -80)
    E.draw_scene(c, 112.3); c.restore()
    word(c, '¡El barquito', 330, 95, 88, colors=['#43A047', '#1E88E5', '#FFD600', '#E91E63'], tilt=0.05, outline=10)
    word(c, 'de Coco!', 330, 195, 96, colors=['#A0582C', '#FF8A65', '#1E88E5'], tilt=0.05, outline=10)
    s.write_to_png(path)

if __name__ == '__main__':
    if sys.argv[1:2] == ['audio']: audio(sys.argv[2] if len(sys.argv) > 2 else None)
    else: cli(frame, DUR, 'ep31', miniatura)
