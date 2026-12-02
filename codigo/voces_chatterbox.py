"""Voces de los personajes con Chatterbox Multilingual (Resemble AI, licencia MIT, uso comercial permitido), en CPU.
Cada personaje tiene una voz de referencia propia (sintética, generada con Kokoro: nada de clonar voces de personas
reales) y un tono: Coco más agudo, Tito más grave, etc. Después de generar cada frase, Whisper la "escucha":
si Chatterbox agregó palabras de más al final las corta, y si le faltan palabras la vuelve a generar (hasta 3 veces).

Uso (con ~/tts-venv):
  ~/tts-venv/bin/python voces_chatterbox.py <modulo_episodio> <carpeta_salida>
     -> una frase por archivo (01.wav, 02.wav...) y voz_completa.wav con 1 s de silencio entre frases,
        lista para codigo/mezclar_voz.py (igual que un audio de Malena).
  ~/tts-venv/bin/python voces_chatterbox.py prueba <carpeta_salida> "Coco|¡Hola, Tito!" "Tito|¡Hola!"
"""
import os, sys, re, json, subprocess, importlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REF_DIR = os.path.join(HERE, '..', 'voces', 'referencias')
SR_OUT = 48000
# personaje: (voz kokoro de referencia, semitonos, expresividad, cfg)
PERFIL = {
    'Narradora': ('ef_dora', 0.0, 0.45, 0.5),
    'Coco':      ('ef_dora', 4.0, 0.75, 0.45),
    'Lola':      ('ef_dora', 6.0, 0.85, 0.40),
    'Pipa':      ('ef_dora', 2.0, 0.60, 0.50),
    'Tito':      ('em_alex', -1.5, 0.50, 0.55),
    'Tomi':      ('em_santa', -2.5, 0.30, 0.60),
    'Mamá':      ('ef_dora', 0.5, 0.50, 0.50),
    'Papá':      ('em_alex', -1.0, 0.50, 0.50),
    'Todos':     ('ef_dora', 3.0, 0.90, 0.40),
}
REF_TXT = 'Hola, amigos. Hoy vamos a vivir una aventura en la selva, con mucha alegría y muchas sorpresas.'

def ffmpeg_load(path, sr):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def ffmpeg_save(x, sr, path, semitones=0.0):
    af = []
    if semitones:
        r = 2 ** (semitones / 12)
        af = ['-af', f'asetrate={int(sr * r)},aresample={SR_OUT},atempo={1 / r:.5f}']   # cambia el tono, no la duración
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', *af,
                    '-ar', str(SR_OUT), path], input=x.astype(np.float32).tobytes(), check=True)

def referencias():
    """Voces de referencia sintéticas (Kokoro, Apache 2.0), una por voz base."""
    os.makedirs(REF_DIR, exist_ok=True)
    need = sorted({p[0] for p in PERFIL.values()} - {f[:-4] for f in os.listdir(REF_DIR)})
    if not need: return
    lines = [{'id': v, 'text': REF_TXT, 'voice': v, 'lang': 'es', 'speed': 0.95} for v in need]
    js = os.path.join(REF_DIR, '_lines.json'); json.dump(lines, open(js, 'w'), ensure_ascii=False)
    subprocess.run([os.path.expanduser('~/lemo-opuscar/.venv/bin/python'), os.path.expanduser('~/lemo-opuscar/core/tts/tts.py'), js, REF_DIR], check=True)
    os.remove(js)

def norm(s): return re.sub(r'[^a-záéíóúñü ]', '', s.lower().replace('-', ' ')).split()

_WH = None
def escuchar(path):
    global _WH
    if _WH is None:
        sys.path.insert(0, os.path.expanduser('~/lemo-opuscar/.venv/lib/python3.12/site-packages'))
    out = subprocess.run([os.path.expanduser('~/lemo-opuscar/.venv/bin/python'), '-c', f'''
import json
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe({path!r}, language="es", word_timestamps=True)
print(json.dumps([(w.start, w.end, w.word) for s in segs for w in s.words]))'''], capture_output=True, text=True, check=True).stdout
    return json.loads(out.strip().splitlines()[-1])

def ajustar(wav, sr, texto, path_tmp):
    """Corta lo que sobre después de la última palabra del texto; devuelve (audio, cuántas palabras faltan)."""
    ffmpeg_save(wav, sr, path_tmp)
    words = escuchar(path_tmp)
    want = norm(texto); got = [norm(w[2]) for w in words]
    flat = [(i, x) for i, g in enumerate(got) for x in g]
    last_i, k = None, 0
    for i, x in flat:
        if k < len(want) and (x == want[k] or x[:4] == want[k][:4]):
            k += 1; last_i = i
    faltan = len(want) - k
    if last_i is not None and last_i < len(words) - 1:
        end = words[last_i][1] + 0.12
        wav = wav[: int(end * sr)]
    return wav, faltan

def generar(lineas, outdir):
    """lineas = [(personaje, texto), ...]"""
    import torch, torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    referencias(); os.makedirs(outdir, exist_ok=True)
    m = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
    partes = []
    for n, (who, txt) in enumerate(lineas, 1):
        base, semi, ex, cfg = PERFIL.get(who.split()[0], PERFIL['Narradora'])
        ref = os.path.join(REF_DIR, base + '.wav')
        best = None
        for intento in range(3):
            torch.manual_seed(1000 * n + intento)
            w = m.generate(txt, language_id='es', audio_prompt_path=ref, exaggeration=ex, cfg_weight=cfg).squeeze(0).numpy()
            w, faltan = ajustar(w, m.sr, txt, os.path.join(outdir, '_tmp.wav'))
            if best is None or faltan < best[1]: best = (w, faltan)
            if faltan == 0: break
        w, faltan = best
        # silencio corto al principio y al final, y un fundido para que no "clickee"
        f = min(len(w), int(0.02 * m.sr)); w[-f:] *= np.linspace(1, 0, f)
        p = os.path.join(outdir, f'{n:02d}.wav'); ffmpeg_save(w, m.sr, p, semi)
        partes.append(p)
        print(f'{n:02d} {who:9s} {len(w) / m.sr:4.1f}s  {"OK" if faltan == 0 else f"faltan {faltan} palabras"}  {txt[:50]}', flush=True)
    os.remove(os.path.join(outdir, '_tmp.wav'))
    # todo junto, con 1 s de silencio entre frases (para mezclar_voz.py)
    sil = np.zeros(SR_OUT, np.float32); allw = []
    for p in partes: allw += [ffmpeg_load(p, SR_OUT), sil]
    ffmpeg_save(np.concatenate(allw), SR_OUT, os.path.join(outdir, 'voz_completa.wav'))

if __name__ == '__main__':
    mod, outdir = sys.argv[1], sys.argv[2]
    if mod == 'prueba':
        lineas = [tuple(a.split('|', 1)) for a in sys.argv[3:]]
    else:
        sys.path.insert(0, HERE); E = importlib.import_module(mod)
        lineas = [(who, txt) for _, _, who, txt in E.DIALOGO]
    generar(lineas, outdir)
