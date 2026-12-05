extends Node2D

# --- Variables ---
@export var nombre := "Phish"
@export var color_cuerpo := Color("#ef476f")
@export var color_cola := Color("#d62828")

@onready var pez: Node2D = $Pez
var t := randf() * 5.0
var atacando := false


# --- Inicio ---
func _ready() -> void:
	$Pez/Nombre.text = nombre
	$Pez/Forma/Cuerpo.color = color_cuerpo
	$Pez/Forma/Cola.color = color_cola


# --- Movimiento ---
func _process(delta: float) -> void:
	t += delta
	pez.position.y = sin(t * 2.5) * 5.0


# --- Reacciones ---
func atacar(objetivo: Vector2) -> void:
	if atacando:
		return
	atacando = true
	var inicio := position
	var destino := inicio + (objetivo - global_position).normalized() * 60.0
	var tw := create_tween()
	tw.tween_property(self, "position", destino, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "position", inicio, 0.35).set_trans(Tween.TRANS_SINE)
	await tw.finished
	atacando = false


func huir() -> void:
	var tw := create_tween().set_parallel(true)
	tw.tween_property(self, "position:x", position.x - 260, 0.9)
	tw.tween_property(self, "modulate:a", 0.0, 0.9)
