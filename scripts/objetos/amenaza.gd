class_name Amenaza
extends Node2D

# script base de todas las amenazas (phish, glitch, shadow, clon y error).
# aquí va lo que todas hacen igual: hablar con su globo, parpadear, embestir cuando fallas,
# huir cuando aciertas y explicar su truco cuando le dan clic.
# cada amenaza solo agrega en su script su forma de moverse.

# --- Variables ---
const ANTES_DE_HUIR := 0.6  # lo que dura el destello y el temblor antes de irse

var tipo := ""  # qué amenaza es; con eso se buscan sus frases en DatosNiveles.AMENAZAS
var ojos: Array = []  # nodos que se cierran al parpadear (si no tiene ojos se deja vacío)
var color_ataque := Color.WHITE  # color que toma al embestir (blanco = no cambia)
var escala_ataque := 1.0  # cuánto crece al embestir (1 = no crece)
var t := randf() * 5.0  # tiempo para las animaciones; empieza al azar para que no se muevan todas igual
var atacando := false
var huyendo := false
var frases: Dictionary


# --- Inicio ---
# cada amenaza llama a este _ready con super() después de poner su tipo, sus ojos y sus colores
func _ready() -> void:
	frases = DatosNiveles.AMENAZAS[tipo]
	$Zona.mouse_entered.connect(_on_zona_encima)
	$Zona.input_event.connect(_on_zona_input)
	_parpadear()


# --- Globo ---
func decir(frase: String, segundos := 3.0) -> void:
	$Globo.mostrar(frase, segundos)


# --- Clic y ratón ---
# solo reacciona si ya se ve (su fila está activa) y no se está yendo
func _puede_reaccionar() -> bool:
	return modulate.a > 0.9 and not huyendo


# al pasar el ratón da un brinquito
func _on_zona_encima() -> void:
	if not _puede_reaccionar() or atacando:
		return
	var tw := create_tween()
	tw.tween_property(self, "rotation", 0.15, 0.08)
	tw.tween_property(self, "rotation", -0.15, 0.08)
	tw.tween_property(self, "rotation", 0.0, 0.08)


# al darle clic explica cómo engaña
func _on_zona_input(_viewport: Node, event: InputEvent, _shape_idx: int) -> void:
	if _puede_reaccionar() and event is InputEventMouseButton \
			and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		decir(frases["truco"], 5.0)


# --- Parpadeo ---
# cada 3 segundos aplasta los ojos un instante, como si parpadeara
func _parpadear() -> void:
	if ojos.is_empty():
		return
	var tw := create_tween().set_loops()  # set_loops() sin número = se repite siempre
	tw.tween_interval(randf_range(2.5, 3.5))
	tw.tween_callback(_cerrar_ojos.bind(0.15))
	tw.tween_interval(0.12)
	tw.tween_callback(_cerrar_ojos.bind(1.0))


func _cerrar_ojos(alto: float) -> void:
	for ojo in ojos:
		ojo.scale.y = alto


# --- Reacciones ---
# se echa un poco para atrás, se lanza hacia el cuadro equivocado y regresa a su sitio
func atacar(objetivo: Vector2) -> void:
	if atacando:
		return
	atacando = true
	decir(frases["burlas"].pick_random())
	var inicio := position
	var escala := scale
	var direccion := (objetivo - global_position).normalized()
	var tw := create_tween()
	tw.tween_property(self, "position", inicio - direccion * 15.0, 0.12)  # toma impulso
	# solo avanza 60 px hacia el cuadro para no taparle el texto
	tw.tween_property(self, "position", inicio + direccion * 60.0, 0.15).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(self, "modulate", color_ataque, 0.15)
	tw.parallel().tween_property(self, "scale", escala * escala_ataque, 0.15)
	tw.tween_property(self, "position", inicio, 0.35).set_trans(Tween.TRANS_SINE)
	tw.parallel().tween_property(self, "modulate", Color.WHITE, 0.35)
	tw.parallel().tween_property(self, "scale", escala, 0.35)
	await tw.finished
	atacando = false


# destello blanco y temblor, como cuando a alguien lo descubren
func _descubierta(frase: String) -> Tween:
	huyendo = true
	decir(frase, 2.0)
	var x := position.x
	var tw := create_tween()
	tw.tween_property(self, "modulate", Color(2, 2, 2), 0.08)  # más de 1 = más brillante que normal
	tw.tween_property(self, "modulate", Color.WHITE, 0.12)
	for i in 3:
		tw.tween_property(self, "position:x", x - 6, 0.04)
		tw.tween_property(self, "position:x", x + 6, 0.04)
	tw.tween_property(self, "position:x", x, 0.04)
	tw.tween_interval(0.12)
	return tw


# cuando aciertas: la descubren y se va hacia la izquierda mientras se desvanece
func huir() -> void:
	var tw := _descubierta(frases["derrotas"].pick_random())
	tw.tween_property(self, "position:x", position.x - 260, 0.9)
	tw.parallel().tween_property(self, "modulate:a", 0.0, 0.9)


# para el jefe final: en vez de huir, se cae, se encoge y desaparece
func caer() -> void:
	var tw := _descubierta(frases.get("final", frases["derrotas"][0]))
	tw.tween_property(self, "position:y", position.y + 120, 1.0).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.parallel().tween_property(self, "scale", scale * 0.5, 1.0)
	tw.parallel().tween_property(self, "modulate:a", 0.0, 1.0)
