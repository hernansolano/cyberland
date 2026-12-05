# Cambio único del 2026-12-05: agrega al trabajo escrito la mecánica de comodines
# (reglas, sección 4.6.12, tablas, figuras, andamiaje y su referencia).
# Después se corre sincronizar.py, que resuelve las claves {T:..}, {F:..} y {R:..}.
# Uso: py herramientas/documento/agregar_comodines.py entrada.docx salida.docx
import os
import sys

import docx

sys.path.insert(0, os.path.dirname(__file__))
import docx_util as U  # noqa: E402

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAPTURAS = os.path.join(RAIZ, "herramientas", "capturas", "salida")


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


def agregar_fila(t, despues_de, valores):
    ref = fila_que_empieza(t, despues_de)
    nueva = U.clonar(ref)
    U.poner_fila(nueva, valores)
    ref.addnext(nueva)
    return nueva


def main(entrada, salida):
    doc = docx.Document(entrada)
    pl = U.Plantillas(doc)

    # 2.1.4: andamiaje
    p = U.buscar(doc, "Hattie y Timperley")
    U.insertar_despues(p, pl.parrafo(
        "Junto con la retroalimentación, el juego ofrece andamiaje. Wood, Bruner y Ross {R:andamiaje} lo describen "
        "como la ayuda temporal que un adulto o tutor le da a un aprendiz para que resuelva lo que todavía no puede "
        "hacer solo, y que se retira a medida que gana dominio. En CyberLand ese papel lo cumplen los comodines "
        "(sección 4.6.12): son ayudas limitadas que el estudiante decide cuándo usar."))

    # 4.6.10 reglas
    p = U.buscar(doc, "Una respuesta incorrecta descuenta un corazón")
    U.insertar_despues(
        p,
        pl.item("Al pasar un nivel por primera vez se ganan comodines: el tutorial da uno de cada tipo y los niveles 1 a 4 "
                "dan uno (Lupa, Respaldo, Pedir ayuda y Lupa, en ese orden), más uno extra al azar si se termina sin "
                "perder corazones. El Nivel 5 no da comodines. Se puede tener como máximo tres de cada tipo."),
        pl.item("En cada reto se puede usar un solo comodín. El reto resuelto con comodín suma 50 puntos en lugar de "
                "100; el objeto del nivel se recoge igual."),
    )

    # 4.6.12 nueva sección, justo antes de 4.7
    h47 = U.buscar(doc, "4.7. Desarrollo técnico en Godot")
    modelo = tabla_por_encabezado(doc, "Mecánica")
    tabla_comodines = U.nueva_tabla(pl, modelo, "{T:comodines}", "COMODINES Y LO QUE ENSEÑAN", [
        ["Lupa", "Quita una opción incorrecta del reto",
         "Revisar con calma antes de dar clic: muchas trampas se descubren mirando dos veces"],
        ["Pedir ayuda", "Muestra una pista escrita como el consejo de un adulto de confianza",
         "Preguntarle a un adulto de confianza está bien y es lo que se recomienda ante el acoso, el chantaje o una cuenta robada"],
        ["Respaldo", "Si el jugador falla en ese reto, no pierde el corazón",
         "Tener copias de seguridad y una segunda protección evita perderlo todo por un error"],
    ])
    U.poner_fila(U.filas(tabla_comodines[2])[0], ["Comodín", "Qué hace en el juego", "Qué enseña"])
    nuevos = [
        pl.titulo(3, "4.6.12. Comodines: pedir ayuda también es aprender"),
        pl.parrafo("Los comodines son un pequeño inventario de ayudas que el jugador gana al avanzar y que conserva "
                   "entre niveles. Se pensaron para que un estudiante que se traba en un reto no se frustre ni abandone, "
                   "sin que el juego deje de ser un desafío: son pocos, se gana uno por nivel y usarlos reduce a la mitad "
                   "los puntos del reto, así que el puntaje máximo sigue siendo para quien decide sin ayuda."),
        pl.parrafo("Cada comodín representa una conducta segura que el juego quiere enseñar, de modo que usarlo también "
                   "es parte del aprendizaje (Tabla {T:comodines})."),
        *tabla_comodines,
        pl.parrafo("Pedir ayuda es el comodín más importante desde el punto de vista educativo. En los niveles de "
                   "ciberacoso y de respuesta a incidentes, la respuesta correcta casi siempre incluye contarle a un "
                   "adulto; el comodín refuerza ese mensaje fuera de las preguntas, porque pedir ayuda no se castiga: se "
                   "presenta como una decisión inteligente. Las 27 pistas están escritas en un tono cercano, como lo "
                   "diría un familiar o un docente, y orientan sin dar la respuesta; por ejemplo, ante el código que "
                   "llega por SMS la pista dice «Ese código es como la llave de tu cuenta: es solo para ti»."),
        pl.parrafo("El diseño sigue la idea de andamiaje descrita en la sección 2.1.4: la ayuda está disponible cuando el "
                   "estudiante la necesita y se va retirando, porque los comodines son limitados y solo se ganan la "
                   "primera vez que se pasa cada nivel. Esto evita que se acumulen repitiendo niveles fáciles."),
    ]
    U.insertar_antes(h47, *nuevos)

    # 4.7.7: implementación y figuras, después de la figura del HUD
    pie_hud = U.buscar(doc, "Figura 25. HUD del Nivel 2")
    elementos = [
        pl.parrafo("Debajo de los contadores está la columna COMODINES, con un botón por cada comodín y la cantidad que "
                   "tiene el jugador. Los comodines se guardan en el autoload Juego, en el diccionario comodines, junto "
                   "con el progreso, y cada tipo tiene un tope de tres (MAX_COMODIN). Al terminar un nivel, nivel.gd le "
                   "pide a Juego.comodines_del_nivel() los que corresponden; la función devuelve una lista vacía si el "
                   "nivel ya se había pasado, así que repetir niveles no da más comodines. El resumen muestra los ganados "
                   "y el botón Continuar los suma con completar_nivel()."),
        pl.parrafo("Los tres botones se conectan por código con pressed.connect(_usar_comodin.bind(tipo)). La función "
                   "_usar_comodin() revisa que Byte no esté saltando, que el jugador tenga ese comodín y que no haya "
                   "usado otro en el reto. La Lupa reutiliza la función descartar() del cuadro sobre una opción "
                   "incorrecta elegida al azar (Figura {F:lupa}); Pedir ayuda muestra en un panel azul el campo ayuda "
                   "del reto, guardado en datos_niveles.gd (Figura {F:ayuda}); y Respaldo activa la variable "
                   "respaldo_activo, que _error() revisa antes de quitar el corazón (Figura {F:respaldo})."),
    ]
    for clave, archivo, pie in [
        ("{F:lupa}", "n1_lupa.png", "Comodín Lupa en el Nivel 1: una opción incorrecta desaparece."),
        ("{F:ayuda}", "n1_ayuda.png", "Comodín Pedir ayuda en el Nivel 1: la pista aparece como el consejo de un adulto de confianza."),
        ("{F:respaldo}", "n2_respaldo.png", "Comodín Respaldo en el Nivel 2: el jugador se equivocó y no pierde el corazón."),
    ]:
        elementos.append(U.nueva_imagen(doc, pl, os.path.join(CAPTURAS, archivo)))
        elementos.append(pl.pie_figura(clave, pie))
    U.insertar_despues(pie_hud, *elementos)

    # tablas
    t = tabla_por_encabezado(doc, "Característica")
    agregar_fila(t, "Retos", ["Ayudas", "Comodines Lupa, Pedir ayuda y Respaldo (hasta 3 de cada uno, uno por reto)"])
    t = tabla_por_encabezado(doc, "Objeto")
    agregar_fila(t, "Corazones", ["Comodines (Lupa, Pedir ayuda y Respaldo)",
                                  "Herramientas que se ganan al pasar niveles y se guardan: quitan una opción incorrecta, "
                                  "dan una pista o protegen un corazón", "Button en el HUD"])
    t = tabla_por_encabezado(doc, "Mecánica")
    agregar_fila(t, "Interacción con amenazas", ["Comodines", "Clic en Lupa, Pedir ayuda o Respaldo (uno por reto)",
                                                 "Se descarta una opción, aparece una pista o se protege un corazón; el reto suma 50"])
    agregar_fila(t, "Progresión", ["Inventario de ayudas", "Pasar un nivel por primera vez",
                                   "Se ganan comodines, que se guardan con el progreso"])
    t = tabla_por_encabezado(doc, "Contenido")
    agregar_fila(t, "Respuesta a incidentes", ["Pedir ayuda y prevención", "Comodines",
                                               "Decidir cuándo revisar con calma, pedir una pista o protegerse",
                                               "Pedir ayuda a un adulto de confianza es una decisión segura",
                                               "Comodines usados y puntos del reto"])
    t = tabla_por_encabezado(doc, "Elemento")
    agregar_fila(t, "Barra de vida del jefe", ["Comodines", "Button con pressed.connect y bind; diccionario guardado con ConfigFile",
                                               "nivel.gd (_usar_comodin), juego.gd, hud.tscn"])
    t = tabla_por_encabezado(doc, "Requisito del enunciado")
    for empieza, extra in [("Objetos interactivos", ", amenazas (con clic y frases), comodines y arco de salida"),
                           ("Diferentes mecánicas", ", comodines (inventario de ayudas)")]:
        tr = fila_que_empieza(t, empieza)
        tc = U.celdas(tr)[1]
        viejo = U.texto_celda(tc)
        if empieza == "Objetos interactivos":
            nuevo = viejo.replace(", amenazas (con clic y frases) y arco de salida", extra)
        else:
            nuevo = viejo + extra
        assert nuevo != viejo, empieza
        U.poner_celda(tc, nuevo)
    t = tabla_por_encabezado(doc, "Caso de prueba")
    ultima = "Jefe del Nivel 5"
    for fila in [
        ["Comodín Lupa", "Desaparece una opción incorrecta, sin perder corazón", "Cumple"],
        ["Comodín Pedir ayuda", "Aparece la pista del reto en un panel azul", "Cumple"],
        ["Comodín Respaldo y luego un error", "El cuadro desaparece, pero no se pierde el corazón", "Cumple"],
        ["Segundo comodín en el mismo reto", "Los botones quedan desactivados hasta el siguiente reto", "Cumple"],
        ["Acierto con comodín", "Suma 50 puntos en lugar de 100", "Cumple"],
        ["Pasar un nivel por primera vez", "El resumen muestra los comodines ganados; al repetirlo no se ganan otra vez", "Cumple"],
    ]:
        agregar_fila(t, ultima, fila)
        ultima = fila[0]

    # nota de puntos bajo la tabla de máximos
    t = tabla_por_encabezado(doc, "Nivel")  # la primera es la de niveles; se busca la de puntajes
    for tt in doc.element.body.iter(U.W_TBL):
        if U.texto_celda(U.celdas(U.filas(tt)[0])[1]).startswith("Retos (×"):
            t = tt
    sep = t.getnext()
    U.insertar_despues(sep, pl.parrafo(
        "Los máximos de la tabla se alcanzan sin usar comodines: cada reto resuelto con un comodín suma 50 puntos en "
        "lugar de 100."))

    # referencia nueva al final de la lista
    refs = [p for p in U.parrafos_cuerpo(doc) if p is not None and U.texto(p)[:1] == "(" and "\t" in U.texto(p)[:6]]
    U.insertar_despues(refs[-1], pl.referencia(
        "{R:andamiaje}", 'WOOD, D., BRUNER, J. S. y ROSS, G. "The role of tutoring in problem solving". '
        "Journal of Child Psychology and Psychiatry, 17(2):89-100, 1976."))

    doc.save(salida)
    print("listo:", salida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
