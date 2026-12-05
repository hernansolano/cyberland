extends Node2D

# --- Variables ---
@export var nombre := "Clon"

@onready var cuerpo: Node2D = $Cuerpo
@onready var ondas: Array = [$Cuerpo/Onda1, $Cuerpo/Onda2, $Cuerpo/Onda3]
var t := randf() * 5.0
var atacando := false


# --- Inicio ---
func _ready() -> void:
	$Nombre.text = nombre


# --- Movimiento ---
func _process(delta: float) -> void:
	t += delta
	cuerpo.position.y = 10.0 + sin(t * 2.2) * 5.0
	cuerpo.rotation = sin(t * 1.5) * 0.06
	var paso := int(t * 3.0) % 4
	for i in ondas.size():
		ondas[i].modulate.a = 1.0 if i < paso else 0.2


# --- Reacciones ---
func atacar(objetivo: Vector2) -> void:
	if atacando:
		return
	atacando = true
	var inicio := position
	var destino := inicio + (objetivo - global_position).normalized() * 60.0
	var tw := create_tween()
	tw.tween_property(self, "position", destino, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(self, "modulate", Color(1.6, 0.6, 1.2), 0.18)
	tw.tween_property(self, "position", inicio, 0.35).set_trans(Tween.TRANS_SINE)
	tw.parallel().tween_property(self, "modulate", Color.WHITE, 0.35)
	await tw.finished
	atacando = false


func huir() -> void:
	var tw := create_tween().set_parallel(true)
	tw.tween_property(self, "position:x", position.x - 260, 0.9)
	tw.tween_property(self, "modulate:a", 0.0, 0.9)
