extends Control

# menú principal. los botones se conectan desde la escena (pestaña Nodos > Señales)


# --- Inicio ---
# los botones entran desde abajo apareciendo poco a poco
func _ready() -> void:
	var botones := $Botones
	botones.modulate.a = 0.0
	botones.position.y += 30
	var tw := create_tween().set_parallel(true)
	tw.tween_property(botones, "modulate:a", 1.0, 0.6)
	tw.tween_property(botones, "position:y", botones.position.y - 30, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


# --- Botones ---
func _on_jugar_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/seleccion_niveles.tscn")


func _on_opciones_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/opciones.tscn")


func _on_creditos_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/creditos.tscn")


func _on_salir_pressed() -> void:
	get_tree().quit()
