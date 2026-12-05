extends Control

# --- Variables ---
const TEXTO := """CyberLand: Aventura en la Red

Universidad Tecnológica de Panamá
Facultad de Ingeniería de Sistemas Computacionales
Animación y Producción Digital

GRUPO 6
Tiphany Díaz
María Ferrer
Esteban Pinto
Hernán Solano

PROFESOR
Ing. Samuel Jiménez

HERRAMIENTAS
Godot Engine 4.7.2

MÚSICA
"Smooth Jazz Lounge" · Alex Morgan

Gracias por jugar y por navegar seguro."""

@onready var texto: Label = $Marco/Texto
var y := 0.0


# --- Inicio ---
func _ready() -> void:
	texto.text = TEXTO
	y = 20.0


# --- Movimiento ---
func _process(delta: float) -> void:
	y -= 45.0 * delta
	if y < -texto.get_minimum_size().y:
		y = $Marco.size.y
	texto.position.y = y


# --- Botones ---
func _on_atras_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/menu_principal.tscn")
