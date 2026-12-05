extends Node2D

# arco de salida al final del nivel


# --- Apertura ---
# los pilares se pintan de celeste y el candado sube mientras desaparece
func abrir() -> void:
	for n in ["PilarIzq", "PilarDer", "Dintel"]:
		create_tween().tween_property(get_node(n), "color", Color("#7df9ff"), 0.5)
	var candado := $Candado
	var tw := create_tween().set_parallel(true)
	tw.tween_property(candado, "position:y", candado.position.y - 40, 0.5)
	tw.tween_property(candado, "modulate:a", 0.0, 0.5)
