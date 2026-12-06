extends Area2D

# cuadro de respuesta (A, B o C). cuando le dan clic avisa al nivel con la señal "elegida".
# estados: bloqueada (muestra "?"), activa, correcta (verde con ✓), fallida (roja con ✗),
# inactiva (gris) y descartada (desaparece)

# --- Señales ---
signal elegida(opcion)

# --- Variables ---
@export var letra := "A"

@onready var fondo: Panel = $Fondo
@onready var texto: Label = $Texto
@onready var insignia: Panel = $Letra
@onready var lbl_letra: Label = $Letra/Texto

var texto_opcion := "Opción"
var es_correcta := false
var estado := "activa"
var estilo: StyleBoxFlat
var estilo_letra: StyleBoxFlat
var encima := false  # si el ratón está sobre el cuadro
var paleta := {}  # colores del mundo, los manda el nivel con aplicar_paleta()


# --- Inicio ---
func _ready() -> void:
	# cada cuadro usa su propia copia del estilo para poder pintarlo sin cambiar los demás
	estilo = fondo.get_theme_stylebox("panel").duplicate()
	fondo.add_theme_stylebox_override("panel", estilo)
	estilo_letra = insignia.get_theme_stylebox("panel").duplicate()
	insignia.add_theme_stylebox_override("panel", estilo_letra)
	mouse_entered.connect(_on_enter)
	mouse_exited.connect(_on_exit)


func aplicar_paleta(p: Dictionary) -> void:
	paleta = p
	_refrescar()


# --- Estados ---
func set_bloqueada() -> void:
	estado = "bloqueada"
	_refrescar()


# le pone el texto del reto y lo deja listo para elegirlo
func activar(t: String, l: String, ok: bool) -> void:
	texto_opcion = t
	letra = l
	es_correcta = ok
	estado = "activa"
	modulate = Color.WHITE
	scale = Vector2.ONE
	input_pickable = true
	$Tapa/Colision.set_deferred("disabled", false)
	show()
	_refrescar()


# vuelve a pintar el cuadro según su estado
func _refrescar() -> void:
	if estilo == null or paleta.is_empty():
		return
	var bg: Color = paleta["fondo"]
	var borde: Color = paleta["borde"]
	var color_letra: Color = paleta["letra"]
	var ancho := 5
	texto.text = texto_opcion
	texto.add_theme_color_override("font_color", Color.WHITE)
	texto.add_theme_font_size_override("font_size", 17 if texto_opcion.length() > 60 else 19)  # letra más chica si el texto es largo
	lbl_letra.text = letra
	lbl_letra.add_theme_color_override("font_color", paleta["letra_texto"])
	insignia.visible = true
	match estado:
		"bloqueada":
			bg = paleta["bloqueada"]
			borde = Color(paleta["borde"], 0.45)
			texto.text = "?"
			texto.add_theme_color_override("font_color", Color(1, 1, 1, 0.8))
			texto.add_theme_font_size_override("font_size", 46)
			insignia.visible = false
		"correcta":
			bg = Color("#17633f")
			borde = Color("#9cf0b0")
			color_letra = Color("#9cf0b0")
			lbl_letra.text = "✓"  # la marca no depende solo del color
		"fallida":
			bg = Color("#7a1020")
			borde = Color("#ff8a8a")
			color_letra = Color("#ff8a8a")
			lbl_letra.text = "✗"
		"inactiva":
			bg = Color("#3a3a42")
			borde = Color("#8a8a94")
			color_letra = Color("#8a8a94")
		_:
			if encima:
				ancho = 7  # al pasar el ratón solo se engruesa el borde
	estilo.bg_color = bg
	estilo.border_color = borde
	estilo.set_border_width_all(ancho)
	estilo_letra.bg_color = color_letra


# --- Ratón ---
func _on_enter() -> void:
	if estado != "activa":
		return
	encima = true
	_refrescar()


func _on_exit() -> void:
	if not encima:
		return
	encima = false
	_refrescar()


# detecta el clic izquierdo sobre el cuadro
func _input_event(_viewport: Viewport, event: InputEvent, _shape_idx: int) -> void:
	if estado == "activa" and event is InputEventMouseButton \
			and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		elegida.emit(self)


# --- Respuestas ---
# respuesta equivocada: el cuadro se pone rojo con una ✗, tiembla y después se va
func fallar() -> void:
	estado = "fallida"
	encima = false
	input_pickable = false
	$Tapa/Colision.set_deferred("disabled", true)
	_refrescar()
	var x0 := position.x
	var tw := create_tween()
	for d in [-12, 12, -8, 8, 0]:
		tw.tween_property(self, "position:x", x0 + d, 0.05)
	tw.tween_interval(0.7)
	tw.tween_property(self, "modulate:a", 0.0, 0.4)
	tw.tween_callback(hide)


# la Lupa quita una opción: el cuadro se encoge, se desvanece y se le quita la tapa física
func descartar() -> void:
	estado = "descartada"
	encima = false
	input_pickable = false
	$Tapa/Colision.set_deferred("disabled", true)
	var tw := create_tween().set_parallel(true)
	tw.tween_property(self, "modulate:a", 0.0, 0.5)
	tw.tween_property(self, "scale", Vector2(0.4, 0.4), 0.5)
	tw.chain().tween_callback(hide)


# deja el cuadro quieto en su nuevo estado ("correcta" o "inactiva")
func _cerrar(nuevo_estado: String) -> void:
	estado = nuevo_estado
	encima = false
	scale = Vector2.ONE
	input_pickable = false
	_refrescar()


func marcar_correcta() -> void:
	_cerrar("correcta")


func marcar_inactiva() -> void:
	modulate.a = 0.5
	_cerrar("inactiva")
