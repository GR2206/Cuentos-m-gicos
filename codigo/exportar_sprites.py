"""Exporta los personajes del canal (cuerpos.py) como PNG transparentes para usarlos en páginas de Lemo-Opuscar.
Uso: python3 exportar_sprites.py <carpeta>/img   -> coco.png, coco_brazos.png, tito.png, tomi.png, pipa.png, lola.png, mama.png, papa.png
(El pie del personaje queda 20 px arriba del borde de abajo: dibujar con drawImage(img, -w/2, -h + 20).)"""
import cairo, os, sys
import cuerpos as K
out = sys.argv[1] if len(sys.argv) > 1 else 'img'; os.makedirs(out, exist_ok=True)
def sprite(name, fn, s, w, h, oy, **kw):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(surf)
    K.put(c, fn, w / 2, oy, s, **kw); surf.write_to_png(os.path.join(out, name + '.png'))
sprite('coco', K.coco, 0.62, 420, 560, 540, t=0)
sprite('coco_brazos', K.coco, 0.62, 420, 560, 540, t=0, arm_r=-1.0, arm_l=-2.1)
sprite('tito', K.tito, 0.62, 520, 520, 500, t=0)
sprite('tomi', K.tomi, 0.6, 360, 320, 300, t=0)
sprite('pipa', K.pipa, 0.6, 420, 760, 740, t=0)
sprite('lola', K.lola, 0.5, 300, 300, 280, t=0, flap=20)
sprite('mama', K.mama, 0.74, 460, 640, 620, t=0)
sprite('papa', K.papa, 0.72, 460, 640, 620, t=0)
print('listo:', out)
