extends CanvasLayer

# --- Variables ---
@onready var panel: Control = $Fondo
@onready var slider: HSlider = $Fondo/Panel/VBox/Volumen


# --- Inicio ---
func _ready() -> void:
	panel.visible = false
	slider.value = db_to_linear(AudioServer.get_bus_volume_db(0)) if not AudioServer.is_bus_mute(0) else 0.0
	slider.value_changed.connect(_on_volumen_cambiado)


# --- Pausa ---
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pausa"):
		alternar()


func alternar() -> void:
	panel.visible = not panel.visible
	get_tree().paused = panel.visible


# --- Botones ---
func _on_continuar_pressed() -> void:
	alternar()


func _on_reiniciar_pressed() -> void:
	get_tree().paused = false
	get_tree().reload_current_scene()


func _on_menu_pressed() -> void:
	get_tree().paused = false
	get_tree().change_scene_to_file(Juego.ESCENA_SELECCION)


# --- Volumen ---
func _on_volumen_cambiado(v: float) -> void:
	AudioServer.set_bus_mute(0, v <= 0.01)
	if v > 0.01:
		AudioServer.set_bus_volume_db(0, linear_to_db(v))
