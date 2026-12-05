extends Node2D

# Byte, el robot. aquí solo están sus animaciones; el salto lo hace nivel.gd

# --- Variables ---
@onready var robot: Node2D = $Robot

var t := 0.0
var escala_base := Vector2.ONE  # tamaño original, para volver a él después de estirarse


# --- Inicio ---
func _ready() -> void:
	escala_base = scale


# --- Movimiento ---
# flota un poquito de arriba a abajo
func _process(delta: float) -> void:
	t += delta
	robot.position.y = sin(t * 3.0) * 3.0


# --- Reacciones ---
# cuando fallas: se mueve de lado a lado 3 veces
func sacudir() -> void:
	var x := position.x
	var tw := create_tween()
	for i in 3:
		tw.tween_property(self, "position:x", x - 8, 0.05)
		tw.tween_property(self, "position:x", x + 8, 0.05)
	tw.tween_property(self, "position:x", x, 0.05)


# al caer se aplasta y luego se estira, como si rebotara
func aterrizar() -> void:
	var tw := create_tween()
	tw.tween_property(self, "scale", escala_base * Vector2(1.2, 0.8), 0.08)
	tw.tween_property(self, "scale", escala_base * Vector2(0.95, 1.08), 0.1)
	tw.tween_property(self, "scale", escala_base, 0.08)


# brinca en su sitio 3 veces
func celebrar() -> void:
	var tw := create_tween()
	for i in 3:
		tw.tween_property(self, "scale", escala_base * Vector2(1.25, 0.85), 0.12)
		tw.tween_property(self, "scale", escala_base * Vector2(0.9, 1.2), 0.12)
	tw.tween_property(self, "scale", escala_base, 0.12)
