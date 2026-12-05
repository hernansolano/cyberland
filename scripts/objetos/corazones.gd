extends Node2D

# los 3 corazones del hud. los que ya se perdieron se ven grises y transparentes

# --- Variables ---
const LLENO := Color(1, 1, 1, 1)
const VACIO := Color(0.35, 0.35, 0.45, 0.45)


# --- Vidas ---
func set_vidas(vidas: int) -> void:
	for i in get_child_count():
		get_child(i).modulate = LLENO if i < vidas else VACIO
