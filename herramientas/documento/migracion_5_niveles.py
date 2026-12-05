# Migración única (2026-12-04): actualiza el trabajo escrito a la versión con los seis niveles,
# corrige contradicciones y aplica el formato de la guía. Después se ejecuta sincronizar.py.
#   py herramientas/documento/migracion_5_niveles.py ENTRADA.docx SALIDA.docx
import os
import re
import sys

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docx_util as U  # noqa: E402
import sincronizar as S  # noqa: E402

RAIZ = S.RAIZ
CAP = os.path.join(RAIZ, "herramientas", "capturas", "salida")

doc = docx.Document(sys.argv[1])
pl = U.Plantillas(doc)
S.a_claves(doc)          # numeración actual -> claves {T:..} {F:..} {R:..}

B = lambda s, **k: U.buscar(doc, s, **k)


def reemplazar(inicio, viejo, nuevo):
    p = B(inicio)
    t = U.texto(p)
    assert viejo in t, (inicio, viejo)
    U.poner_texto(p, t.replace(viejo, nuevo))
    return p


def texto_nuevo(inicio, nuevo):
    p = B(inicio)
    U.poner_texto(p, nuevo)
    return p


def pie(inicio, nuevo):
    p = B(inicio)
    p.findall(U.W_R)[1].find(U.W_T).text = nuevo
    return p


def figura(ruta, clave, texto):
    return [U.nueva_imagen(doc, pl, os.path.join(CAP, ruta)), pl.pie_figura("{F:%s}" % clave, texto)]


def listado(archivo, clave, texto):
    return pl.lineas_codigo(["# " + archivo]) + [pl.pie_figura("{F:%s}" % clave, texto, codigo=True)]


def figura_de(inicio):
    """Párrafo de imagen que precede al pie que empieza con `inicio`."""
    p = B(inicio)
    assert U.tiene_imagen(p.getprevious())
    return p.getprevious(), p


def inicio_listado(archivo):
    p = B("(%s)" % archivo, contiene=True)
    q = p.getprevious()
    while U.es_codigo(q.getprevious()):
        q = q.getprevious()
    return q


def tabla(titulo):
    return U.tabla_de(doc, titulo)


def filas_texto(tbl):
    return [[U.texto_celda(c) for c in U.celdas(f)] for f in U.filas(tbl)[1:]]


# =============================================================== PORTADA Y FORMATO GENERAL
els = U.hijos(doc)
indice = next(i for i, e in enumerate(els) if U.texto(e).strip() == "ÍNDICE")
portada = els[:indice]
for e in portada:
    if U.texto(e) == "PROYECTO SEMESTRAL":
        U.poner_texto(e, "TRABAJO SEMESTRAL DE VIDEOJUEGO")
    if U.texto(e) == "SEMESTRE II, 2026":
        fecha = U.clonar(e)
        U.poner_texto(fecha, "PANAMÁ, 7 DE DICIEMBRE DE 2026")
        e.addnext(fecha)
        # La fecha ocupa una línea más: se quita un separador vacío para que la portada quepa en una página.
        vacio = e.getprevious()
        while U.texto(vacio).strip():
            vacio = vacio.getprevious()
        U.borrar(vacio)
# Hoja en blanco después de la portada (la guía la pide antes del índice).
# Va al inicio de la sección del índice: esa sección empieza en página nueva y el salto deja la hoja vacía.
corte = els[indice]
blanca = corte.makeelement(U.W_P, {})
r = blanca.makeelement(U.W_R, {})
r.append(r.makeelement(qn("w:br"), {qn("w:type"): "page"}))
blanca.append(r)
corte.addprevious(blanca)

# Número de página arriba a la derecha desde la Introducción (antes estaba abajo).
sec = doc.sections[2]
sec.header.is_linked_to_previous = False
hp = sec.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
for tipo, instr in (("begin", None), (None, "PAGE"), ("separate", None), (None, None), ("end", None)):
    run = hp.add_run()
    if tipo:
        run._r.append(run._r.makeelement(qn("w:fldChar"), {qn("w:fldCharType"): tipo}))
    elif instr:
        it = run._r.makeelement(qn("w:instrText"), {})
        it.text = instr
        run._r.append(it)
    else:
        run.text = "9"
for p in sec.footer.paragraphs:
    for r in list(p._p.findall(U.W_R)):
        p._p.remove(r)

# Estilos: títulos de nivel 3 en 14 pt y cada capítulo en una página nueva.
st = doc.styles.element
h3 = st.find(".//" + qn("w:style") + "[@" + qn("w:styleId") + "='Heading3']")
rpr = h3.find(qn("w:rPr"))
for tag in ("w:sz", "w:szCs"):
    rpr.append(rpr.makeelement(qn(tag), {qn("w:val"): "28"}))
h1 = st.find(".//" + qn("w:style") + "[@" + qn("w:styleId") + "='Heading1']")
ppr = h1.find(qn("w:pPr"))
ppr.insert(1, ppr.makeelement(qn("w:pageBreakBefore"), {}))

# =============================================================== 1. INTRODUCCIÓN
reemplazar("El presente trabajo documenta",
           "como proyecto semestral de la asignatura Animación y Producción Digital.",
           "como proyecto semestral de la asignatura Animación y Producción Digital {R:11}.")
reemplazar("El presente trabajo documenta",
           "amenazas como el phishing, las contraseñas débiles y la exposición de información privada.",
           "amenazas como el phishing, las contraseñas débiles, la exposición de información privada, "
           "el ciberacoso, las redes inalámbricas falsas y los incidentes que comprometen una cuenta.")

# =============================================================== 2. ASPECTOS TEÓRICOS
reemplazar("La teoría de la carga cognitiva de Sweller",
           "Esta teoría influyó directamente en una decisión de diseño importante del proyecto: "
           "reducir de tres a dos las opciones de respuesta de cada reto.",
           "Esta teoría orientó varias decisiones de diseño del proyecto, en especial la cantidad de "
           "opciones de cada reto y la forma de presentar su texto.")
texto_nuevo("En el prototipo se probó reducir los retos a dos opciones",
            "En el prototipo del Proyecto 2 {R:12} se probó reducir los retos a dos opciones, con la "
            "respuesta completa visible solo al pasar el ratón; sin embargo, la retroalimentación del "
            "docente mostró que con dos opciones el jugador podía acertar por descarte sin leer con "
            "atención. Por ello la versión final volvió a tres opciones por reto, redactadas de forma "
            "breve y escritas completas dentro de cada cuadro, para que el jugador no tenga que memorizar "
            "ni pasar el ratón para leerlas. Las opciones incorrectas se diseñaron para parecer razonables, "
            "de modo que el jugador deba fijarse en el detalle que hace segura a la respuesta correcta. "
            "Además, el control del juego se limita al ratón: un clic para elegir. Byte salta solo hacia "
            "el cuadro correcto, por lo que no hay saltos que controlar, combates ni combinaciones de "
            "teclas que distraigan del contenido educativo.")

priv = B("Privacidad: capacidad de decidir")
U.insertar_despues(priv, *[pl.item(s) for s in (
    "Ciberacoso: uso de mensajes, publicaciones, imágenes o juegos en línea para burlarse, amenazar o "
    "excluir a una persona de forma repetida. Ante él se recomienda no responder ni reenviar, guardar "
    "pruebas, bloquear y reportar a quien acosa, y contarlo a un adulto de confianza {R:unicef}.",
    "Redes wifi públicas y redes gemelas: una red abierta puede ser vigilada, y un atacante puede crear "
    "una red con un nombre casi idéntico al de un lugar conocido para interceptar lo que se escribe. "
    "Conviene usar los datos móviles o una red de confianza, no ignorar las advertencias del navegador y "
    "evitar que el teléfono se conecte solo a redes abiertas {R:ftc}.",
    "Sesiones abiertas: una cuenta sigue abierta en un equipo hasta que se cierra la sesión; cerrar la "
    "pestaña no basta. Las plataformas permiten revisar las sesiones activas y cerrar las de dispositivos "
    "desconocidos, y la verificación en dos pasos impide que un intruso vuelva a entrar {R:7}.",
    "Respuesta a incidentes: pasos para actuar cuando algo ya salió mal, como el robo de una cuenta, un "
    "programa malicioso o un chantaje: contener el daño (desconectar el equipo, recuperar la cuenta por la "
    "vía oficial), avisar a quien corresponde, recuperar el control y aprender del incidente para que no "
    "se repita {R:nist61}.",
)])

reemplazar("Godot Engine es un motor de videojuegos libre",
           "la escena de Byte se usa en los tres niveles", "la escena de Byte se usa en los seis niveles")
reemplazar("La lógica se programa en GDScript",
           "cada cuadro de respuesta emite las señales elegida y hover, y el script del nivel las escucha "
           "para decidir qué ocurre.",
           "cada cuadro de respuesta emite la señal elegida cuando el jugador hace clic, y el script del "
           "nivel la escucha para decidir qué ocurre.")
reemplazar("Kapp {R:10} distingue",
           "El jugador solo obtiene puntos, datos o llaves cuando elige la conducta segura.",
           "El jugador solo obtiene puntos y objetos (datos, llaves, señales, antenas y cerraduras) cuando "
           "elige la conducta segura.")

# =============================================================== 3. OBJETIVOS
reemplazar("Identificar los riesgos de seguridad digital",
           "(phishing, contraseñas débiles, exposición de datos personales y falta de verificación en dos pasos)",
           "(phishing e ingeniería social, contraseñas débiles, exposición de datos personales, ciberacoso, "
           "redes wifi falsas, sesiones abiertas e incidentes como el robo de una cuenta o el chantaje)")

# =============================================================== 4. MATERIALES Y MÉTODOS
texto_nuevo("Durante el desarrollo se realizaron pruebas internas",
            "Durante el desarrollo, las pruebas se realizaron con los integrantes del grupo, que recorrieron "
            "todos los niveles y registraron los casos de prueba de la Tabla {T:XV}. Para la evaluación con "
            "jugadores se definió una muestra por conveniencia formada por los visitantes del stand del grupo "
            "durante la ExpoGame Semestral, en su mayoría estudiantes universitarios de otras carreras de la "
            "Facultad. A cada participante se le pide completar el nivel de ejemplo y al menos un nivel "
            "adicional, y luego responder la encuesta del Anexo B. Como esta muestra no coincide con el "
            "público objetivo (estudiantes de 10 a 17 años), sus resultados se consideran una validación "
            "exploratoria de la usabilidad y de la claridad de los textos, y no una medición del aprendizaje "
            "de los escolares.")
reemplazar("Se siguió un proceso iterativo", "en la planificación del Proyecto 2:",
           "en la planificación del Proyecto 2 {R:12}:")
t = tabla("FASES DEL DESARROLLO DE CYBERLAND")
f = U.filas(t)
U.poner_fila(f[2], [None, None, "Diseño de los 5 niveles temáticos y de sus retos"])
U.poner_fila(f[5], [None, "Menús, selector, carga, transición, créditos y niveles 1 a 5", None])

texto_nuevo("Se eligió un método iterativo",
            "Se eligió un método iterativo porque el desarrollo de software educativo requiere probar "
            "temprano: una idea que parece clara en el papel puede resultar confusa al jugarla. El prototipo "
            "del Proyecto 2 usaba dos opciones por reto para reducir la lectura en pantalla; al revisarlo, el "
            "docente observó que con dos opciones se podía acertar por descarte, y en la siguiente iteración "
            "se volvió a tres opciones escritas completas dentro de cada cuadro (Anexo A). Del mismo modo, "
            "construir primero un nivel completo permitió reutilizar su lógica en los demás: los niveles 3, "
            "4 y 5 se agregaron con el mismo script, nuevos datos y nuevos escenarios, sin cambiar la mecánica.")

t = tabla("HERRAMIENTAS UTILIZADAS")
datos = filas_texto(t)
nuevos = []
for fila in datos:
    if fila[0].startswith("Gráficos vectoriales"):
        nuevos.append(["Gráficos vectoriales (SVG)", "Portada, logotipo, fondos del menú, ilustraciones y mapa de "
                       "regiones; en el juego se usan exportados a PNG"])
        nuevos.append(["Nodos de dibujo 2D (Polygon2D, Line2D) y _draw()",
                       "Personajes, amenazas, objetos y escenarios de los niveles, dibujados dentro de Godot"])
    elif fila[0] == "Git":
        nuevos.append(["Git y GitHub", "Control de versiones, respaldo y publicación del código del proyecto"])
    else:
        nuevos.append(fila)
U.llenar_tabla(t, nuevos)

t = tabla("FICHA TÉCNICA DEL VIDEOJUEGO")
for f in U.filas(t):
    if U.texto_celda(U.celdas(f)[0]) == "Niveles":
        U.poner_fila(f, [None, "Nivel de ejemplo + 5 niveles temáticos, todos jugables"])

reemplazar("CyberLand era un mundo digital", "cerraduras inseguras en el castillo",
           "claves y secretos expuestos en el castillo")
texto_nuevo("Las amenazas cambian en cada mundo",
            "Las amenazas cambian en cada mundo y funcionan como en el prototipo: hay una por fila, flotan "
            "junto a los cuadros y bloquean el camino hasta que se resuelve el reto. Cuando el jugador elige "
            "una opción incorrecta, la amenaza hace un pequeño embiste hacia el cuadro equivocado; cuando "
            "acierta, huye y se desvanece. Phishito es un pez naranja que acompaña la práctica del nivel de "
            "ejemplo. Phish es un pez rojo con anzuelo que representa los engaños del Río de los Engaños. "
            "Glitch es una interferencia violeta que vigila las llaves del Castillo de los Secretos. Shadow "
            "es una figura encapuchada con una burbuja de insultos que representa el acoso en la Ciudad "
            "Conectada. Clon es una copia fantasma de una red wifi, con ondas de señal, que intenta engañar "
            "en el Bosque de las Conexiones. Error es un triángulo de alerta rojo que custodia el Núcleo; en "
            "el último reto aparece como el Error Central. Los conceptos visuales del nivel de ejemplo y de "
            "los niveles 1 y 2 se elaboraron durante la planificación (Figuras {F:3} a {F:5}); los mundos de "
            "los niveles 3, 4 y 5 se diseñaron directamente en Godot y se muestran en las secciones 4.7.11 a "
            "4.7.13.")

texto_nuevo("El selector presenta seis botones",
            "El selector presenta seis botones: el nivel de ejemplo y los niveles 1 a 5. Todos están "
            "implementados y se desbloquean en orden, porque al completar un nivel se habilita el siguiente. "
            "Cada nivel temático tiene cinco retos, un objeto coleccionable y una amenaza propios, como "
            "resume la Tabla {T:IV}.")
t = tabla("NIVELES DE CYBERLAND")
U.llenar_tabla(t, [
    ["Nivel", "Región", "Tema", "Objeto / amenaza", "Retos"],
    ["Ejemplo", "Río de práctica (pradera de día)", "Mensajes y páginas falsas", "— / Phishito", "2"],
    ["1", "Río de los Engaños (atardecer)", "Phishing e ingeniería social", "Datos / Phish", "5"],
    ["2", "Castillo de los Secretos (noche)", "Contraseñas, privacidad y 2FA", "Llaves / Glitch", "5"],
    ["3", "Ciudad Conectada (avenida y edificios)", "Ciberacoso y convivencia digital", "Señales / Shadow", "5"],
    ["4", "Bosque de las Conexiones (noche)", "Redes wifi y sesiones", "Antenas / Clon", "5"],
    ["5", "Núcleo de CyberLand (circuitos dorados)", "Respuesta a incidentes", "Cerraduras / Error y Error Central", "5"],
][1:])
U.poner_fila(U.filas(t)[0], [None, None, None, None, "Retos"])

texto_nuevo("Cada nivel es un mundo distinto",
            "Cada nivel es un mundo distinto, con su propia paleta de colores, escenario y enemigo, para que "
            "el jugador perciba claramente el avance. El nivel de ejemplo es una pradera verde de día; el "
            "Nivel 1, un río turquesa al atardecer con cielo naranja; el Nivel 2, un castillo de piedra de "
            "noche, en tonos morados y dorados; el Nivel 3, una ciudad con edificios de ventanas iluminadas, "
            "una avenida y faroles; el Nivel 4, un bosque verde oscuro de noche, con antenas, luciérnagas y "
            "franjas de aurora; y el Nivel 5, el núcleo del sistema, con circuitos dorados, dígitos binarios "
            "y un núcleo luminoso. Los cuadros de respuesta, el HUD y el cuadro de descripción toman los "
            "colores de cada mundo. La dificultad aumenta de forma progresiva: el nivel de ejemplo tiene dos "
            "retos sencillos que enseñan a jugar; el Nivel 1 presenta cinco casos de phishing cada vez más "
            "sutiles; el Nivel 2 exige razonar sobre contraseñas, permisos, privacidad y verificación en dos "
            "pasos; y en los niveles 3, 4 y 5 las opciones incorrectas parecen acciones prudentes (salirse "
            "del grupo, contestar con calma, cambiar solo la contraseña), de modo que el jugador debe elegir "
            "la mejor respuesta y no solo descartar la peligrosa. El Nivel 5 integra lo aprendido: recuperar "
            "una cuenta, aislar un equipo infectado, ordenar el cambio de claves, enfrentar un chantaje y "
            "prevenir un nuevo incidente.")

reemplazar("Cada reto presenta una situación y tres opciones.", "Al acertar aparece una explicación y al fallar, una pista.",
           "Al acertar aparece una explicación y al fallar, una pista. Las Tablas {T:V} a {T:retos5} reúnen "
           "los 27 retos del juego tal como están escritos en datos_niveles.gd.")
modelo = tabla("RETOS DEL NIVEL 2: CASTILLO DE LOS SECRETOS")
retos = U.leer_retos(RAIZ)
nuevas = []
for n, region in ((3, "CIUDAD CONECTADA"), (4, "BOSQUE DE LAS CONEXIONES"), (5, "NÚCLEO DE CYBERLAND")):
    nuevas += U.nueva_tabla(pl, modelo, "{T:retos%d}" % n, f"RETOS DEL NIVEL {n}: {region}", U.filas_retos(retos[n]))
U.insertar_despues(modelo.getnext(), *nuevas)

t = tabla("OBJETOS DEL VIDEOJUEGO Y SU FUNCIÓN")
viejas = {f[0]: f for f in filas_texto(t)}
U.llenar_tabla(t, [
    viejas["Cuadro de respuesta"],
    ["Dato (chip)", "Coleccionable del Nivel 1: aparece girando sobre el cuadro correcto y vale +25", "Area2D + AnimationPlayer"],
    ["Llave digital", "Coleccionable con física del Nivel 2: cae, rebota y vale +50", "RigidBody2D + Area2D"],
    ["Señal", "Coleccionable del Nivel 3: pulsa sobre el cuadro correcto y vale +60", "Area2D + AnimationPlayer"],
    ["Antena", "Coleccionable del Nivel 4: emite ondas y vale +75", "Area2D + AnimationPlayer"],
    ["Cerradura", "Coleccionable con física del Nivel 5: cae, rebota y vale +100", "RigidBody2D + Area2D"],
    viejas["Phishito y Phish"],
    viejas["Glitch"],
    ["Shadow, Clon y Error", "Amenazas de la ciudad, el bosque y el núcleo; embisten al fallar y huyen al acertar", "Node2D + Polygon2D"],
    viejas["Corazones"],
    viejas["Arco de salida"],
    ["Decoración", "Rocas, troncos, nenúfares, antorchas, torres, edificios, faroles, árboles, luciérnagas y circuitos", "Dibujo con _draw()"],
])

t = tabla("MECÁNICAS DE JUEGO")
filas = filas_texto(t)
for fila in filas:
    if fila[0] == "Recolección":
        fila[2] = "Byte choca con el objeto del nivel (dato, llave, señal, antena o cerradura) y lo recoge"
    if fila[0] == "Física":
        fila[1] = "Acierto en los niveles 2 y 5"
        fila[2] = "La llave o la cerradura cae con gravedad y rebota sobre el cuadro"
U.llenar_tabla(t, filas)

t = tabla("RELACIÓN CONTENIDO → MECÁNICA → APRENDIZAJE → EVALUACIÓN")
U.llenar_tabla(t, [
    ["Phishing", "Elegir entre 3 opciones", "Comparar remitente, urgencia y petición", "Reconocer señales de engaño", "Acierto/error y vidas"],
    ["Ingeniería social", "Recolectar datos al acertar", "Decidir ante un amigo o soporte falso", "Verificar por otro medio", "Datos recogidos 5/5"],
    ["Contraseñas", "Llave que cae al acertar", "Comparar tres contraseñas", "Preferir frases largas y distintas", "Llaves 5/5 y puntos"],
    ["Privacidad y 2FA", "Llave que cae al acertar", "Decidir qué permisos, datos y factores usar", "Cuidar los datos que ubican y valorar el segundo factor", "Resumen del nivel"],
    ["Ciberacoso", "Encender señales al acertar", "Decidir cómo actuar ante burlas, amenazas o una foto que circula", "No reenviar, guardar pruebas, reportar y pedir ayuda", "Señales 5/5 y corazones"],
    ["Redes y sesiones", "Recuperar antenas al acertar", "Elegir red, cerrar sesión y atender avisos del navegador", "Reconocer redes falsas y sesiones abiertas", "Antenas 5/5 y puntos"],
    ["Respuesta a incidentes", "Cerradura que cae al acertar", "Ordenar los pasos ante una cuenta robada, un programa malicioso o un chantaje", "Contener, avisar, recuperar y prevenir", "Cerraduras 5/5 y mensaje final"],
])

texto_nuevo("Una respuesta correcta suma 100 puntos",
            "Una respuesta correcta suma 100 puntos; además, el objeto del nivel suma 25 (dato), 50 (llave), "
            "60 (señal), 75 (antena) o 100 (cerradura).")
reemplazar("El flujo de pantallas del videojuego es el siguiente",
           "Pantalla de carga del siguiente nivel.",
           "Pantalla de carga del siguiente nivel. Al completar el Nivel 5, la transición muestra "
           "«¡Completaste CyberLand!» y su botón CRÉDITOS lleva a la escena de créditos.")
t = tabla("ESCENAS MÍNIMAS SOLICITADAS Y SU IMPLEMENTACIÓN")
for f in U.filas(t):
    c0 = U.texto_celda(U.celdas(f)[0])
    if c0 == "Escena de juego":
        U.poner_fila(f, [None, None, "Nivel de ejemplo y niveles 1 a 5"])
    if c0 == "Escena de transición":
        U.poner_fila(f, [None, None, "Región recuperada, mensaje y siguiente nivel; créditos al terminar el Nivel 5"])

t = tabla("ESTRUCTURA DE CARPETAS DEL PROYECTO")
for f in U.filas(t):
    c0 = U.texto_celda(U.celdas(f)[0])
    if c0 == "escenas/niveles":
        U.poner_fila(f, [None, "nivel_ejemplo y nivel_1 a nivel_5"])
    if c0 == "escenas/objetos":
        U.poner_fila(f, [None, "byte, opcion, hud, corazon, corazones, phish, glitch, shadow, clon, error, dato, "
                               "llave, senal, antena, cerradura, arco_salida"])
    if c0 == "scripts/niveles":
        U.poner_fila(f, [None, "nivel.gd, datos_niveles.gd y un escenario por mundo: escenario_practica, "
                               "escenario_rio, escenario_castillo, escenario_ciudad, escenario_bosque y "
                               "escenario_nucleo"])

# --- 4.7.3 menú: la figura 8 mostraba el prototipo; se reemplaza por la escena actual
img8, _ = figura_de("Figura {F:8}.")
rid_alfa = img8.find(".//" + qn("a:blip")).get(qn("r:embed"))
U.poner_imagen(doc, img8, os.path.join(CAP, "editor_menu_principal.png"))

# --- 4.7.5 selector
texto_nuevo("La selección de niveles se basa en Juego.tscn",
            "La selección de niveles se basa en Juego.tscn del Laboratorio 5, que tenía tres botones. Se "
            "reemplazó el VBoxContainer por un GridContainer de tres columnas con seis botones: el nivel de "
            "ejemplo y los niveles 1 a 5. El script consulta en el autoload Juego el estado de cada nivel: si "
            "todavía está bloqueado muestra [BLOQUEADO] y el botón queda desactivado; si está disponible "
            "permite jugarlo; y si ya se completó muestra el mejor puntaje con una estrella. Debajo de los "
            "botones se muestra el total de puntos acumulados.")
img, _ = figura_de("Figura {F:17}.")
U.poner_imagen(doc, img, os.path.join(CAP, "selector_inicio.png"))
pie("Figura {F:17}.", "Selector al iniciar: solo el nivel de ejemplo y el Nivel 1 están disponibles.")
img, _ = figura_de("Figura {F:18}.")
U.poner_imagen(doc, img, os.path.join(CAP, "selector_final.png"))
pie("Figura {F:18}.", "Selector con todos los niveles completados con su puntaje máximo: 4250 puntos en total.")

# --- 4.7.7 los niveles
reemplazar("Los tres niveles comparten el mismo script", "Los tres niveles comparten", "Los seis niveles comparten")
p = B("El script define una paleta por mundo (MUNDOS)")
U.insertar_despues(p,
    pl.parrafo("Gracias a esta separación, los niveles 3, 4 y 5 se construyeron sin agregar lógica nueva: "
               "cada escena de nivel tiene la misma estructura y solo cambia, desde el Inspector, el índice del "
               "nivel, el objeto premio, el nombre del objeto y el mundo (Figura {F:ed_n3}). Sus preguntas se "
               "agregaron en datos_niveles.gd y su escenario se dibuja en un script propio. Para los objetos "
               "nuevos (señal, antena y cerradura) solo se crearon sus escenas, se registró su valor en "
               "VALOR_OBJETO y se añadió su icono al HUD. Los textos que se ven en la vista 2D del editor son "
               "de muestra: al ejecutar, el script los reemplaza con los datos del reto actual."),
    *figura("editor_nivel_3.png", "ed_n3",
            "Escena del Nivel 3 en el editor: estructura de nodos común y propiedades del nivel en el Inspector."))

# --- 4.7.11 a 4.7.13: niveles 3, 4 y 5 (los apartados siguientes se renumeran)
for viejo, nuevo in (("4.7.14. Animación", "4.7.17. Animación"), ("4.7.13. Transición", "4.7.16. Transición"),
                     ("4.7.12. Byte", "4.7.15. Byte"), ("4.7.11. Objetos", "4.7.14. Objetos")):
    p = B(viejo)
    U.poner_texto(p, U.texto(p).replace(viejo, nuevo))
objetos_h = B("4.7.14. Objetos")
U.insertar_antes(objetos_h,
    pl.titulo(3, "4.7.11. Nivel 3: Ciudad Conectada"),
    pl.parrafo("El Nivel 3 se desarrolla en una ciudad con edificios de ventanas iluminadas, una avenida con "
               "pasos peatonales y faroles, dibujada en escenario_ciudad.gd. Sus cinco retos tratan el "
               "ciberacoso: burlas en el grupo del salón, una cuenta anónima que envía mensajes ofensivos, una "
               "foto vergonzosa que circula, una amenaza en el chat de un juego en línea y las ganas de publicar "
               "algo con enojo. La amenaza es Shadow y el objeto coleccionable es la Señal: al acertar aparece "
               "sobre el cuadro correcto una señal que pulsa con la animación pulsar de su AnimationPlayer, y "
               "Byte la recoge al llegar, sumando 60 puntos. Las opciones incorrectas parecen razonables "
               "(salirse del grupo, contestar con calma, borrar los mensajes), por lo que el jugador debe "
               "reconocer la acción que realmente ayuda: no reenviar, guardar pruebas, reportar y avisar a un "
               "adulto de confianza."),
    *figura("n3_inicio.png", "n3_inicio", "Inicio del Nivel 3 en la Ciudad Conectada, con Shadow junto a la primera fila."),
    *figura("n3_error.png", "n3_error", "Error en el primer reto: Shadow embiste, el cuadro elegido se desvanece y aparece la pista."),
    *figura("n3_acierto.png", "n3_acierto", "Acierto: el cuadro se pone verde, aparece la señal y Byte salta a recogerla."),
    *figura("n3_reto4.png", "n3_reto4", "Cuarto reto del Nivel 3: una amenaza en el chat de un juego en línea."),
    *figura("n3_sin_vidas.png", "n3_sin_vidas", "Vidas agotadas en el Nivel 3: el mensaje anuncia que el nivel se reinicia."),
    *figura("n3_resumen.png", "n3_resumen", "Resumen del Nivel 3 con las cinco señales recogidas."),
    *listado("escenario_ciudad.gd", "esc_ciudad", "Script del escenario de la ciudad (escenario_ciudad.gd)."),

    pl.titulo(3, "4.7.12. Nivel 4: Bosque de las Conexiones"),
    pl.parrafo("El Nivel 4 transcurre de noche en un bosque verde oscuro, con árboles, antenas, luciérnagas y "
               "franjas de aurora en un cielo estrellado, dibujado en escenario_bosque.gd. Sus retos tratan las "
               "redes inalámbricas y las sesiones: dos redes abiertas con nombres casi iguales, una computadora "
               "prestada en la biblioteca, el aviso de conexión no privada, una red guardada con conexión "
               "automática y una sesión abierta en un dispositivo desconocido. La amenaza es Clon, que imita una "
               "red real, y el objeto es la Antena, que emite ondas con la animación emitir de su "
               "AnimationPlayer y suma 75 puntos al recogerla."),
    *figura("n4_inicio.png", "n4_inicio", "Inicio del Nivel 4 en el Bosque de las Conexiones, con Clon junto a la primera fila."),
    *figura("n4_error.png", "n4_error", "Error en el reto de las redes gemelas: Clon embiste y la pista explica el engaño."),
    *figura("n4_acierto.png", "n4_acierto", "Acierto: la antena aparece sobre el cuadro correcto y Byte salta a recogerla."),
    *figura("n4_reto4.png", "n4_reto4", "Cuarto reto del Nivel 4: la red guardada con conexión automática."),
    *figura("n4_resumen.png", "n4_resumen", "Resumen del Nivel 4 con las cinco antenas recuperadas."),
    *listado("escenario_bosque.gd", "esc_bosque", "Script del escenario del bosque (escenario_bosque.gd)."),

    pl.titulo(3, "4.7.13. Nivel 5: Núcleo de CyberLand"),
    pl.parrafo("El Nivel 5 es el núcleo del sistema: un fondo oscuro con circuitos y cuadrícula dorados, "
               "dígitos binarios y un núcleo luminoso, dibujado en escenario_nucleo.gd. Es el nivel de cierre y "
               "sus retos piden aplicar lo aprendido ante incidentes: una cuenta secuestrada que pide dinero a "
               "los contactos, un archivo .exe que infecta la computadora, el orden correcto para cambiar "
               "contraseñas repetidas, un chantaje con fotos privadas y la prevención de un nuevo hackeo. La "
               "amenaza es Error, que en el último reto aparece como el Error Central. El objeto es la "
               "Cerradura, un RigidBody2D que, como la llave del Nivel 2, cae por la gravedad y rebota sobre la "
               "Tapa del cuadro (PhysicsMaterial con rebote de 0,35 y fricción de 0,8) antes de que Byte la "
               "recoja, sumando 100 puntos. Al completar el nivel, la transición anuncia «¡Completaste "
               "CyberLand!» y lleva a los créditos."),
    *figura("n5_inicio.png", "n5_inicio", "Inicio del Nivel 5 en el Núcleo de CyberLand, con Error junto a la primera fila."),
    *figura("n5_error.png", "n5_error", "Error en el reto de la cuenta secuestrada: Error embiste y aparece la pista."),
    *figura("n5_acierto.png", "n5_acierto", "Acierto: la cerradura cae con gravedad sobre el cuadro correcto."),
    *figura("n5_reto4.png", "n5_reto4", "Cuarto reto del Nivel 5: el chantaje con fotos y chats privados."),
    *figura("n5_resumen.png", "n5_resumen", "Resumen del Nivel 5 con las cinco cerraduras aseguradas."),
    *listado("escenario_nucleo.gd", "esc_nucleo", "Script del escenario del núcleo (escenario_nucleo.gd)."),
)

# --- 4.7.14 objetos
reemplazar("El cuadro de respuesta (opcion.tscn) es un Area2D",
           "El script coleccionable.gd se usa tanto en el dato como en la llave:",
           "El script coleccionable.gd se usa en los cinco objetos (dato, llave, señal, antena y cerradura):")
_, cap_llave = figura_de("Figura {F:49}.")
U.insertar_despues(cap_llave,
    pl.parrafo("La señal y la antena siguen el modelo del dato: un Area2D con su dibujo y un AnimationPlayer "
               "(animaciones pulsar y emitir). La cerradura sigue el modelo de la llave: un RigidBody2D que cae "
               "con gravedad, con una zona Area2D para que Byte la recoja."),
    *figura("editor_senal.png", "ed_senal", "Escena de la señal con su AnimationPlayer (animación pulsar)."),
    *figura("editor_antena.png", "ed_antena", "Escena de la antena con su AnimationPlayer (animación emitir)."),
    *figura("editor_cerradura.png", "ed_cerradura", "Escena de la cerradura: RigidBody2D con su zona de recogida."))

# --- 4.7.15 Byte y amenazas
cap_glitch = B("(glitch.gd)", contiene=True)
U.insertar_despues(cap_glitch,
    pl.parrafo("Las amenazas de los niveles 3, 4 y 5 siguen el mismo modelo que Phish y Glitch: se mueven en "
               "_process con funciones seno, embisten con un Tween hacia el cuadro equivocado mediante atacar() "
               "y se retiran con huir(). Cada una tiene su propio dibujo y movimiento: Shadow ondula y muestra "
               "una burbuja de insultos, Clon se balancea mientras se encienden sus ondas de wifi y Error "
               "parpadea como una alerta. En el Nivel 5, la quinta amenaza cambia su nombre a Error Central "
               "desde el Inspector."),
    *figura("editor_error.png", "ed_error", "Escena de Error, la amenaza del núcleo."),
    *listado("shadow.gd", "shadow", "Script de Shadow (shadow.gd)."),
    *listado("clon.gd", "clon", "Script de Clon (clon.gd)."),
    *listado("error.gd", "error", "Script de Error (error.gd)."))

# --- 4.7.16 transición, pausa y créditos
reemplazar("La escena de transición conecta un nivel con el siguiente.",
           "el total acumulado y el nombre del siguiente nivel.",
           "el total acumulado y el nombre del siguiente nivel; después del Nivel 5 muestra «¡Completaste "
           "CyberLand!» y el botón Continuar cambia a CRÉDITOS.")
img, cap57 = figura_de("Figura {F:57}.")
U.poner_imagen(doc, img, os.path.join(CAP, "transicion_n2.png"))
pie("Figura {F:57}.", "Transición después del Nivel 2, que anuncia el Nivel 3 como siguiente nivel.")
U.insertar_despues(cap57, *figura("n5_transicion.png", "trans_final",
                                  "Transición final después del Nivel 5: «¡Completaste CyberLand!» y botón CRÉDITOS."))
U.insertar_antes(inicio_listado("creditos.gd"),
                 *figura("creditos.png", "creditos", "Escena de créditos con el texto en desplazamiento."))

t = tabla("EVIDENCIAS DE ANIMACIÓN Y FÍSICA")
v = {f[0]: f for f in filas_texto(t)}
amenazas = "phish.gd, glitch.gd, shadow.gd, clon.gd, error.gd"
U.llenar_tabla(t, [
    v["Flotación de Byte"], v["Salto de Byte al cuadro correcto"], v["Sacudida y celebración"],
    v["Cuadro que se resalta o desaparece"], v["Dato que gira"],
    ["Señal que pulsa y antena que emite ondas", "AnimationPlayer (pulsar, emitir)", "senal.tscn, antena.tscn"],
    ["Movimiento propio de las amenazas", "sin() en _process (flotación, ondulación, parpadeo)", amenazas],
    ["Enemigo embiste / huye", "Tween de posición y transparencia", amenazas],
    v["Botones y título que aparecen"], v["Selección con el ratón"], v["Filas que aparecen"],
    v["Recolección"],
    ["Llave y cerradura que caen y rebotan", "RigidBody2D, gravedad y PhysicsMaterial", "llave.tscn, cerradura.tscn"],
    v["Superficie del cuadro"],
])

# =============================================================== 5. RESULTADOS
reemplazar("Como resultado se obtuvo un videojuego funcional",
           "selección de seis niveles, escena de carga, tres niveles jugables,",
           "selección de seis niveles, escena de carga, seis niveles jugables (el nivel de ejemplo y los "
           "niveles 1 a 5),")
t = tabla("CUMPLIMIENTO DE LOS REQUISITOS MÍNIMOS")
for f in U.filas(t):
    c0 = U.texto_celda(U.celdas(f)[0])
    if c0 == "Tres niveles como mínimo":
        U.poner_fila(f, [None, "Nivel de ejemplo y niveles 1 a 5 (seis niveles y 27 retos)"])
    if c0 == "Objetos interactivos":
        U.poner_fila(f, [None, "Cuadros, datos, llaves, señales, antenas, cerraduras, amenazas y arco de salida"])

texto_nuevo("Para verificar el funcionamiento, el grupo ejecutó",
            "Para verificar el funcionamiento, el grupo ejecutó un recorrido completo del juego, desde el menú "
            "principal hasta la transición final posterior al Nivel 5 y los créditos, pasando por todas las "
            "pantallas y niveles. Las capturas de los niveles 3, 4 y 5, del selector y de las transiciones se "
            "tomaron durante ese recorrido con un script auxiliar que juega los niveles sobre una copia del "
            "proyecto, sin modificar el juego ni el progreso guardado. La siguiente tabla resume los casos de "
            "prueba y el resultado observado.")
t = tabla("CASOS DE PRUEBA Y RESULTADOS")
casos = []
for fila in filas_texto(t):
    if fila[0] == "Completar el Nivel 1":
        fila = ["Completar un nivel", "Se desbloquea el siguiente nivel en el selector", "Cumple"]
    casos.append(fila)
    if fila[0] == "Llave del Nivel 2":
        casos.append(["Señal (Nivel 3) y antena (Nivel 4)", "Aparecen animadas sobre el cuadro correcto y Byte las recoge", "Cumple"])
        casos.append(["Cerradura del Nivel 5", "Cae, rebota y Byte la recoge", "Cumple"])
    if fila[0] == "Completar un nivel":
        casos.append(["Completar el Nivel 5", "La transición muestra «¡Completaste CyberLand!» y el botón CRÉDITOS", "Cumple"])
        casos.append(["Botón CRÉDITOS de la transición final", "Abre la escena de créditos con el texto en desplazamiento", "Cumple"])
U.llenar_tabla(t, casos)

reemplazar("Durante las pruebas y la revisión del docente se detectaron",
           "El panel con la respuesta completa se encimaba con el panel de mensajes; se resolvió ocultando "
           "el panel de mensajes mientras se lee una opción.",
           "En el prototipo, el panel que mostraba la respuesta completa al pasar el ratón se encimaba con el "
           "panel de mensajes; el problema desapareció al escribir la respuesta completa dentro de cada cuadro "
           "y eliminar ese panel.")

t = tabla("PUNTUACIÓN MÁXIMA POR NIVEL")
U.llenar_tabla(t, [
    ["Nivel de ejemplo", "2 × 100 = 200", "—", "200"],
    ["Nivel 1", "5 × 100 = 500", "5 datos × 25 = 125", "625"],
    ["Nivel 2", "5 × 100 = 500", "5 llaves × 50 = 250", "750"],
    ["Nivel 3", "5 × 100 = 500", "5 señales × 60 = 300", "800"],
    ["Nivel 4", "5 × 100 = 500", "5 antenas × 75 = 375", "875"],
    ["Nivel 5", "5 × 100 = 500", "5 cerraduras × 100 = 500", "1000"],
    ["Total", "2700", "1550", "4250"],
])
U.insertar_despues(t.getnext(),
    pl.parrafo("La Tabla {T:XVI} muestra que el valor de los objetos crece con cada nivel, de modo que los "
               "niveles finales, que son más difíciles, aportan más puntos. El máximo posible del juego es de "
               "4250 puntos, el mismo total que muestra el selector cuando todos los niveles se completan con su "
               "puntaje máximo (Figura {F:18}). Los resúmenes de los niveles 3, 4 y 5 obtenidos en el recorrido "
               "de prueba (Figuras {F:n3_resumen}, {F:n4_resumen} y {F:n5_resumen}) alcanzan ese máximo por "
               "nivel, porque perder un corazón no descuenta puntos."))

texto_nuevo("La evaluación con estudiantes de otras carreras se realizará",
            "La evaluación con jugadores se realizará durante la ExpoGame Semestral, el 7 de diciembre de "
            "2026, la misma fecha de entrega de este documento; por esa razón sus resultados quedan fuera del "
            "alcance de este trabajo escrito. Para esa actividad se preparó la encuesta del Anexo B, que mide "
            "en una escala de 1 a 5 la facilidad de uso, la utilidad de las pistas, lo aprendido, el "
            "entretenimiento y el interés por volver a jugar, e incluye dos preguntas abiertas. Sus resultados "
            "servirán para ajustar la redacción de los retos y la dificultad, como se indica en las "
            "sugerencias.")
t17 = tabla("REGISTRO DE LA EVALUACIÓN CON JUGADORES (POR COMPLETAR EN LA EXPOGAME)")
tabla_encuesta = U.clonar(t17)
U.borrar(t17.getprevious().getprevious(), t17.getprevious(), t17.getnext(), t17)

# =============================================================== 6. DISCUSIÓN
texto_nuevo("Los resultados muestran que es posible desarrollar",
            "Los resultados muestran que es posible desarrollar, dentro del tiempo de un semestre, un "
            "videojuego educativo funcional en el que el avance depende de decisiones de seguridad digital. "
            "La arquitectura con un solo script de nivel y los datos separados permitió construir los cinco "
            "niveles temáticos a partir del prototipo con relativamente poco código adicional: los niveles 3, "
            "4 y 5 solo requirieron sus datos, sus escenarios y tres objetos nuevos, lo que confirma la decisión "
            "del Proyecto 2 de diseñar un formato de reto reutilizable. Estos resultados provienen de pruebas "
            "internas; la validación con jugadores queda limitada a la encuesta de la ExpoGame, cuya muestra no "
            "coincide del todo con el público objetivo (sección 4.2).")
reemplazar("Al igual que Interland",
           "(la amenaza se retira, el cuadro desaparece, la llave cae, la puerta se abre)",
           "(la amenaza se retira, el cuadro desaparece, el objeto aparece o cae y, al final, el arco de "
           "salida se abre)")
ultima = B("Adaptar las escenas del Laboratorio 5")
U.insertar_despues(ultima,
    pl.item("Ampliar el juego a cinco niveles sin duplicar código: hubo que generalizar el objeto premio, el "
            "valor de cada objeto y los iconos del HUD para que nivel.gd funcionara con señales, antenas y "
            "cerraduras."),
    pl.item("Redactar retos de ciberacoso y de respuesta a incidentes con opciones incorrectas creíbles, sin "
            "presentar situaciones que asusten a estudiantes de 10 años."))

# =============================================================== 7. MARKETING
reemplazar("YouTube: tráiler del juego", "demostración de los tres niveles", "recorrido por los cinco mundos")
reemplazar("El stand contará con una computadora", "la llave cayendo en el castillo",
           "la llave cayendo en el castillo, el Error Central del núcleo")
img63, cap63 = figura_de("Figura {F:63}.")
U.borrar(img63, cap63)   # repetía la Figura 4

# =============================================================== 8-10
texto_nuevo("Se identificaron y llevaron al juego",
            "Se identificaron y llevaron al juego los riesgos más frecuentes para estudiantes: el phishing y la "
            "ingeniería social, las contraseñas débiles, la exposición de datos personales, el ciberacoso, las "
            "redes wifi falsas y las sesiones abiertas, junto con medidas de protección como la verificación en "
            "dos pasos y los pasos de respuesta ante un incidente.")
texto_nuevo("La arquitectura modular, con un script común",
            "La arquitectura modular, con un script común para los niveles y el contenido separado en un "
            "archivo de datos, permitió construir los niveles 3, 4 y 5 sin cambiar la mecánica y facilita "
            "ampliar el banco de retos en el futuro.")
sug = B("Completar los niveles 3 (Ciudad Conectada)")
U.borrar(sug)
reemplazar("Agregar efectos de sonido", "la apertura de la puerta", "la apertura del arco de salida")
U.insertar_despues(B("Analizar los resultados de la encuesta de la ExpoGame"),
    pl.item("Aplicar la encuesta del Anexo B a estudiantes de 10 a 17 años en una escuela, con la autorización "
            "de sus acudientes, para medir el aprendizaje en el público objetivo y no solo en los visitantes de "
            "la ExpoGame."))

texto_nuevo("Este trabajo documenta el desarrollo de CyberLand",
            "Este trabajo documenta el desarrollo de CyberLand: Aventura en la Red, un videojuego educativo 2D "
            "creado en Godot Engine 4.7.2 para que estudiantes de 10 a 17 años practiquen decisiones seguras en "
            "internet. El jugador acompaña a Byte, un robot guardián, en un recorrido vertical por cinco "
            "regiones bloqueadas por amenazas digitales, precedidas por un nivel de ejemplo. En cada reto lee "
            "una situación y elige entre tres opciones: si acierta, gana puntos, la amenaza se retira, aparece "
            "un objeto coleccionable y Byte avanza; si se equivoca, pierde un corazón y recibe una pista. Los "
            "niveles tratan el phishing, las contraseñas y la privacidad, el ciberacoso, las redes wifi y las "
            "sesiones, y la respuesta a incidentes. El diseño se fundamenta en el aprendizaje basado en juegos, "
            "el aprendizaje significativo, la teoría de la carga cognitiva y la retroalimentación inmediata. Se "
            "implementaron el menú principal, las pantallas de configuración tomadas del Laboratorio 5, la "
            "selección de niveles con desbloqueo progresivo, las escenas de carga, transición, pausa y créditos "
            "y seis niveles jugables con 27 retos, con animaciones mediante Tween y AnimationPlayer y física con "
            "Area2D, StaticBody2D y RigidBody2D. Un script común y un archivo de datos separado permitieron "
            "agregar niveles sin cambiar la mecánica. Las pruebas internas confirmaron el funcionamiento de "
            "todas las pantallas y mecánicas; la evaluación con jugadores se realizará en la ExpoGame Semestral "
            "con la encuesta incluida en los anexos.")
texto_nuevo("Palabras clave:", "Palabras clave: videojuego educativo, seguridad digital, phishing, ciberacoso, "
            "Godot, aprendizaje basado en juegos.")

# =============================================================== 11. REFERENCIAS
_, refs = S.seccion_referencias(doc)
U.insertar_despues(refs[-1],
    pl.referencia("{R:unicef}", "UNICEF. \"Ciberacoso: qué es y cómo detenerlo\". [En línea]. Disponible: "
                  "https://www.unicef.org/es/end-violence/ciberacoso-que-es-y-como-detenerlo"),
    pl.referencia("{R:ftc}", "Comisión Federal de Comercio de los Estados Unidos (FTC). \"Are Public Wi-Fi "
                  "Networks Safe? What You Need To Know\". FTC Consumer Advice, febrero de 2023. [En línea]. "
                  "Disponible: https://consumer.ftc.gov/articles/are-public-wi-fi-networks-safe-what-you-need-know"),
    pl.referencia("{R:nist61}", "NELSON, A., REKHI, S., SOUPPAYA, M. y SCARFONE, K. \"Incident Response "
                  "Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community "
                  "Profile\". NIST Special Publication 800-61 Rev. 3. Gaithersburg: National Institute of "
                  "Standards and Technology, 2025."))
_, refs = S.seccion_referencias(doc)

# =============================================================== 12. ANEXOS Y APÉNDICE
img_alfa = U.clonar(pl.imagen)
img_alfa.find(".//" + qn("a:blip")).set(qn("r:embed"), rid_alfa)
dp = img_alfa.find(".//" + qn("wp:docPr"))
dp.set("id", str(U._siguiente_docpr(doc)))
recom = U.nueva_tabla(pl, tabla("HERRAMIENTAS UTILIZADAS"), "{T:recom}",
                      "RECOMENDACIONES DEL DOCENTE AL PROYECTO 2 Y CAMBIOS REALIZADOS", [
    ["Usar tres opciones por reto en lugar de dos", "Tres opciones con distractores razonables, escritas completas dentro de cada cuadro"],
    ["Cuadros de respuesta menos planos", "Cuadros redondeados con borde del color del mundo y la letra A, B o C en una esquina"],
    ["Contadores a la izquierda, como en el Laboratorio 5", "HUD con botón PAUSA, corazones y contadores de objetos, preguntas, puntos y total"],
    ["Distinguir cada mundo, porque el juego usaba mucho azul", "Paleta propia por mundo para el cielo, los cuadros, los bordes y el HUD"],
    ["Botones sin brillo al pasar el ratón", "Tema visual con el estilo al pasar el ratón igual al normal"],
    ["Un nivel para aprender a jugar y más retos por nivel", "Nivel de ejemplo con 2 retos y cinco retos en cada nivel temático"],
])
U.poner_fila(U.filas(recom[2])[0], ["Recomendación", "Cambio en la versión final"])

encuesta_t = tabla_encuesta
escala = "1     2     3     4     5"
U.llenar_tabla(encuesta_t, [
    ["Entendí cómo se juega sin ayuda.", escala, ""],
    ["Las pistas y las explicaciones me ayudaron a entender mis errores.", escala, ""],
    ["Aprendí algo nuevo sobre seguridad en internet.", escala, ""],
    ["El juego me pareció entretenido.", escala, ""],
    ["Volvería a jugar CyberLand o se lo recomendaría a otra persona.", escala, ""],
    ["¿Qué fue lo que más te gustó del juego?", "Respuesta abierta", ""],
    ["¿Qué cambiarías o qué te costó entender?", "Respuesta abierta", ""],
])
U.poner_fila(U.filas(encuesta_t)[0], ["Afirmación o pregunta", "Respuesta", "Comentario"])
total = sum(int(c.get(qn("w:w"))) for c in encuesta_t.find(qn("w:tblGrid")).findall(qn("w:gridCol")))
U.ajustar_anchos(encuesta_t, [int(total * 0.5), int(total * 0.3), total - int(total * 0.5) - int(total * 0.3)])
a, b = pl.titulos_tabla("{T:encuesta}", "ENCUESTA DE EXPERIENCIA PARA LOS JUGADORES")
sep = U.clonar(tabla("PUNTUACIÓN MÁXIMA POR NIVEL").getnext())

anexos = [
    pl.titulo(1, "12. ANEXOS Y APÉNDICE"),
    pl.titulo(2, "Anexo A. Proyecto 2: versión alfa y recomendaciones del docente"),
    pl.parrafo("El Proyecto 2 {R:12} fue la versión alfa de CyberLand, presentada como demostración jugable "
               "durante el semestre. Incluía la planificación del juego (problema, público, historia, regiones y "
               "formato de reto) y un prototipo del Nivel 1 construido con figuras geométricas, con dos opciones "
               "por reto y la respuesta completa visible al pasar el ratón (Figura {F:alfa}). El docente revisó "
               "esa versión y dio las recomendaciones de la Tabla {T:recom}, que se aplicaron en la versión "
               "final descrita en este trabajo."),
    img_alfa,
    pl.pie_figura("{F:alfa}", "Prototipo del Proyecto 2 en el editor de Godot: cada fila tenía dos opciones "
                              "(OpcionA y OpcionB) y cada nivel, tres retos."),
    *recom,
    pl.titulo(2, "Anexo B. Encuesta para los jugadores de la ExpoGame"),
    pl.parrafo("La encuesta es anónima y se responde al terminar de jugar. Al inicio se anotan la edad, la "
               "carrera o el grado del participante y los niveles que jugó. Las cinco primeras afirmaciones se "
               "responden con una escala de 1 (totalmente en desacuerdo) a 5 (totalmente de acuerdo), y las dos "
               "últimas preguntas son abiertas. Para cada afirmación se calcula el promedio, y las respuestas "
               "abiertas se agrupan por tema."),
    a, b, encuesta_t, sep,
    pl.titulo(2, "Anexo C. Guía de instalación y ejecución"),
    pl.parrafo("El proyecto se entrega como una carpeta de Godot Engine 4.7. Usa el renderizador GL "
               "Compatibility, por lo que funciona en computadoras sin tarjeta gráfica dedicada. Para abrirlo y "
               "jugarlo se siguen estos pasos:"),
    pl.item("Abrir Godot 4.7, elegir Importar y seleccionar el archivo project.godot de la carpeta del proyecto."),
    pl.item("Ejecutar el proyecto con F5. La escena principal es escenas/menus/menu_principal.tscn."),
    pl.item("Jugar con el ratón: clic en el cuadro de la respuesta. La tecla ESC o el botón PAUSA pausan el juego."),
    pl.item("El progreso se guarda en user://progreso.cfg; para empezar de cero se borra ese archivo."),
    pl.item("Para probar la pantalla completa (Opciones > Pantalla > Ampliar) desde el editor se desactiva "
            "Embed Game on Next Play en la pestaña Game, o se usa el ejecutable exportado."),
    pl.item("Las preguntas y respuestas de todos los niveles se editan en scripts/niveles/datos_niveles.gd, sin "
            "tocar la lógica del juego."),
]
U.insertar_despues(refs[-1], *anexos)
for p in anexos[anexos.index(next(x for x in anexos if U.texto(x).startswith("Anexo C"))):]:
    if U.estilo(p) == "ListParagraph":   # rutas largas: alineación a la izquierda para no estirar espacios
        p.find(qn("w:pPr") + "/" + qn("w:jc")).set(qn("w:val"), "left")

# =============================================================== tamaños de pies y títulos de tabla (12 pt)
for p in U.parrafos_cuerpo(doc):
    t = U.texto(p)
    if S.es_pie(p) or (S.es_titulo_tabla(p.getprevious()) if p.getprevious() is not None and p.getprevious().tag == U.W_P else False):
        for r in p.findall(U.W_R):
            rpr = r.find(qn("w:rPr"))
            for tag in ("w:sz", "w:szCs"):
                e = rpr.find(qn(tag)) if rpr is not None else None
                if e is not None:
                    e.set(qn("w:val"), "24")

for tbl in doc.element.body.iter(U.W_TBL):
    U.soltar_filas(tbl)

doc.save(sys.argv[2])
print("Migración aplicada:", sys.argv[2])
