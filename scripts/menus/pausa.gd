extends CanvasLayer

# menú de pausa de los niveles. en la escena tiene process_mode en "Always",
# así sigue funcionando aunque el resto del juego esté pausado

# --- Variables ---
@onready var panel: Control = $Fondo
@onready var slider: HSlider = $Fondo/Panel/VBox/Volumen


# --- Inicio ---
func _ready() -> void:
	panel.visible = false
	slider.value = Juego.volumen()
	slider.value_changed.connect(Juego.poner_volumen)


# --- Pausa ---
# la acción "pausa" es la tecla ESC (está en Proyecto > Mapa de entrada)
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pausa"):
		alternar()


# abre o cierra la pausa (también la usa el botón PAUSA del hud)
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
