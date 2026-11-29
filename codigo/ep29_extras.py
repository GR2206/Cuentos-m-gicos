"""Episodio 29 — miniatura y short vertical.
Uso: python3 ep29_extras.py miniatura | short [a b] | stills 0 20 | audio [voz.mp3]
El audio del short es la música del episodio en los mismos tramos (+ la voz de Malena si se pasa)."""
import cairo, sys
import ep29_sorpresa_tomi as E
from logos import word
from short_montage import montage, cli

def draw(c, t): E.full(c, t)

# (inicio en el short, inicio en el episodio, x de cámara)
SEGS = [(0.0, 18.0, 900), (4.0, 93.4, 820), (8.0, 97.8, 1150), (14.9, 114.0, 1250), (20.9, 125.5, 1560),
        (25.4, 134.5, 1300), (31.3, 146.0, 1400), (35.3, 174.5, 960)]
TT = [(0, '¡Fiesta sorpresa', 'para Tomi!'), (4.0, '¡Tito infla', 'los globos!'), (8.0, '¡Uy!', '¡Se escapa!'),
      (14.9, '¡Shh!', '¡Ya viene!'), (20.9, '¿Se dará', 'cuenta?'), (25.4, '¡¡SORPRESA!!', None),
      (31.3, '¿Todo esto', 'es para mí?'), (35.3, '¡Feliz cumple,', 'Tomi!')]
STORY = 39.3
frame, DUR = montage(draw, SEGS, TT, STORY, ('#FF8A80', '#FFD54F'))

def audio(voz=None, out='ep29_short_audio.wav'):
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
        mus = load('ep29_musica.wav')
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
    c.save(); c.scale(1.2, 1.2); c.translate(-880, -340)
    E.draw_world(c, 147.0); P = E.draw_chars(c, 147.0); E.confetti(c, 147.0, 137.6, 60); c.restore()
    word(c, '¡Sorpresa', 360, 115, 100, colors=['#E53935', '#FFD600', '#1E88E5', '#8E24AA'], tilt=0.05, outline=10)
    word(c, 'para Tomi!', 360, 225, 100, colors=['#7CCB5B', '#FF4081', '#FFD600'], start=2, tilt=0.05, outline=10)
    s.write_to_png(path)

if __name__ == '__main__':
    if sys.argv[1:2] == ['audio']: audio(sys.argv[2] if len(sys.argv) > 2 else None)
    else: cli(frame, DUR, 'ep29', miniatura)
