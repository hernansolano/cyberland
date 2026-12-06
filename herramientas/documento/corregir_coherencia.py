# Cambio único del 2026-12-05: revisión de coherencia del trabajo escrito con el juego
# (cronología del prototipo, reinicio del progreso, créditos, tiempos verbales de la ExpoGame).
# Después se corre sincronizar.py.
# Uso: py herramientas/documento/corregir_coherencia.py entrada.docx salida.docx
import os
import sys

import docx

sys.path.insert(0, os.path.dirname(__file__))
import docx_util as U  # noqa: E402
from agregar_mejoras_evaluacion import cambiar, fila_que_empieza, tabla_por_encabezado  # noqa: E402

# (inicio del párrafo, texto viejo, texto nuevo)
PARRAFOS = [
    # 4.2: la evaluación con jugadores todavía no ocurre
    ("Durante el desarrollo, las pruebas se realizaron",
     "A cada participante se le pide completar", "A cada participante se le pedirá completar"),
    ("Durante el desarrollo, las pruebas se realizaron",
     "sus resultados se consideran una validación", "sus resultados se considerarán una validación"),
    # 4.6.4: los mundos 3 a 5 son fondos SVG generados con Python, no dibujos hechos en Godot
    ("Las amenazas cambian en cada mundo",
     "se diseñaron directamente en Godot y se muestran",
     "se diseñaron directamente como imágenes de fondo del juego (sección 4.7.7) y se muestran"),
    # 4.6.5: el Nivel 1 está disponible desde el inicio
    ("El selector presenta seis botones",
     "Todos están implementados y se desbloquean en orden, porque al completar un nivel se habilita el siguiente.",
     "Todos están implementados. Al empezar están disponibles el nivel tutorial y el Nivel 1, y los demás se "
     "desbloquean en orden, porque al completar un nivel se habilita el siguiente."),
    # 4.7.4: reiniciar_progreso() deja desbloqueado = 1 (tutorial y Nivel 1)
    ("A la pantalla de opciones se le agregó el botón Reiniciar progreso",
     "deja desbloqueado solo el tutorial y borra",
     "devuelve el juego a su estado inicial, con el nivel tutorial y el Nivel 1 disponibles, y borra"),
    # 4.7.7: el prototipo ya tenía nivel.gd (Figura 97)
    ("Los seis niveles comparten el mismo script, nivel.gd",
     "que es una evolución del script main.gd del prototipo.",
     "que proviene del prototipo del Proyecto 2 (Figura 97) y se amplió en esta versión."),
    # 4.7.7: sí se generalizó nivel.gd (diccionario PREMIOS y jefe), lo que no hubo fue otro script
    ("Gracias a esta separación, los niveles 3, 4 y 5",
     "se construyeron sin agregar lógica nueva:", "se construyeron sin escribir otro script de nivel:"),
    # 4.7.8: el prototipo tenía dos opciones por reto
    ("El nivel tutorial toma las dos primeras preguntas",
     "cada una con tres opciones.", "ahora con tres opciones cada una."),
    # 4.7.16: los créditos también reconocen los sprites de Kenney
    ("La escena de transición conecta un nivel con el siguiente",
     "desplaza el texto hacia arriba de forma continua; en herramientas solo se menciona Godot Engine 4.7.2.",
     "desplaza el texto hacia arriba de forma continua y menciona al grupo, al profesor, la herramienta "
     "(Godot Engine 4.7.2), los sprites de Kenney (CC0) y la música."),
    # 6.1: para los niveles 3 a 5 también se hicieron tres amenazas nuevas
    ("Los resultados muestran que es posible desarrollar",
     "sus imágenes de fondo y tres objetos nuevos", "sus imágenes de fondo, tres amenazas y tres objetos nuevos"),
    # 6.3: lo de las dos opciones salió de la revisión del docente (como en 2.1.3, 4.4 y el Anexo A)
    ("Un resultado esperado fue que escribir",
     "al probar el juego con dos opciones, un jugador",
     "al revisar con el docente el prototipo de dos opciones, se vio que un jugador"),
    # Figura 97: el prototipo era un solo nivel (Anexo A)
    ("Figura 97.", "y cada nivel, tres retos.", "y el nivel, tres retos."),
    # Anexo C: ya existe el botón para empezar de cero
    ("El progreso se guarda en user://progreso.cfg",
     "para empezar de cero se borra ese archivo.",
     "para empezar de cero se usa el botón Reiniciar progreso de Opciones o se borra ese archivo."),
]

# (primera celda del encabezado, inicio de la fila, columna, texto viejo, texto nuevo)
CELDAS = [
    ("Nivel", "2", 1, "(noche)", "(anochecer)"),
    ("Nivel", "4", 1, "(noche)", "(anochecer)"),
    ("Mecánica", "Error", 2, "el cuadro desaparece", "el cuadro se marca con ✗ y desaparece"),
    ("Escena solicitada", "Escena de créditos", 2,
     "herramienta (Godot Engine 4.7.2) y música",
     "herramienta (Godot Engine 4.7.2), origen de los sprites de Kenney y música"),
    ("Caso de prueba", "Reiniciar progreso", 1,
     "solo queda el tutorial desbloqueado, sin puntos ni comodines",
     "el juego vuelve al inicio (tutorial y Nivel 1 disponibles), sin puntos ni comodines"),
]


def tabla_con_fila(doc, encabezado, inicio):
    # hay varias tablas que empiezan con "Nivel": se toma la que tiene la fila buscada en la columna Región
    for t in doc.element.body.iter(U.W_TBL):
        fs = U.filas(t)
        if U.texto_celda(U.celdas(fs[0])[0]) != encabezado:
            continue
        if encabezado == "Nivel" and "Región" not in U.texto_celda(U.celdas(fs[0])[1]):
            continue
        try:
            return fila_que_empieza(t, inicio)
        except RuntimeError:
            pass
    raise RuntimeError((encabezado, inicio))


def main(entrada, salida):
    doc = docx.Document(entrada)
    for inicio, viejo, nuevo in PARRAFOS:
        cambiar(U.buscar(doc, inicio), viejo, nuevo)
    for encabezado, inicio, col, viejo, nuevo in CELDAS:
        tr = tabla_con_fila(doc, encabezado, inicio)
        cambiar(U.celdas(tr)[col], viejo, nuevo)
    doc.save(salida)
    print("listo:", salida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
