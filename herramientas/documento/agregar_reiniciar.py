# Cambio único del 2026-12-05: botón Reiniciar progreso en Opciones y columna de comodines
# siempre visible. Agrega el texto, cambia la Figura de opciones y suma el caso de prueba.
# Después se corre sincronizar.py.
# Uso: py herramientas/documento/agregar_reiniciar.py entrada.docx salida.docx
import os
import sys

import docx

sys.path.insert(0, os.path.dirname(__file__))
import docx_util as U  # noqa: E402
from agregar_mejoras_evaluacion import cambiar, fila_que_empieza, tabla_por_encabezado  # noqa: E402

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAPTURAS = os.path.join(RAIZ, "herramientas", "capturas", "salida")


def main(entrada, salida):
    doc = docx.Document(entrada)
    pl = U.Plantillas(doc)

    # 4.7.4: el botón nuevo y su figura
    p = U.buscar(doc, "Las pantallas de configuración provienen de Opciones.tscn")
    U.insertar_despues(p, pl.parrafo(
        "A la pantalla de opciones se le agregó el botón Reiniciar progreso. Abre un ConfirmationDialog que avisa "
        "que no se puede deshacer y, si el jugador acepta, llama a Juego.reiniciar_progreso(): deja desbloqueado "
        "solo el tutorial y borra los puntos y los comodines. Sirve para la demostración en el stand y para que un "
        "jugador nuevo empiece de cero en la misma computadora."))
    pie = U.buscar(doc, "Figura 10. Pantalla de opciones.")
    U.poner_imagen(doc, U.anterior(pie), os.path.join(CAPTURAS, "opciones_reiniciar.png"))
    cambiar(pie, "Pantalla de opciones.", "Pantalla de opciones, con la confirmación para reiniciar el progreso.")

    # 4.7.7: la columna de comodines se ve siempre
    p = U.buscar(doc, "Debajo de los contadores está la columna COMODINES")
    cambiar(p, "y la cantidad que tiene el jugador.",
            "y la cantidad que tiene el jugador. La columna se ve siempre: si el jugador todavía no tiene comodines, "
            "los botones aparecen apagados en cero y el saludo del nivel le explica que se ganan al pasar niveles.")

    # caso de prueba nuevo
    t = tabla_por_encabezado(doc, "Caso de prueba")
    ref = fila_que_empieza(t, "Pasar un nivel por primera vez")
    nueva = U.clonar(ref)
    U.poner_fila(nueva, ["Reiniciar progreso en Opciones",
                         "Pide confirmación; al aceptar, solo queda el tutorial desbloqueado, sin puntos ni comodines",
                         "Cumple"])
    ref.addnext(nueva)

    # ahora son 30 casos
    n = 0
    for t in doc.element.body.iter(U.W_T):
        if t.text and "29 casos" in t.text:
            t.text = t.text.replace("29 casos", "30 casos")
            n += 1
    print("menciones de casos cambiadas:", n)

    doc.save(salida)
    print("listo:", salida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
