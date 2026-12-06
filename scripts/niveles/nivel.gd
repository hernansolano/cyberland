extends Node2D

# script común de los seis niveles. cada escena de nivel solo cambia en el inspector
# el índice, el objeto premio, el nombre del objeto y el mundo (los colores).
# las preguntas no están aquí, se leen de datos_niveles.gd

# --- Variables ---
@export var indice_nivel := 0
@export_enum("ninguno", "dato", "llave", "senal", "antena", "cerradura") var objeto_premio := "ninguno"
@export var nombre_objeto := "Datos"
@export_enum("practica", "rio", "castillo", "ciudad", "bosque", "nucleo") var mundo := "practica"
@export var jefe := ""  # nombre del jefe final (la última amenaza); si está vacío no hay barra de vida

const PUNTOS_RETO := 100
const PUNTOS_COMODIN := 50  # un reto resuelto con comodín vale la mitad
const COLOR_COMODIN := Color("#1d4e89")  # azul de los mensajes de los comodines
const LETRAS := ["A", "B", "C"]

# objetos premio: su escena, lo que vale, desde qué altura aparece sobre el cuadro
# y cuánto se espera antes de que Byte salte (la llave y la cerradura caen desde arriba)
const PREMIOS := {
	"dato": {"escena": preload("res://escenas/objetos/dato.tscn"), "valor": 25, "altura": 62, "espera": 0.35},
	"llave": {"escena": preload("res://escenas/objetos/llave.tscn"), "valor": 50, "altura": 300, "espera": 1.1},
	"senal": {"escena": preload("res://escenas/objetos/senal.tscn"), "valor": 60, "altura": 62, "espera": 0.5},
	"antena": {"escena": preload("res://escenas/objetos/antena.tscn"), "valor": 75, "altura": 62, "espera": 0.6},
	"cerradura": {"escena": preload("res://escenas/objetos/cerradura.tscn"), "valor": 100, "altura": 300, "espera": 1.1},
}

# colores de cada mundo: los del hud y los de los cuadros de respuesta
const MUNDOS := {
	"practica": {
		"hud_fondo": Color(0.118, 0.337, 0.192, 0.94),
		"hud_borde": Color("#c8f7c5"),
		"acento": Color("#ffe27a"),
		"subtitulo": Color("#c8f7c5"),
		"contorno": Color("#123b20"),
		"opcion": {
			"fondo": Color("#1e5631"),
			"borde": Color("#a8e6a1"),
			"letra": Color("#a8e6a1"),
			"letra_texto": Color("#123b20"),
			"bloqueada": Color("#2f6b3f"),
		},
	},
	"rio": {
		"hud_fondo": Color(0.353, 0.122, 0.169, 0.94),
		"hud_borde": Color("#ff9f43"),
		"acento": Color("#ffd166"),
		"subtitulo": Color("#ffc08a"),
		"contorno": Color("#3a1018"),
		"opcion": {
			"fondo": Color("#5a1f2b"),
			"borde": Color("#ff9f43"),
			"letra": Color("#ff9f43"),
			"letra_texto": Color("#3a1018"),
			"bloqueada": Color("#7a3a3f"),
		},
	},
	"castillo": {
		"hud_fondo": Color(0.18, 0.102, 0.278, 0.95),
		"hud_borde": Color("#c9a7ff"),
		"acento": Color("#f2c94c"),
		"subtitulo": Color("#dcc6ff"),
		"contorno": Color("#1a0d2b"),
		"opcion": {
			"fondo": Color("#2e1a47"),
			"borde": Color("#c9a7ff"),
			"letra": Color("#f2c94c"),
			"letra_texto": Color("#2e1a47"),
			"bloqueada": Color("#4a3a5e"),
		},
	},
	"ciudad": {
		"hud_fondo": Color(0.059, 0.2, 0.361, 0.94),
		"hud_borde": Color("#7fd3ff"),
		"acento": Color("#ffd23f"),
		"subtitulo": Color("#bfe6ff"),
		"contorno": Color("#0a1f38"),
		"opcion": {
			"fondo": Color("#12406b"),
			"borde": Color("#7fd3ff"),
			"letra": Color("#ffd23f"),
			"letra_texto": Color("#0a1f38"),
			"bloqueada": Color("#2c5a85"),
		},
	},
	"bosque": {
		"hud_fondo": Color(0.051, 0.2, 0.161, 0.95),
		"hud_borde": Color("#6ef0b4"),
		"acento": Color("#d4ff5c"),
		"subtitulo": Color("#b6f5d8"),
		"contorno": Color("#04170f"),
		"opcion": {
			"fondo": Color("#134a3a"),
			"borde": Color("#6ef0b4"),
			"letra": Color("#d4ff5c"),
			"letra_texto": Color("#0b2a20"),
			"bloqueada": Color("#2a5e4d"),
		},
	},
	"nucleo": {
		"hud_fondo": Color(0.165, 0.118, 0.02, 0.95),
		"hud_borde": Color("#ffcf3f"),
		"acento": Color("#fff1a8"),
		"subtitulo": Color("#ffe8a3"),
		"contorno": Color("#1a1204"),
		"opcion": {
			"fondo": Color("#3a2a08"),
			"borde": Color("#ffcf3f"),
			"letra": Color("#ffcf3f"),
			"letra_texto": Color("#2a1d04"),
			"bloqueada": Color("#5a4a22"),
		},
	},
}

var desafios: Array = []
var vidas := 3
var puntos := 0
var actual := 0  # número del reto en el que vamos (empieza en 0)
var objetos := 0
var bloqueado := false  # evita que se responda mientras Byte salta
var reiniciando := false
var comodin_usado := false  # solo se puede usar un comodín por reto
var respaldo_activo := false  # si está activo, el próximo error no quita corazón
var ganados: Array = []  # comodines que da el nivel al terminarlo
var y_salida := -1080.0
var paleta: Dictionary

# --- Nodos ---
@onready var byte = $Byte
@onready var camara: Camera2D = $Camara
@onready var filas: Array = $Filas.get_children()
@onready var amenazas: Array = $Amenazas.get_children()
@onready var arco = $ArcoSalida
@onready var contenedor_objetos: Node2D = $Objetos
@onready var pausa = $Pausa

@onready var hud: CanvasLayer = $HUD
@onready var corazones = $HUD/Corazones
@onready var lbl_titulo_nivel: Label = $HUD/Titulo
@onready var lbl_puntos: Label = $HUD/PuntosLabel
@onready var lbl_total: Label = $HUD/TotalLabel
@onready var lbl_objetos: Label = $HUD/ObjetosLabel
@onready var lbl_preguntas: Label = $HUD/PreguntasLabel
@onready var panel_pregunta: PanelContainer = $HUD/PanelPregunta
@onready var lbl_mision: Label = $HUD/PanelPregunta/VBox/Mision
@onready var lbl_titulo: Label = $HUD/PanelPregunta/VBox/Titulo
@onready var lbl_pregunta: Label = $HUD/PanelPregunta/VBox/Pregunta
@onready var panel_feedback: PanelContainer = $HUD/PanelFeedback
@onready var lbl_fb_titulo: Label = $HUD/PanelFeedback/VBox/Titulo
@onready var lbl_fb_texto: Label = $HUD/PanelFeedback/VBox/Texto
@onready var panel_final: PanelContainer = $HUD/PanelFinal
@onready var lbl_final_sub: Label = $HUD/PanelFinal/VBox/Subtitulo
@onready var lbl_final: Label = $HUD/PanelFinal/VBox/Resumen
@onready var btn_continuar: Button = $HUD/PanelFinal/VBox/BotonContinuar
@onready var panel_sin_vidas: PanelContainer = $HUD/PanelSinVidas
@onready var vida_jefe: ProgressBar = $HUD/Jefe/Vida
@onready var caja_comodines: VBoxContainer = $HUD/Comodines


# --- Inicio ---
func _ready() -> void:
	add_to_group("nivel")  # así los coleccionables encuentran al nivel para sumar puntos
	get_viewport().physics_object_picking = true  # necesario para poder dar clic a los Area2D
	desafios = DatosNiveles.retos(indice_nivel)
	Juego.nivel_actual = indice_nivel
	paleta = MUNDOS[mundo]

	# todos los cuadros empiezan con "?" y avisan al nivel cuando los eligen
	for fila in filas:
		for o in fila.get_children():
			o.elegida.connect(_on_elegida)
			o.aplicar_paleta(paleta["opcion"])
			o.set_bloqueada()

	# las filas y amenazas de los retos siguientes empiezan invisibles
	for i in range(1, filas.size()):
		filas[i].modulate.a = 0.0
		if i < amenazas.size():
			amenazas[i].modulate.a = 0.0

	# la salida se acomoda según dónde quedó la última fila
	y_salida = filas[filas.size() - 1].position.y - 310.0
	arco.position.y = y_salida - 30.0

	_aplicar_paleta_hud()
	_preparar_jefe()
	panel_final.visible = false
	btn_continuar.pressed.connect(_on_continuar)
	panel_sin_vidas.visible = false
	$HUD/PanelSinVidas/VBox/BotonReintentar.pressed.connect(_reintentar)
	$HUD/Volver.pressed.connect(pausa.alternar)
	# los botones se llaman Lupa, Ayuda y Respaldo; bind le pasa a cada uno su tipo
	for tipo in Juego.comodines:
		caja_comodines.get_node(tipo.capitalize()).pressed.connect(_usar_comodin.bind(tipo))
	var tiene_comodines: bool = Juego.comodines.values().max() > 0  # la columna se ve siempre, aunque esté en cero

	camara.position = _cam_objetivo()
	camara.reset_smoothing()

	_cargar_desafio()
	var hola := "Lee las tres opciones de los cuadros y haz clic en la que creas correcta."
	if tiene_comodines:
		hola += " Si te trabas, usa un comodín."
	else:
		hola += " Al pasar niveles ganas comodines que te ayudan."
	_mostrar_feedback(paleta["hud_fondo"], "¡Hola!", hola)


# la cámara sigue a Byte cuando sube
func _process(_delta: float) -> void:
	camara.position = _cam_objetivo()


func _cam_objetivo() -> Vector2:
	return Vector2(640, byte.position.y - 200)


func puntos_maximos() -> int:
	var valor_objeto: int = PREMIOS[objeto_premio]["valor"] if objeto_premio in PREMIOS else 0
	return desafios.size() * (PUNTOS_RETO + valor_objeto)


# --- HUD ---
# copia el estilo del panel y le cambia los colores (se copia para no afectar a los otros paneles)
func _estilo(panel: Control, fondo: Color, borde: Color) -> StyleBoxFlat:
	var sb: StyleBoxFlat = panel.get_theme_stylebox("panel").duplicate()
	sb.bg_color = fondo
	sb.border_color = borde
	panel.add_theme_stylebox_override("panel", sb)
	return sb


# pinta el hud con los colores del mundo y pone el título y la misión
func _aplicar_paleta_hud() -> void:
	var datos: Dictionary = Juego.niveles[indice_nivel]
	lbl_titulo_nivel.text = ("%s - %s" % [datos["nombre"], datos["region"]]).to_upper()
	lbl_mision.text = datos["mision"]
	_estilo(panel_pregunta, paleta["hud_fondo"], paleta["hud_borde"])
	_estilo(panel_feedback, paleta["hud_fondo"], paleta["hud_borde"])
	_estilo(panel_final, paleta["hud_fondo"], paleta["hud_borde"])
	_estilo(panel_sin_vidas, Color(paleta["hud_fondo"], 1.0), paleta["hud_borde"])
	_estilo($Cartel, paleta["opcion"]["fondo"], paleta["acento"])  # el cartel de INICIO también
	$HUD/PanelSinVidas/VBox/Titulo.add_theme_color_override("font_color", paleta["acento"])
	lbl_mision.add_theme_color_override("font_color", paleta["acento"])
	lbl_titulo.add_theme_color_override("font_color", paleta["subtitulo"])
	lbl_final_sub.add_theme_color_override("font_color", paleta["acento"])
	for l in [lbl_titulo_nivel, lbl_puntos, lbl_total, lbl_objetos, lbl_preguntas, $HUD/Comodines/Titulo]:
		l.add_theme_color_override("font_outline_color", paleta["contorno"])
	# solo se ve el icono del objeto de este nivel (IconoDato, IconoLlave, IconoSenal...)
	for tipo in PREMIOS:
		hud.get_node("Icono" + tipo.capitalize()).visible = tipo == objeto_premio
	var hay_objeto := objeto_premio != "ninguno"
	lbl_objetos.visible = hay_objeto
	# si el nivel no tiene objeto (tutorial), se suben los contadores para no dejar el hueco
	if not hay_objeto:
		for n in ["IconoPregunta", "PreguntasLabel", "IconoPuntos", "PuntosLabel", "IconoTotal", "TotalLabel"]:
			hud.get_node(n).position.y -= 34


# la barra del jefe se ve desde el inicio y tiene una "vida" por cada reto
func _preparar_jefe() -> void:
	$HUD/Jefe.visible = jefe != ""
	$HUD/Jefe/Nombre.text = jefe.to_upper()
	vida_jefe.max_value = desafios.size()
	vida_jefe.value = desafios.size()


func _actualizar_hud() -> void:
	corazones.set_vidas(vidas)
	lbl_preguntas.text = "Preguntas: %d / %d" % [actual, desafios.size()]
	lbl_puntos.text = "Puntos: %d" % puntos
	lbl_total.text = "Total: %d" % Juego.total_con(indice_nivel, puntos)
	lbl_objetos.text = "%s: %d / %d" % [nombre_objeto, objetos, desafios.size()]


# --- Retos ---
# pone el texto del reto actual en su fila de cuadros y en el panel de la pregunta
func _cargar_desafio() -> void:
	var d: Dictionary = desafios[actual]
	var ops: Array = filas[actual].get_children()
	for j in ops.size():
		ops[j].activar(d["opciones"][j], LETRAS[j], j == d["correcta"])
	_mostrar_fila(actual)
	# la amenaza de esta fila intenta engañarte con su frase
	if actual < amenazas.size():
		amenazas[actual].decir(d["trampa"], 4.0)
	lbl_titulo.text = d["titulo"]
	lbl_pregunta.text = d["pregunta"]
	comodin_usado = false
	respaldo_activo = false
	_actualizar_hud()
	_actualizar_comodines()


# hace aparecer poco a poco la fila y su amenaza
func _mostrar_fila(i: int) -> void:
	var nodos: Array = [filas[i]]
	if i < amenazas.size():
		nodos.append(amenazas[i])
	for n in nodos:
		if n.modulate.a < 1.0:
			create_tween().tween_property(n, "modulate:a", 1.0, 0.4)


# --- Respuestas ---
# llega por la señal "elegida" del cuadro al que se le dio clic
func _on_elegida(o) -> void:
	if bloqueado or o.estado != "activa":
		return
	if o.es_correcta:
		_acierto(o)
	else:
		_error(o)


# respuesta mala: la amenaza embiste, el cuadro desaparece y se pierde un corazón
func _error(o) -> void:
	if actual < amenazas.size():
		amenazas[actual].atacar(o.global_position)
	o.fallar()
	Musica.efecto("error")
	byte.sacudir()
	if respaldo_activo:
		# el respaldo se gasta y esta vez no se pierde el corazón
		respaldo_activo = false
		_mostrar_feedback(COLOR_COMODIN, "¡Tu respaldo te protegió!", desafios[actual]["mal"])
		return
	vidas -= 1
	_actualizar_hud()
	if vidas <= 0:
		_sin_vidas()
		return
	_mostrar_feedback(Color("#9d0208"), "Esa no era (-1 corazón)", desafios[actual]["mal"])


# respuesta buena: suma puntos, la amenaza huye, sale el objeto y Byte salta al cuadro
func _acierto(o) -> void:
	bloqueado = true
	var d: Dictionary = desafios[actual]
	for x in filas[actual].get_children():
		if x != o and x.estado == "activa":
			x.marcar_inactiva()
	o.marcar_correcta()
	Musica.efecto("acierto")
	_actualizar_comodines()  # se apagan mientras Byte salta
	var ganancia := PUNTOS_COMODIN if comodin_usado else PUNTOS_RETO
	puntos += ganancia
	var ultimo := actual == desafios.size() - 1
	if actual < amenazas.size():
		if jefe != "" and ultimo:
			amenazas[actual].caer()  # al jefe se le vence en el último reto
		else:
			amenazas[actual].huir()
	if jefe != "":
		# cada acierto le quita una vida al jefe
		create_tween().tween_property(vida_jefe, "value", desafios.size() - actual - 1, 0.4)
	_mostrar_feedback(Color("#1b7f5a"), "¡Correcto! +%d" % ganancia, d["bien"])

	if objeto_premio in PREMIOS:
		var premio: Dictionary = PREMIOS[objeto_premio]
		_soltar_objeto(premio["escena"], o.global_position + Vector2(0, -premio["altura"]))
		await get_tree().create_timer(premio["espera"]).timeout  # se espera a que el objeto aparezca o caiga

	await _saltar(o.global_position)
	actual += 1
	_actualizar_hud()
	if actual < desafios.size():
		bloqueado = false
		_cargar_desafio()
	else:
		_ir_a_salida()


# --- Comodines ---
# pone la cantidad en cada botón y los apaga si no quedan, si ya se usó uno en este reto o si Byte está saltando
func _actualizar_comodines() -> void:
	for tipo in Juego.comodines:
		var b: Button = caja_comodines.get_node(tipo.capitalize())
		var cantidad: int = Juego.comodines[tipo]
		b.text = "%s (%d)" % [Juego.NOMBRES_COMODIN[tipo], cantidad]
		b.disabled = cantidad <= 0 or comodin_usado or bloqueado


# cada comodín representa algo que también enseña el juego:
# lupa = revisar con calma, pedir ayuda = contarle a un adulto, respaldo = tener copias de seguridad
func _usar_comodin(tipo: String) -> void:
	if bloqueado or comodin_usado or Juego.comodines[tipo] <= 0:
		return
	match tipo:
		"lupa":
			# quita al azar una de las opciones malas que siguen en pie
			var malas: Array = filas[actual].get_children().filter(func(o): return o.estado == "activa" and not o.es_correcta)
			if malas.is_empty():
				return
			malas.pick_random().descartar()
			_mostrar_feedback(COLOR_COMODIN, "Usaste la lupa", "Revisaste con calma y descartaste una opción falsa.")
		"ayuda":
			_mostrar_feedback(COLOR_COMODIN, "Un adulto de confianza te dice:", desafios[actual]["ayuda"])
		"respaldo":
			respaldo_activo = true
			_mostrar_feedback(COLOR_COMODIN, "Respaldo listo",
				"Si te equivocas en este reto, tu respaldo te protege y no pierdes un corazón.")
	comodin_usado = true
	Musica.efecto("comodin")
	Juego.usar_comodin(tipo)
	_actualizar_comodines()


# --- Objetos ---
func _soltar_objeto(escena: PackedScene, pos: Vector2) -> void:
	var obj = escena.instantiate()
	obj.position = pos
	contenedor_objetos.add_child(obj)


# la llama coleccionable.gd cuando Byte toca el objeto
func recoger(_tipo: String, valor: int) -> void:
	objetos += 1
	puntos += valor
	Musica.efecto("recoger")
	_actualizar_hud()


# --- Movimiento ---
# salto de Byte: va en línea recta hacia el destino y el seno le da la curva hacia arriba
func _saltar(destino: Vector2, altura := 70.0, duracion := 0.9) -> void:
	var inicio: Vector2 = byte.position
	var tw := create_tween()
	tw.tween_method(func(t: float) -> void:
		byte.position = inicio.lerp(destino, t) + Vector2(0, -sin(t * PI) * altura),
		0.0, 1.0, duracion).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await tw.finished
	byte.aterrizar()


# --- Final ---
# después del último reto: se abre el arco, Byte salta a la salida y sale el resumen
func _ir_a_salida() -> void:
	arco.abrir()
	panel_pregunta.visible = false
	await get_tree().create_timer(0.6).timeout
	await _saltar(Vector2(640, y_salida), 90.0, 1.1)
	byte.celebrar()
	panel_feedback.visible = false
	lbl_final_sub.text = Juego.niveles[indice_nivel]["region"]
	var extra := ""
	if objeto_premio != "ninguno":
		var recogidos := "recogidos" if objeto_premio == "dato" else "recogidas"
		extra = "\n%s %s: %d / %d" % [nombre_objeto, recogidos, objetos, desafios.size()]
	# comodines de premio (solo la primera vez que se pasa el nivel)
	ganados = Juego.comodines_del_nivel(indice_nivel, vidas == 3)
	var premio := ""
	if not ganados.is_empty():
		var nombres := PackedStringArray(ganados.map(func(c): return Juego.NOMBRES_COMODIN[c]))
		premio = "\nComodines ganados: %s" % ", ".join(nombres)
	lbl_final.text = "Retos completados: %d / %d\nCorazones: %d%s\nPuntos: %d / %d\nTotal acumulado: %d%s\n\n%s" % [
		desafios.size(), desafios.size(), vidas, extra, puntos, puntos_maximos(),
		Juego.total_con(indice_nivel, puntos), premio, Juego.niveles[indice_nivel]["mensaje"]]
	panel_final.visible = true


func _on_continuar() -> void:
	Juego.completar_nivel(indice_nivel, puntos, ganados)


# --- Sin vidas ---
# pausa el juego, muestra el aviso y a los 3 segundos reinicia el nivel solo
func _sin_vidas() -> void:
	bloqueado = true
	panel_feedback.visible = false
	pausa.process_mode = Node.PROCESS_MODE_DISABLED  # que no se pueda abrir la pausa encima del aviso
	$HUD/Volver.disabled = true
	panel_sin_vidas.visible = true
	get_tree().paused = true
	await get_tree().create_timer(3.0, true).timeout  # el true hace que el timer corra aunque esté en pausa
	_reintentar()


# puede llegar por el botón o por el timer, por eso se revisa que no se llame dos veces
func _reintentar() -> void:
	if reiniciando:
		return
	reiniciando = true
	get_tree().paused = false
	get_tree().reload_current_scene()


func _mostrar_feedback(color: Color, titulo: String, texto: String) -> void:
	var sb: StyleBoxFlat = panel_feedback.get_theme_stylebox("panel")
	sb.bg_color = color
	lbl_fb_titulo.text = titulo
	lbl_fb_texto.text = texto
	panel_feedback.visible = true
