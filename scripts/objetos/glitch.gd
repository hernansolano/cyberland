extends Node2D

# --- Variables ---
@onready var cuerpo: Node2D = $Cuerpo
var t := randf() * 5.0
var atacando := false


# --- Movimiento ---
func _process(delta: float) -> void:
	t += delta
	cuerpo.position.y = sin(t * 2.5) * 5.0
	cuerpo.position.x = sin(t * 9.0) * 2.0 if fmod(t, 1.4) < 0.25 else 0.0
	cuerpo.modulate.a = 0.55 if fmod(t, 0.9) < 0.08 else 1.0


# --- Reacciones ---
func atacar(objetivo: Vector2) -> void:
	if atacando:
		return
	atacando = true
	var inicio := position
	var destino := inicio + (objetivo - global_position).normalized() * 60.0
	var tw := create_tween()
	tw.tween_property(self, "position", destino, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(self, "modulate", Color(1.6, 0.6, 0.6), 0.18)
	tw.tween_property(self, "position", inicio, 0.35).set_trans(Tween.TRANS_SINE)
	tw.parallel().tween_property(self, "modulate", Color.WHITE, 0.35)
	await tw.finished
	atacando = false


func huir() -> void:
	var tw := create_tween().set_parallel(true)
	tw.tween_property(self, "position:x", position.x - 260, 0.9)
	tw.tween_property(self, "modulate:a", 0.0, 0.9)
