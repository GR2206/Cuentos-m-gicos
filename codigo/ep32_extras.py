"""Episodio 32 — miniatura y short vertical.
Uso: python3 ep29_extras.py miniatura | short [a b] | stills 0 20 | audio [voz.mp3]
El audio del short es la música del episodio en los mismos tramos (+ la voz de Malena si se pasa)."""
import cairo, sys
import ep32_arcoiris as E
from logos import word
from short_montage import montage, cli

def draw(c, t): E.full(c, t)

# (inicio en el short, inicio en el episodio, x de cámara)
# tramos elegidos para que ninguna frase de Malena quede cortada (se ajustan cuando llega la voz)
# tramos provisorios (se reajustan cuando llega la voz de Malena)
SEGS = [(0.0, 12.5, 800), (3.5, 16.5, 1000), (8.5, 22.5, 1200), (13.5, 36.5, 900), (17.5, 74.0, 700),
        (21.0, 86.0, 650), (25.5, 97.0, 690), (31.0, 117.0, 1050), (35.0, 133.0, 1000)]
TT = [(0, '¡Un arcoíris!', None), (3.5, '¿Hay un', 'tesoro?'), (8.5, '¡Detrás de', 'la colina!'), (13.5, '¡Todos', 'juntos!'),
      (17.5, '¡A cruzar', 'el puente!'), (21.0, 'Tito tiene', 'miedo...'), (25.5, '¡Vos podés,', 'Tito!'),
      (31.0, '¿Y el tesoro?', None), (35.0, '¡El mejor', 'tesoro!')]
STORY = 39.5
frame, DUR = montage(draw, SEGS, TT, STORY, ('#B3E5FC', '#FFF59D'))

def audio(voz=None, out='ep32_short_audio.wav'):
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
        mus = load('ep32_musica_amb.wav')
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
    E.bg(c, 30.0); E.drops(c, 30.0); E.draw_chars(c, 30.0); c.restore()
    word(c, '¿Dónde termina', 640, 95, 86, colors=['#E53935', '#FB8C00', '#FDD835', '#43A047'], tilt=0.05, outline=10)
    word(c, 'el arcoíris?', 640, 195, 96, colors=['#1E88E5', '#3949AB', '#8E24AA', '#E53935'], tilt=0.05, outline=10)
    s.write_to_png(path)

if __name__ == '__main__':
    if sys.argv[1:2] == ['audio']: audio(sys.argv[2] if len(sys.argv) > 2 else None)
    else: cli(frame, DUR, 'ep32', miniatura)
