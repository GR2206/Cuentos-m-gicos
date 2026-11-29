# Lemo-Opuscar en el canal

Lemo-Opuscar (github.com/lemomo-ai/lemo-opuscar, MIT) arma películas en páginas HTML (canvas 2D y 3D con three.js), con
música de instrumentos reales sampleados y voz. Para Cuentos los personajes NO se redibujan: se exportan desde
`codigo/cuerpos.py` con `python3 codigo/exportar_sprites.py <proyecto>/img` y la página los usa como imágenes.

Prueba que funciona: `prueba_cumple/` (Coco, Tito y Tomi, regalo 3D que se abre, marimba + pizzicato + glockenspiel, voz
Kokoro en español). Comandos (desde ~/lemo-opuscar, con `PLAYWRIGHT_CHROME=/usr/bin/google-chrome PATH=~/lemo-opuscar/.bin:$PATH`):
    node core/render/still.mjs <proyecto> 1 3 6
    .venv/bin/python core/tts/tts.py <proyecto>/lines.json <proyecto>/voice
    node core/render/events.mjs <proyecto> && .venv/bin/python <proyecto>/mix.py
    node core/render/video.mjs <proyecto> --fps 30 --workers 2
    sh core/render/mux.sh <proyecto>/out/video.mp4 <proyecto>/mix.wav <proyecto>/out/final.mp4 30 0
Créditos de la música: instrumentos CC0 (VSCO 2 CE y VCSL, Versilian Studios); `S.credits([...])` da el texto.
