extends Area2D

# --- Variables ---
@export var tipo := "dato"
@export var valor := 25

var recogido := false


# --- Inicio ---
func _ready() -> void:
	area_entered.connect(_on_area_entered)


# --- Recolección ---
func _on_area_entered(area: Area2D) -> void:
	if recogido or not area.is_in_group("recolector"):
		return
	recogido = true
	get_tree().call_group("nivel", "recoger", tipo, valor)
	var raiz: Node2D = get_parent() if get_parent() is RigidBody2D else self
	if raiz is RigidBody2D:
		raiz.set_deferred("freeze", true)
	var tw := raiz.create_tween().set_parallel(true)
	tw.tween_property(raiz, "position:y", raiz.position.y - 70, 0.5)
	tw.tween_property(raiz, "modulate:a", 0.0, 0.5)
	tw.tween_property(raiz, "scale", Vector2(1.6, 1.6), 0.5)
	tw.chain().tween_callback(raiz.queue_free)
