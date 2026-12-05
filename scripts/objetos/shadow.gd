extends Node2D

# --- Variables ---
@export var nombre := "Shadow"

@onready var cuerpo: Node2D = $Cuerpo
var t := randf() * 5.0
var atacando := false


# --- Inicio ---
func _ready() -> void:
	$Nombre.text = nombre


# --- Movimiento ---
func _process(delta: float) -> void:
	t += delta
	cuerpo.position.y = sin(t * 2.0) * 6.0
	cuerpo.scale.x = 1.0 + sin(t * 3.0) * 0.05
	cuerpo.modulate.a = 0.75 + sin(t * 1.7) * 0.2
	$Cuerpo/Burbuja.visible = fmod(t, 2.4) < 1.4


# --- Reacciones ---
func atacar(objetivo: Vector2) -> void:
	if atacando:
		return
	atacando = true
	var inicio := position
	var destino := inicio + (objetivo - global_position).normalized() * 60.0
	var tw := create_tween()
	tw.tween_property(self, "position", destino, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(self, "scale", Vector2(1.25, 1.25), 0.18)
	tw.tween_property(self, "position", inicio, 0.35).set_trans(Tween.TRANS_SINE)
	tw.parallel().tween_property(self, "scale", Vector2.ONE, 0.35)
	await tw.finished
	atacando = false


func huir() -> void:
	var tw := create_tween().set_parallel(true)
	tw.tween_property(self, "position:x", position.x - 260, 0.9)
	tw.tween_property(self, "modulate:a", 0.0, 0.9)
	tw.tween_property(self, "scale", Vector2(0.4, 0.4), 0.9)
