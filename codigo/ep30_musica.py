"""Música del ep. 30 ¡Tito tiene hipo! (original)."""
import numpy as np, wave

SR = 44100; DUR = 168.0
n = int(SR * DUR); L = np.zeros(n); R = np.zeros(n)
rng = np.random.default_rng(3)

def f(m): return 440 * 2 ** ((m - 69) / 12)
def add(t0, sig, pan=0.0, v=1.0):
    i = int(t0 * SR)
    if i >= n or i < 0: return
    j = min(n, i + len(sig))
    L[i:j] += v * sig[:j - i] * (1 - pan); R[i:j] += v * sig[:j - i] * (1 + pan)
def T(d): return np.arange(int(SR * d)) / SR

# ---------- instrumentos ----------
def marimba(m, v=0.25, d=1.0):
    t = T(d); fr = f(m)
    s = np.sin(2 * np.pi * fr * t) * np.exp(-t * 5) + 0.45 * np.sin(2 * np.pi * 4 * fr * t) * np.exp(-t * 30)
    return v * s * np.minimum(1, t / 0.002)
def musicbox(m, v=0.2, d=2.5):
    t = T(d); fr = f(m)
    s = np.sin(2 * np.pi * fr * t) + 0.15 * np.sin(2 * np.pi * 2 * fr * t) * np.exp(-t * 4)
    return v * s * np.exp(-t * 1.5) * np.minimum(1, t / 0.02)
def flute(m, v=0.12, d=0.4):
    t = T(d); fr = f(m) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.2 * np.sin(4 * np.pi * np.cumsum(fr) / SR)
    env = np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.08)
    return v * s * env
def pluck(m, v=0.22, d=0.5):
    t = T(d); fr = f(m)
    return v * (np.sin(2 * np.pi * fr * t) + 0.3 * np.sin(4 * np.pi * fr * t)) * np.exp(-t * 9)
def bass(m, v=0.25, d=0.45):
    t = T(d); fr = f(m)
    return v * (np.sin(2 * np.pi * fr * t) + 0.25 * np.sin(4 * np.pi * fr * t)) * np.exp(-t * 4) * np.minimum(1, t / 0.01)
def bell(m, v=0.07, d=1.4):
    t = T(d); fr = f(m)
    return v * (np.sin(2 * np.pi * fr * t) + 0.4 * np.sin(2 * np.pi * 2.76 * fr * t) * np.exp(-t * 6)) * np.exp(-t * 3)
def pad(ms, d, v=0.04):
    t = T(d)
    s = sum(np.sin(2 * np.pi * f(m) * t) + 0.3 * np.sin(2 * np.pi * f(m) * 1.004 * t) for m in ms)
    return v * s * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.6)
def shaker(v=0.03):
    t = T(0.06); x = np.diff(rng.standard_normal(len(t)), prepend=0)
    return v * x * np.exp(-t * 60)

# ---------- efectos ----------
def boing(v=0.12, d=0.3, up=True):
    t = T(d); fr = (250 + 500 * t / d) if up else (700 - 450 * t / d)
    return v * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
def slide(f0, f1, d, v=0.1):
    t = T(d); fr = f0 + (f1 - f0) * (t / d) ** 1.2
    fr = fr * (1 + 0.01 * np.sin(2 * np.pi * 6 * t))
    return v * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1)
def thump(v=0.3):
    t = T(0.35); fr = 45 + 60 * np.exp(-t * 25)
    return v * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 10)
def tick(v=0.06):
    t = T(0.05); return v * np.sin(2 * np.pi * 1400 * t) * np.exp(-t * 90)
def splash(v=0.25, d=0.9):
    t = T(d); x = rng.standard_normal(len(t))
    k = np.ones(6) / 6; x = np.convolve(x, k, 'same')
    return v * x * np.exp(-t * 4) * np.minimum(1, t / 0.01)
def whoosh(v=0.12, d=0.6):
    t = T(d); x = rng.standard_normal(len(t)); x = np.convolve(x, np.ones(25) / 25, 'same')
    return v * 4 * x * np.sin(np.pi * t / d)
def crunch(v=0.07):
    t = T(0.12); x = rng.standard_normal(len(t)) * (rng.random(len(t)) > 0.6)
    return v * x * np.exp(-t * 30)
def creak(v=0.06, d=0.7):
    t = T(d); fr = 180 + 60 * np.sin(2 * np.pi * 3 * t)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(fr) / SR))
    return v * np.convolve(s, np.ones(30) / 30, 'same') * np.sin(np.pi * t / d)
def chirp(v=0.05):
    t = T(0.09); fr = 3200 + 1800 * np.sin(np.pi * t / 0.09)
    return v * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / 0.09)
def sparkle_sfx(t0, v=0.06):
    for k, m in enumerate((84, 88, 91, 96, 100)): add(t0 + k * 0.05, bell(m, v))

# ---------- tema del canal ----------
C, D, E, F, G, A, B = 60, 62, 64, 65, 67, 69, 71
THEME = [(E, 1), (G, 1), (A, 1), (G, 1), (E, 1), (D, 1), (C, 2),
         (D, 1), (E, 1), (F, 1), (E, 1), (D, 1), (C, 1), (D, 2),
         (E, 1), (G, 1), (A, 1), (G, 1), (E, 1), (D, 1), (C, 1), (E, 1),
         (D, 1), (G, 1), (F, 1), (D, 1), (C, 4)]
CHORDS = ['C', 'C', 'G', 'G', 'C', 'F', 'G', 'C']
ROOT = {'C': 48, 'F': 53, 'G': 55, 'Am': 57}
TRI = {'C': (60, 64, 67), 'F': (60, 65, 69), 'G': (59, 62, 67), 'Am': (57, 60, 64)}

def theme(t0, t1, beat=0.5, inst=marimba, octave=12, v=1.0, bassline=True, shake=False, chords=True):
    t = t0; i = 0; bar = 0
    while t < t1 - 0.05:
        m, d = THEME[i % len(THEME)]
        add(t, inst(m + octave), pan=0.1 * np.sin(i), v=v)
        t += d * beat; i += 1
    total_beats = int((t1 - t0) / beat)
    for b in range(total_beats):
        tb = t0 + b * beat
        ch = CHORDS[(b // 4) % len(CHORDS)]
        if bassline and b % 2 == 0: add(tb, bass(ROOT[ch] - 12 + (7 if b % 4 == 2 else 0)), v=v)
        if chords and b % 4 == 0: add(tb, pad(TRI[ch], beat * 4.2), v=v)
        if shake: add(tb + beat / 2, shaker(0.035), 0.3, v); add(tb, shaker(0.02), -0.3, v)

# ---------- efectos nuevos ----------
def snore(v=0.07, d=2.4):
    t = T(d); x = rng.standard_normal(len(t)); x = np.convolve(x, np.ones(60) / 60, 'same') * 6
    hum = np.sin(2 * np.pi * 85 * t) * (1 + 0.5 * np.sin(2 * np.pi * 30 * t))
    env = np.where(t < d / 2, np.sin(np.pi * t / d) ** 2, 0.4 * np.sin(np.pi * t / d) ** 2)
    return v * (x + 0.6 * hum) * env
def knock(v=0.3):
    t = T(0.18); return v * (np.sin(2 * np.pi * 320 * t) * np.exp(-t * 45) + 0.3 * rng.standard_normal(len(t)) * np.exp(-t * 120))
def rustle(d=1.5, v=0.05):
    t = T(d); x = rng.standard_normal(len(t)); x = np.diff(x, prepend=0)
    return v * x * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 6 * t))) * np.sin(np.pi * t / d)
def sneaky(t0, t1, v=0.8):
    pat = [48, 50, 51, 52, 55, 52, 51, 50]
    k = 0; t = t0
    while t < t1 - 0.1:
        add(t, pluck(pat[k % 8] + 12, 0.14), 0.15 * np.sin(k), v)
        if k % 4 == 0: add(t, bass(pat[k % 8] - 12, 0.18), 0, v)
        if k % 8 == 6: add(t + 0.15, marimba(79, 0.08), 0.4, v)
        t += 0.38; k += 1
def found(t0):
    for k, m in enumerate((72, 76, 79, 84)): add(t0 + k * 0.09, marimba(m, 0.28), (k - 1.5) * 0.2)
    sparkle_sfx(t0 + 0.3, 0.07); add(t0, pad((60, 64, 67, 72), 1.8, 0.04))

# ---------- efectos de lluvia ----------
def rain_bed(t0, t1, v=0.06):
    d = t1 - t0; t = T(d); x = rng.standard_normal(len(t))
    x = np.convolve(x, np.ones(4) / 4, 'same')
    env = np.clip(np.minimum((t - 0) / 3.0, (d - t) / 4.0), 0, 1)
    return v * x * env
def plip(v=0.08, f0=1800):
    t = T(0.12); fr = f0 * (1 + 0.6 * np.exp(-t * 40))
    return v * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 30)
def harp(t0, notes, dur, v=0.12):
    for k, m in enumerate(notes):
        add(t0 + k * dur / len(notes), bell(m, v * 0.7, 2.0), 0.6 * np.sin(k)); add(t0 + k * dur / len(notes), musicbox(m, v, 2.0))

def squelch(v=0.06):
    t = T(0.18); fr = 120 + 200 * np.exp(-t * 20)
    x = rng.standard_normal(len(t)); x = np.convolve(x, np.ones(30) / 30, 'same') * 5
    return v * (np.sin(2 * np.pi * np.cumsum(fr) / SR) + x) * np.exp(-t * 15)
def water_bed(t0, t1, v=0.04):
    d = t1 - t0; t = T(d); x = rng.standard_normal(len(t)); x = np.convolve(x, np.ones(3) / 3, 'same')
    env = np.clip(np.minimum(t / 3.0, (d - t) / 3.0), 0, 1)
    add(t0, v * x * env)

def bloop(v=0.07, f0=500):
    t = T(0.25); fr = f0 * (1 + 1.5 * t / 0.25)
    return v * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / 0.25)
def plop(t0):
    add(t0, bloop(0.06, 700)); add(t0 + 0.05, plip(0.08, 1100)); sparkle_sfx(t0 + 0.05, 0.06)

def clap(v=0.12):
    t = T(0.09); x = rng.standard_normal(len(t)); x = np.diff(x, prepend=0)
    return v * x * np.exp(-t * 50)

def squeak(v=0.06):
    t = T(0.22); fr = 900 + 700 * np.sin(np.pi * t / 0.22)
    return v * np.sign(np.sin(2 * np.pi * np.cumsum(fr) / SR)) * 0.4 * np.sin(np.pi * t / 0.22)

# ---------- partitura ----------
sparkle_sfx(0.4); theme(0.6, 5.6, beat=0.4, v=0.7, shake=True)
theme(6.0, 13.2, beat=0.5, inst=marimba, v=0.45, bassline=True)
HIPS = [13.6, 16.6, 20.0, 25.2, 29.0, 35.6, 39.4, 54.6, 64.2, 72.5, 81.6, 86.0, 91.0, 96.5, 145.1, 150.2, 155.0, 160.0]
for k, t0 in enumerate(HIPS):
    add(t0, slide(420, 980, 0.09, 0.06)); add(t0 + 0.02, boing(0.035, 0.12))
theme(18.0, 26.5, beat=0.5, inst=pluck, v=0.4, bassline=True)
# canción de Lola (melodía propia)
SONG = [(72, 1), (74, 1), (76, 2), (72, 2), (77, 1), (76, 1), (74, 2), (72, 2), (74, 1), (76, 1), (77, 2), (79, 2), (76, 2), (72, 4)]
t = 27.0
for m, d in SONG:
    add(t, musicbox(m, 0.1, 1.2)); add(t, flute(m, 0.045, d * 0.2)); t += d * 0.2
add(27.0, pad((60, 64, 67), 6.0, 0.03))
theme(37.0, 49.0, beat=0.5, inst=marimba, v=0.4, bassline=True)
for k in range(6): plop(50.2 + 0.7 * k)
add(54.6, splash(0.12)); add(54.7, water_bed(54.7, 58.5, 0.03) if False else splash(0.06))
for k in range(12): add(55.5 + 0.35 * k, plip(0.03, 900 + 80 * (k % 4)), 0.4 * np.sin(k))
theme(58.0, 71.5, beat=0.45, inst=pluck, v=0.45, bassline=True)
sneaky(71.5, 75.3, v=0.5); add(75.4, whoosh(0.08, 0.5)); add(75.5, boing(0.06, 0.3))
theme(77.5, 87.5, beat=0.5, inst=marimba, v=0.4, bassline=False)
add(88.0, pad((57, 60, 64), 10.0, 0.035))
for k in range(8): add(88.3 + 1.2 * k, harp(88.3 + 1.2 * k, [(69, 0), (72, 0.12), (76, 0.24)], 1.0, 0.04) if False else musicbox((69, 72, 76, 72, 74, 71, 72, 69)[k], 0.06, 1.6))
# respirar: acordes largos y lentos
for k, ch in enumerate(((60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62))):
    add(98.5 + 4.5 * k, pad(ch, 4.6, 0.045))
for k in range(4): add(99.0 + 4.5 * k, bell(84, 0.03, 3.0))
for k in range(10): add(110.2 + 0.5 * k, tick(0.035))
add(120.0, sparkle_sfx(120.0, 0.05) if False else bell(88, 0.04, 2.0))
for k, m in enumerate((60, 64, 67, 72, 76)): add(124.5 + k * 0.04, marimba(m, 0.18, 2.0))
for k in range(10): add(124.6 + k * 0.13, clap(0.07), 0.5 * np.sin(k))
theme(126.5, 139.0, beat=0.45, v=0.5, shake=True)
add(139.5, pad((60, 64, 67), 5.5, 0.03))
theme(147.5, 159.5, beat=0.45, inst=marimba, v=0.5, bassline=True, shake=True)
for k in range(8): add(148.0 + 0.15 * k, clap(0.06), 0.5 * np.sin(k * 1.3))
theme(160.0, 167.5, beat=0.4, v=0.6, shake=True)
for k, m in enumerate((60, 64, 67, 72, 76)): add(167.0 + k * 0.03, marimba(m, 0.18, 1.0))
t = np.arange(n) / SR
fade = np.minimum(1, (DUR - t) / 1.5) * np.minimum(1, t / 0.3)
st = np.stack([L, R], 1) * fade[:, None]
st = st / np.abs(st).max() * 0.88
with wave.open('ep30_musica.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
