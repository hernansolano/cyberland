extends Control

# menú de opciones: lleva a volumen o a pantalla y deja reiniciar el progreso (sirve para la demo)

# --- Botones ---
func _on_volumen_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/volumen.tscn")


func _on_pantalla_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/pantalla.tscn")


# primero pregunta, porque borrar el progreso no se puede deshacer
func _on_reiniciar_pressed() -> void:
	$Confirmar.popup_centered()


func _on_confirmar_confirmed() -> void:
	Juego.reiniciar_progreso()
	var boton: Button = $Botones/Reiniciar
	boton.text = "¡PROGRESO BORRADO!"
	await get_tree().create_timer(1.5).timeout
	boton.text = "REINICIAR PROGRESO"


func _on_atras_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/menu_principal.tscn")
