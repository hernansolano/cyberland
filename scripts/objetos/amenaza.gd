class_name Amenaza
extends Node2D

# script base de todas las amenazas (phish, glitch, shadow, clon y error).
# aquí va lo que todas hacen igual: embestir cuando fallas y huir cuando aciertas.
# cada amenaza solo agrega en su script su forma de moverse.

# --- Variables ---
var color_ataque := Color.WHITE  # color que toma al embestir (blanco = no cambia)
var escala_ataque := 1.0  # cuánto crece al embestir (1 = no crece)
var t := randf() * 5.0  # tiempo para las animaciones; empieza al azar para que no se muevan todas igual
var atacando := false


# --- Reacciones ---
# se lanza hacia el cuadro equivocado y regresa a su sitio
func atacar(objetivo: Vector2) -> void:
	if atacando:
		return
	atacando = true
	var inicio := position
	var escala := scale
	# solo avanza 60 px hacia el cuadro para no taparle el texto
	var destino := inicio + (objetivo - global_position).normalized() * 60.0
	var tw := create_tween()
	tw.tween_property(self, "position", destino, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(self, "modulate", color_ataque, 0.18)
	tw.parallel().tween_property(self, "scale", escala * escala_ataque, 0.18)
	tw.tween_property(self, "position", inicio, 0.35).set_trans(Tween.TRANS_SINE)
	tw.parallel().tween_property(self, "modulate", Color.WHITE, 0.35)
	tw.parallel().tween_property(self, "scale", escala, 0.35)
	await tw.finished
	atacando = false


# se va hacia la izquierda mientras se desvanece
func huir() -> void:
	var tw := create_tween().set_parallel(true)
	tw.tween_property(self, "position:x", position.x - 260, 0.9)
	tw.tween_property(self, "modulate:a", 0.0, 0.9)
