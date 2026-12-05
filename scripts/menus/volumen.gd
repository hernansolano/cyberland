extends Control

# --- Variables ---
@onready var texto: Label = $Botones/VolumenTexto
@onready var barra: ProgressBar = $Botones/Barra
var volumen := 1.0


# --- Inicio ---
func _ready() -> void:
	volumen = db_to_linear(AudioServer.get_bus_volume_db(0))
	if AudioServer.is_bus_mute(0):
		volumen = 0.0
	actualizar_texto()


# --- Botones ---
func _on_subir_pressed() -> void:
	volumen = min(volumen + 0.1, 1.0)
	aplicar_volumen()


func _on_bajar_pressed() -> void:
	volumen = max(volumen - 0.1, 0.0)
	aplicar_volumen()


func _on_atras_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/opciones.tscn")


# --- Volumen ---
func aplicar_volumen() -> void:
	AudioServer.set_bus_mute(0, volumen <= 0.01)
	if volumen > 0.01:
		AudioServer.set_bus_volume_db(0, linear_to_db(volumen))
	actualizar_texto()


func actualizar_texto() -> void:
	texto.text = "VOLUMEN: " + str(int(round(volumen * 100))) + "%"
	barra.value = volumen
