extends Control

# créditos: el texto sube solo y vuelve a empezar desde abajo cuando termina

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

GRÁFICOS DE LOS NIVELES
Sprites de Kenney (kenney.nl) · licencia CC0

MÚSICA
"Smooth Jazz Lounge" · Alex Morgan

Gracias por jugar y por navegar seguro."""

@onready var texto: Label = $Marco/Texto
var y := 20.0  # altura actual del texto dentro del marco


# --- Inicio ---
func _ready() -> void:
	texto.text = TEXTO


# --- Movimiento ---
func _process(delta: float) -> void:
	y -= 45.0 * delta  # 45 px por segundo hacia arriba
	# cuando el texto ya salió completo por arriba, se pone otra vez abajo
	if y < -texto.get_minimum_size().y:
		y = $Marco.size.y
	texto.position.y = y


# --- Botones ---
func _on_atras_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/menu_principal.tscn")
