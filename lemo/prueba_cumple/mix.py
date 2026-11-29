"""Prueba de sonido Lemo: música con instrumentos sampleados reales + efectos en los eventos + voz Kokoro (español)."""
import sys, json, os
LIB = os.path.expanduser('~/lemo-opuscar'); sys.path.insert(0, LIB)
import numpy as np, soundfile as sf
from core.audio import sampler as S
from core.audio.sfx import SR, add, limit, whoosh, step, pop, ding
HERE = os.path.dirname(os.path.abspath(__file__))
DUR = 8.0
ev = json.load(open(os.path.join(HERE, 'events.json')))['ev']
# música: marimba + pizzicato + glockenspiel, alegre y suave
mel = ['C5', 'E5', 'G5', 'E5', 'F5', 'A5', 'G5', 'E5', 'C5', 'D5', 'E5', 'C5']
score = [(0.4 + .33 * k, 'marimba', p, .3, .55, -.2) for k, p in enumerate(mel)]
score += [(0.4 + .66 * k, 'violins_pizz', ['C3', 'G3', 'F3', 'G3', 'C3', 'G3'][k % 6], .3, .45, .2) for k in range(7)]
score += [(4.45 + .07 * k, 'glockenspiel', p, 1.5, .5, .3 * (k - 2)) for k, p in enumerate(['C6', 'E6', 'G6', 'C7'])]
score += [(4.5, 'harp', p, 3.0, .45, -.3) for p in ('C4', 'E4', 'G4')]
score += [(5.0 + .33 * k, 'marimba', p, .3, .6, 0) for k, p in enumerate(['G5', 'G5', 'A5', 'G5', 'C6', 'B5', 'G5', 'C6'])]
mus = S.render(score, dur=DUR)
mus = S.room(mus, size=.35, mix=.15) * .55
buf = np.zeros((int(DUR * SR), 2), np.float32); buf += mus[:len(buf)]
fx = {'whoosh': lambda: whoosh(.5, .25), 'step': lambda: step(.35), 'pop': lambda: pop(.5), 'confetti': lambda: ding(.25)}
for e in ev:
    if e['type'] in fx: add(buf, fx[e['type']](), e['t'], 1.0, 0.0)
v, _ = sf.read(os.path.join(HERE, 'voice', 'l1.wav'))
import soxr; v = soxr.resample(v, 24000, SR)
add(buf, v.astype(np.float32), 4.55, 1.3, 0.0)
for ch in range(2): buf[:, ch] = limit(buf[:, ch])
sf.write(os.path.join(HERE, 'mix.wav'), buf, SR)
print('créditos:'); print(S.credits(['marimba', 'violins_pizz', 'glockenspiel', 'harp']))
