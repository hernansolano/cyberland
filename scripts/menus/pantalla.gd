extends Control

# opciones de pantalla: completa o en ventana

# --- Botones ---
func _on_ampliar_pressed() -> void:
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)

func _on_minimizar_pressed() -> void:
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)

func _on_atras_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/opciones.tscn")
