# Cambio único del 2026-12-05: lleva al trabajo escrito las mejoras que salieron de la
# evaluación del proyecto (opciones de largo parecido, marcas ✓ y ✗, efectos de sonido,
# créditos con desvanecido) y corrige incoherencias que se encontraron en el texto.
# Después se corre sincronizar.py para renumerar y actualizar listados y tablas de retos.
# Uso: py herramientas/documento/agregar_mejoras_evaluacion.py entrada.docx salida.docx
import os
import sys

import docx

sys.path.insert(0, os.path.dirname(__file__))
import docx_util as U  # noqa: E402


def cambiar(p, viejo, nuevo):
    """reemplaza un trozo de texto dentro de una sola corrida, sin tocar el formato"""
    for t in p.iter(U.W_T):
        if t.text and viejo in t.text:
            t.text = t.text.replace(viejo, nuevo)
            return
    raise RuntimeError(viejo)


def tabla_por_encabezado(doc, primera_celda):
    for t in doc.element.body.iter(U.W_TBL):
        if U.texto_celda(U.celdas(U.filas(t)[0])[0]) == primera_celda:
            return t
    raise RuntimeError(primera_celda)


def fila_que_empieza(t, texto):
    for tr in U.filas(t):
        if U.texto_celda(U.celdas(tr)[0]).startswith(texto):
            return tr
    raise RuntimeError(texto)


def main(entrada, salida):
    doc = docx.Document(entrada)

    # 4.3: las fases del texto ahora coinciden con la Tabla I
    p = U.buscar(doc, "Se siguió un proceso iterativo")
    cambiar(p, "concepto y planificación, diseño del juego, selección de herramientas, prototipado, desarrollo, "
               "pruebas y preparación para la distribución",
            "concepto, diseño, prototipo, revisión con el docente, desarrollo, pruebas y difusión (Tabla I)")

    # 4.6.6: opciones de largo parecido
    p = U.buscar(doc, "Cada reto presenta una situación y tres opciones")
    cambiar(p, "para que el jugador no pueda adivinarla por su ubicación.",
            "para que el jugador no pueda adivinarla por su ubicación. Además, las tres opciones tienen un largo "
            "parecido y las incorrectas son errores creíbles, a veces a medias (por ejemplo, contarle a un adulto "
            "pero después de haber entregado la contraseña), para que la correcta no se reconozca por ser la más "
            "larga o la más completa. Al revisar el banco de retos se encontró que en 23 de los 27 la respuesta "
            "correcta era la más larga; después de reescribirlos, la correcta es la más corta en 10 retos, la "
            "intermedia en 10 y la más larga en 7.")

    # 4.6.12: no es exactamente uno por nivel
    p = U.buscar(doc, "Los comodines son un pequeño inventario")
    cambiar(p, "se gana uno por nivel", "se gana uno por cada nivel superado")

    # 4.7.1: no todas las escenas tienen un script con su nombre
    p = U.buscar(doc, "El proyecto se organizó en carpetas")
    cambiar(p, "Las escenas de menús, niveles y objetos tienen cada una su script con el mismo nombre en la carpeta scripts.",
            "Casi todas las escenas de menús y objetos tienen su script con el mismo nombre en la carpeta scripts; "
            "las seis escenas de nivel comparten nivel.gd y los cinco objetos premio comparten coleccionable.gd.")

    # 4.7.2: efectos de sonido
    p = U.buscar(doc, "Se configuraron dos nodos globales")
    cambiar(p, "Musica reproduce la música de fondo sin cortarse al cambiar de escena, igual que en el Laboratorio 5.",
            "Musica reproduce la música de fondo sin cortarse al cambiar de escena, igual que en el Laboratorio 5, y "
            "también toca los cuatro efectos de sonido del juego (acierto, error, recolección y comodín) con la "
            "función efecto(). Estos sonidos los generó el grupo con un script de Python "
            "(herramientas/sonidos/generar_sonidos.py) que sintetiza ondas simples, así que no dependen de bancos "
            "de audio externos ni de licencias.")

    # 4.7.14: estados del cuadro
    p = U.buscar(doc, "El cuadro de respuesta (opcion.tscn)")
    cambiar(p, "Tiene los estados activa, correcta (verde), inactiva (gris) y descartada (desaparece).",
            "Tiene los estados activa, correcta (verde, con ✓ en la insignia), fallida (roja, con ✗; el cuadro "
            "tiembla y luego se desvanece), inactiva (gris) y descartada (desaparece; la usa el comodín Lupa). "
            "La ✓ y la ✗ hacen que el resultado no dependa solo del color.")

    # 4.7.16: créditos
    p = U.buscar(doc, "La escena de transición conecta un nivel")
    cambiar(p, "en herramientas solo se menciona Godot Engine 4.7.2.",
            "en herramientas solo se menciona Godot Engine 4.7.2. Un shader sencillo (canvas_item) desvanece el texto "
            "cerca del borde de arriba y de abajo del marco, para que no se vea cortado.")

    # tabla de herramientas: sonidos y origen de los sprites
    t = tabla_por_encabezado(doc, "Herramienta")
    ref = fila_que_empieza(t, "Python")
    nueva = U.clonar(ref)
    U.poner_fila(nueva, ["Efectos de sonido propios",
                         "Cuatro sonidos cortos (acierto, error, recolección y comodín) sintetizados con un script de "
                         "Python, sin licencias externas"])
    ref.addnext(nueva)

    # casos de prueba con las marcas y los sonidos
    t = tabla_por_encabezado(doc, "Caso de prueba")
    U.poner_celda(U.celdas(fila_que_empieza(t, "Clic en una opción incorrecta"))[1],
                  "El enemigo embiste, el cuadro se pone rojo con ✗ y tiembla, suena el error, -1 corazón y pista")
    U.poner_celda(U.celdas(fila_que_empieza(t, "Clic en la opción correcta"))[1],
                  "+100, ✓ en el cuadro, suena el acierto, la amenaza huye y Byte salta al cuadro")

    # conclusiones: una para cada objetivo que faltaba
    riesgos = U.buscar(doc, "Se identificaron y llevaron al juego los riesgos")
    U.insertar_despues(riesgos, U.poner_texto(U.clonar(riesgos),
        "El diseño relacionó cada nivel con un tema: el río con el phishing, el castillo con las contraseñas y la "
        "privacidad, la ciudad con el ciberacoso, el bosque con las redes y las sesiones, y el núcleo con la "
        "respuesta a incidentes. Byte y las cinco amenazas dan una historia que une los retos y explica cada error."))
    escenas = U.buscar(doc, "Se implementaron todas las escenas mínimas")
    U.insertar_despues(escenas, U.poner_texto(U.clonar(escenas),
        "El sistema de retos de tres opciones, con vidas, puntos, objetos, comodines y desbloqueo de niveles, "
        "funciona con un solo script para todos los niveles y guarda el progreso del jugador entre partidas."))
    fisica = U.buscar(doc, "La integración de animaciones y física")
    U.insertar_despues(fisica, U.poner_texto(U.clonar(fisica),
        "Los 29 casos de prueba internos se cumplieron (Tabla XIX). Revisar el banco de retos permitió además quitar "
        "una pista que no se buscaba, porque la respuesta correcta solía ser la más larga. La encuesta del Anexo B "
        "quedó lista para evaluar la experiencia de los jugadores."))

    # sugerencias: los efectos de sonido ya se hicieron
    p = U.buscar(doc, "Agregar efectos de sonido para el acierto")
    U.poner_texto(p, "Agregar un sonido para la apertura del arco de salida y una pista musical distinta para cada región.")

    # referencia de Kenney: de dónde se bajaron los paquetes
    p = U.buscar(doc, "(17)\tKENNEY", contiene=True)
    cambiar(p, "Disponible: https://kenney.nl/assets",
            "Disponible: https://kenney.nl/assets (copias descargadas de https://opengameart.org/users/kenney)")

    doc.save(salida)
    print("listo:", salida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
