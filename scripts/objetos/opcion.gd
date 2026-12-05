extends Area2D

# --- Señales ---
signal elegida(opcion)

# --- Variables ---
@export var texto_opcion := "Opción"
@export var letra := "A"
@export var es_correcta := false
@export_enum("bloqueada", "activa", "correcta", "inactiva") var estado := "activa"

@onready var fondo: Panel = $Fondo
@onready var texto: Label = $Texto
@onready var insignia: Panel = $Letra
@onready var lbl_letra: Label = $Letra/Texto

var estilo: StyleBoxFlat
var estilo_letra: StyleBoxFlat
var encima := false
var paleta := {
	"fondo": Color("#1e5631"),
	"borde": Color("#a8e6a1"),
	"texto": Color.WHITE,
	"letra": Color("#a8e6a1"),
	"letra_texto": Color("#123b20"),
	"bloqueada": Color("#2f6b3f"),
}


# --- Inicio ---
func _ready() -> void:
	estilo = fondo.get_theme_stylebox("panel").duplicate()
	fondo.add_theme_stylebox_override("panel", estilo)
	estilo_letra = insignia.get_theme_stylebox("panel").duplicate()
	insignia.add_theme_stylebox_override("panel", estilo_letra)
	mouse_entered.connect(_on_enter)
	mouse_exited.connect(_on_exit)
	_refrescar()


func aplicar_paleta(p: Dictionary) -> void:
	paleta = p
	_refrescar()


# --- Estados ---
func set_bloqueada() -> void:
	estado = "bloqueada"
	_refrescar()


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


func _refrescar() -> void:
	if estilo == null:
		return
	var bg: Color = paleta["fondo"]
	var borde: Color = paleta["borde"]
	var color_letra: Color = paleta["letra"]
	var ancho := 5
	texto.text = texto_opcion
	texto.add_theme_color_override("font_color", paleta["texto"])
	texto.add_theme_font_size_override("font_size", 17 if texto_opcion.length() > 60 else 19)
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
		"inactiva":
			bg = Color("#3a3a42")
			borde = Color("#8a8a94")
			color_letra = Color("#8a8a94")
		_:
			if encima:
				ancho = 7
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


func _input_event(_viewport: Viewport, event: InputEvent, _shape_idx: int) -> void:
	if estado == "activa" and event is InputEventMouseButton \
			and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		elegida.emit(self)


# --- Respuestas ---
func descartar() -> void:
	estado = "descartada"
	encima = false
	input_pickable = false
	$Tapa/Colision.set_deferred("disabled", true)
	var tw := create_tween().set_parallel(true)
	tw.tween_property(self, "modulate:a", 0.0, 0.5)
	tw.tween_property(self, "scale", Vector2(0.4, 0.4), 0.5)
	tw.chain().tween_callback(hide)


func marcar_correcta() -> void:
	estado = "correcta"
	encima = false
	scale = Vector2.ONE
	input_pickable = false
	_refrescar()


func marcar_inactiva() -> void:
	estado = "inactiva"
	encima = false
	scale = Vector2.ONE
	input_pickable = false
	modulate.a = 0.5
	_refrescar()
