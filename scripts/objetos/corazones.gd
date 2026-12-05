extends Node2D

# --- Variables ---
const LLENO := Color(1, 1, 1, 1)
const VACIO := Color(0.35, 0.35, 0.45, 0.45)


# --- Vidas ---
func set_vidas(vidas: int) -> void:
	var i := 0
	for c in get_children():
		c.modulate = LLENO if i < vidas else VACIO
		i += 1
