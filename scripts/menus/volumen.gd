extends Control

# pantalla de volumen: los botones suben o bajan de 10 en 10 %

# --- Variables ---
@onready var texto: Label = $Botones/VolumenTexto
@onready var barra: ProgressBar = $Botones/Barra
var volumen := 1.0


# --- Inicio ---
func _ready() -> void:
	volumen = Juego.volumen()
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
	Juego.poner_volumen(volumen)
	actualizar_texto()


func actualizar_texto() -> void:
	texto.text = "VOLUMEN: %d%%" % round(volumen * 100)
	barra.value = volumen
