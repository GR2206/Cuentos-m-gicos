# Cuentos mágicos de la selva — guía para Claude

Canal infantil de YouTube de Gino. Todo se dibuja con código (Python + pycairo) y se arma con ffmpeg.
Gino se describe como "medio novato": explicarle paso a paso lo que tenga que hacer a mano.

## Reglas de estilo (no cambiar sin que Gino lo pida)
- Estilo plano tipo dibujito infantil: formas redondas, contorno marrón oscuro `#3B2314` de ~6 px, colores vivos, cachetes rosados.
- Personajes SIEMPRE desde `codigo/amigos.py` (cabezas) o el cuerpo de Coco en `escena_noche.py` / `ep01_...py`. Nunca redibujarlos de cero: así se ven iguales en todos los videos.
- Cuerpos completos (para historias): `codigo/cuerpos.py` (`K.put(c, K.coco, x, y, escala, ...)`). Coco tiene expresiones (`mood`: smile, closed, sad, o, chew), Tito estira la trompa (`reach`), Pipa estira el cuello (`neck`), Lola aletea (`flap`), Tomi se esconde en el caparazón (`hide` 0–1), Tito abre las orejas como paraguas (`umbrella` 0–1), Coco puede estirar los brazos (`arm_len`, p. ej. para taparse los ojos).
- Personajes nuevos: agregarlos a `amigos.py` con el mismo estilo y sumarlos a `ALL` y `COLORS`.
- Música: siempre original o de dominio público. Nada de personajes, canciones o marcas con copyright (no imitar Peppa Pig ni otros).
- Historias cortitas, movimientos suaves, pensadas para ver muchas veces.
- Saltos y resortes SUAVES (pedido de Gino tras el ep. 29): saltitos bajos (≤ 60 px), sin agacharse brusco antes, resortes bien amortiguados (z ≥ 0.7) y aplastado/estirado mínimo. Nada de rebotes exagerados.
- Video: 1920×1080, 30 fps, H.264 `-crf 18 -preset veryfast -pix_fmt yuv420p`, audio AAC 192k.
- Tipografía de títulos: Fredoka Bold (`fuentes/Fredoka-Bold.ttf`, licencia OFL). Instalar con
  `mkdir -p ~/.fonts && cp fuentes/Fredoka-Bold.ttf ~/.fonts/ && fc-cache -f` (fontconfig la llama "Fredoka Light").

## Personajes
| Nombre | Animal | Personalidad | Color |
|---|---|---|---|
| Coco | monito | protagonista, curioso y alegre | `#A0582C` |
| Lola | lorita | charlatana, canta | `#E53935` |
| Tito | elefantito | grandote, tierno, tímido | `#8FB8E8` |
| Pipa | jirafita | alta, ve todo desde arriba y avisa | `#FFCF40` |
| Tomi | tortuguita | lenta y sabia, siempre llega | `#7CCB5B` |
| Mamá Coco | mamá mona | dulce, flor rosa y collar de perlas (`K.mama`, escala 0.72–0.95) | `#B5653A` |
| Papá Coco | papá mono | cariñoso, anteojos y bigote (`K.papa`, escala 0.72) | `#6E3B17` |

## Entregables de cada episodio
Los videos largos para YouTube (`videos/epXX_..._youtube.mp4`) NO se suben a GitHub (están en `.gitignore`, límite de 100 MB): se mandan a Gino y él los guarda en su PC o Google Drive. Sí se suben el código, los shorts y las miniaturas.
Video para YouTube (intro + episodio), short vertical 1080×1920 de ≤60 s (`epXX_extras.py short`), miniatura 1280×720 (`epXX_extras.py miniatura`), y título/descripción/etiquetas.

## Shorts (plantilla nueva, desde nov 2026 — `codigo/short_kit.py`)
- SIN fundido de entrada: el conflicto/gancho y el título se ven completos desde el primer cuadro (`top_title(..., first=True)`).
- 35–45 s; cortes rápidos; final que invite a volver a verlo.
- Últimos 3 s: `end_card` (Coco saluda, botón ¡Suscribite! que se toca y campanita que suena).
- Abajo siempre `logo_band`. Se publican de a uno, ~20:00 (pico 20:30–21 h).
- Ejemplos: `short_verdura.py` (historia propia), `ep15_extras.py` / `ep16_extras.py` (montaje del episodio).

## Voz en off
Desde el ep. 9 cada episodio tiene `NARRACION = [(inicio, fin, texto), ...]` (tiempos sin la intro) y `python3 epXX_....py srt 5.5` genera los subtítulos con la intro incluida. En el entorno de Claude no hay voz en español de buena calidad: Gino graba las frases (o las genera) y Claude las mezcla en su lugar, bajando la música debajo de la voz.
- Voz elegida del canal (desde el ep. 24): **Malena — Tango, Storyteller** de ElevenLabs. Gino genera un solo audio por episodio con todas las frases del guion; Claude corta las frases por las pausas, las ubica en los tiempos de `NARRACION` y baja la música (curva de volumen + sidechain) hasta que la voz quede ≥12 dB arriba. Salida: `videos/epXX_..._narrado_youtube.mp4` (video con `-c:v copy`). Todo esto lo hace `codigo/mezclar_voz.py` (`--ver` muestra cómo cortó las frases).
- El guion para Malena tiene DOS partes: quién habla (para Gino) y el texto para pegar SIN nombres (si se pegan, Malena los lee).
- "Oídos": Whisper (`faster-whisper`, modelo `small`, en `~/lemo-opuscar/.venv`) transcribe el audio con tiempos por palabra para revisar que esté todo y que no haya nombres leídos. Necesita los dominios huggingface.co, us.aws.cdn.hf.co y cas-server.xethub.hf.co (ya permitidos).

## Recopilaciones
Intro + los `story.mp4` de cada episodio (todos con el mismo formato) + `cierre.mp4` (`codigo/recopilacion.py cierre`, con `intro_music.wav`). Se unen con el concat de ffmpeg y `-c copy` (segundos); recodificar 17 min tarda demasiado. Orden en `guiones/recopilacion_orden.txt`.

## Tipos de video
- **Aventuritas** (2–3 min): historias cortas (cruzar el bosque, el puente del río, la lluvia…).
- **A dormir con…** (1–2 min): de noche, música lenta y suave.
- Todos arrancan con `videos/intro_canal.mp4`.

## Cómo renderizar
Cada script de escena escribe cuadros crudos por stdout; ejemplo:
```
cd codigo
python3 ep01_musica.py
python3 ep01_coco_se_va_a_dormir.py | ffmpeg -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 30 -i - \
  -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p video.mp4
ffmpeg -i video.mp4 -i sleep_music.wav -c:v copy -c:a aac -b:a 192k -shortest final.mp4
```
Episodios largos: `python3 ep02_puente_del_rio.py range 0 63` renderiza solo un tramo (se pueden hacer dos tramos en paralelo y unirlos con el concat de ffmpeg).
Versión final para YouTube (intro + episodio, una sola codificación):
```
ffmpeg -i ../videos/intro_canal.mp4 -i episodio.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -profile:v high -preset slow -crf 16 -g 15 -bf 2 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 384k -ar 48000 -ac 2 -movflags +faststart final.mp4
```
`python3 <script>.py stills 2.5 10` guarda cuadros sueltos para revisar antes del render completo.
