extends Node2D

# --- Variables ---
@export var nombre := "Error"

@onready var cuerpo: Node2D = $Cuerpo
var t := randf() * 5.0
var atacando := false
var huyendo := false


# --- Inicio ---
func _ready() -> void:
	$Nombre.text = nombre


# --- Movimiento ---
func _process(delta: float) -> void:
	t += delta
	if huyendo:
		return
	cuerpo.position.y = sin(t * 2.6) * 5.0
	cuerpo.rotation = sin(t * 12.0) * 0.08 if fmod(t, 1.6) < 0.2 else 0.0
	$Cuerpo/Brillo.modulate.a = 0.5 + sin(t * 4.0) * 0.4


# --- Reacciones ---
func atacar(objetivo: Vector2) -> void:
	if atacando:
		return
	atacando = true
	var inicio := position
	var destino := inicio + (objetivo - global_position).normalized() * 60.0
	var tw := create_tween()
	tw.tween_property(self, "position", destino, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(self, "modulate", Color(1.8, 0.5, 0.5), 0.18)
	tw.tween_property(self, "position", inicio, 0.35).set_trans(Tween.TRANS_SINE)
	tw.parallel().tween_property(self, "modulate", Color.WHITE, 0.35)
	await tw.finished
	atacando = false


func huir() -> void:
	huyendo = true
	var tw := create_tween().set_parallel(true)
	tw.tween_property(cuerpo, "rotation", -TAU, 0.9)
	tw.tween_property(self, "position:x", position.x - 260, 0.9)
	tw.tween_property(self, "modulate:a", 0.0, 0.9)
