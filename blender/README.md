# Blender en el canal

Blender 5.0 como módulo de Python (`bpy`, de PyPI), sin pantalla, render con Cycles en CPU (~30 s por cuadro de 1280×720 con 48 muestras).
Instalar (una vez por sesión):  `uv venv --python 3.11 ~/blender-venv && uv pip install --python ~/blender-venv/bin/python bpy`
Probar:  `~/blender-venv/bin/python blender/prueba_escena.py`
Reglas: los personajes del canal NO se modelan en 3D: entran como imagen (`codigo/exportar_sprites.py`). Blender sirve para
escenarios, objetos y fondos en 3D. `view_transform = 'Standard'` para colores vivos de dibujito.
