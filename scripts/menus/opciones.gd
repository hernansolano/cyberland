extends Control

# menú de opciones: solo lleva a volumen o a pantalla

# --- Botones ---
func _on_volumen_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/volumen.tscn")


func _on_pantalla_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/pantalla.tscn")


func _on_atras_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/menu_principal.tscn")
