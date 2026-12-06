# Cambio único del 2026-12-05: los escenarios de los niveles dejaron de ser una sola imagen SVG
# y ahora son nodos de Godot (zonas Node2D, sprites de Kenney como Sprite2D y suelo en TileMapLayer).
# Después se corre sincronizar.py.
# Uso: py herramientas/documento/escenarios_con_nodos.py entrada.docx salida.docx
import os
import sys

import docx

sys.path.insert(0, os.path.dirname(__file__))
import docx_util as U  # noqa: E402
from agregar_mejoras_evaluacion import cambiar  # noqa: E402

# (inicio del párrafo, texto viejo, texto nuevo)
PARRAFOS = [
    ("Los seis niveles comparten el mismo script",
     "Mundo (la imagen de fondo, un Sprite2D)",
     "Mundo (el escenario, con sus zonas, sprites y baldosas)"),
    ("Gracias a esta separación, los niveles 3",
     "Sus preguntas se agregaron en datos_niveles.gd y su escenario es una imagen propia. Los fondos de los seis "
     "mundos son imágenes vectoriales SVG guardadas en assets/fondos: cada nivel las muestra en su nodo Mundo, de "
     "modo que el escenario se ve igual en el editor y en el juego y no necesita código de dibujo. Las imágenes se "
     "generan con un script de Python (herramientas/fondos/generar_fondos.py), que usa las mismas coordenadas del "
     "nivel para que el camino quede detrás de los cuadros de respuesta, la orilla izquierda quede libre para la "
     "amenaza y los adornos caigan en los espacios entre filas. Los árboles, barcos, casas, carros, robots y "
     "baldosas son sprites de los paquetes gratuitos de Kenney (17), de licencia CC0 (dominio público): el script "
     "mete cada sprite una sola vez dentro del SVG y lo reutiliza, así que el juego no necesita archivos aparte. "
     "El cielo, el agua, las orillas, las alfombras y las luces se dibujan con figuras vectoriales en el mismo "
     "script, y la pantalla de créditos reconoce el origen de los sprites.",
     "Sus preguntas se agregaron en datos_niveles.gd y su escenario es propio. El escenario de cada nivel está "
     "dentro de su nodo Mundo y sigue la misma idea que el nivel del Laboratorio 5, donde los adornos eran nodos "
     "Sprite2D y el suelo un TileMapLayer: Mundo se divide en zonas (nodos Node2D, por ejemplo Patio, Mercado y "
     "Afueras en el castillo) y cada zona contiene sus sprites como nodos Sprite2D (Pino, Casa, Barco, Robot, "
     "Antorcha, etc.) y su suelo de baldosas como un TileMapLayer. Los árboles, barcos, casas, carros, robots y "
     "baldosas son sprites de los paquetes gratuitos de Kenney (17), de licencia CC0 (dominio público), guardados "
     "en assets/sprites/kenney junto con el TileSet de cada paquete. Así cada adorno se puede seleccionar, mover o "
     "borrar en el editor, y el escenario se ve igual en el editor y en el juego sin código de dibujo. Lo que no "
     "tiene sprite (el cielo, el agua, las orillas, las alfombras y los circuitos) es una imagen SVG por zona, "
     "guardada en assets/fondos, y las sombras y el brillo de las luces son nodos hijos de cada sprite. La "
     "colocación inicial se calculó con un script de Python (herramientas/fondos/generar_fondos.py), que usa las "
     "mismas coordenadas del nivel para que el camino quede detrás de los cuadros de respuesta, la orilla izquierda "
     "quede libre para la amenaza y los adornos caigan en los espacios entre filas; como el resultado son nodos "
     "comunes, se pueden ajustar a mano en el editor sin volver a correr el script. La pantalla de créditos "
     "reconoce el origen de los sprites."),
    ("Los resultados muestran que es posible",
     "sus datos, sus imágenes de fondo, tres amenazas", "sus datos, sus escenarios, tres amenazas"),
]

FIGURAS = {
    "35": ("practica", "nivel_tutorial"), "43": ("rio", "nivel_1"), "50": ("castillo", "nivel_2"),
    "57": ("ciudad", "nivel_3"), "63": ("bosque", "nivel_4"), "69": ("nucleo", "nivel_5"),
}

# (primera celda de la fila, columna, texto viejo, texto nuevo); se busca en todas las tablas
CELDAS = [
    ("Gráficos vectoriales (SVG)", 1,
     "los fondos de los seis niveles se usan como SVG, que Godot importa directamente",
     "en los niveles, el cielo, el agua y el suelo liso de cada zona son SVG que Godot importa directamente"),
    ("Python", 1,
     "Script que arma las imágenes SVG de los fondos (con Pillow para leer los sprites)",
     "Script que calculó la colocación inicial de los sprites y baldosas de los escenarios (con Pillow para leer "
     "los sprites)"),
    ("Sprites de Kenney (CC0)", 1,
     "baldosas de los fondos de los niveles",
     "baldosas de los escenarios de los niveles, colocados como nodos Sprite2D y TileMapLayer"),
    ("Decoración", 2,
     "Imagen SVG de fondo (Sprite2D), con sprites de Kenney",
     "Sprites de Kenney como nodos Sprite2D y baldosas en TileMapLayer, agrupados por zonas dentro del nodo Mundo"),
    ("assets", 1,
     "fondos (SVG de los seis niveles)",
     "fondos (SVG de las zonas de cada nivel), sprites (sprites de Kenney y sus TileSet)"),
]


def fila(doc, inicio):
    for t in doc.element.body.iter(U.W_TBL):
        for tr in U.filas(t):
            if U.texto_celda(U.celdas(tr)[0]).strip() == inicio:
                return tr
    raise RuntimeError(inicio)


def main(entrada, salida):
    doc = docx.Document(entrada)
    for inicio, viejo, nuevo in PARRAFOS:
        cambiar(U.buscar(doc, inicio), viejo, nuevo)
    for n, (mundo, escena) in FIGURAS.items():
        p = U.buscar(doc, "Figura %s." % n)
        cambiar(p, "Imagen de fondo del", "Escenario del")
        cambiar(p, "(assets/fondos/%s.svg)" % mundo, "(nodo Mundo de %s.tscn)" % escena)
    for inicio, col, viejo, nuevo in CELDAS:
        cambiar(U.celdas(fila(doc, inicio))[col], viejo, nuevo)
    doc.save(salida)
    print("listo:", salida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
