extends Area2D

# script de los 5 objetos premio (dato, llave, señal, antena y cerradura).
# cuando el Recolector de Byte toca el objeto, le suma los puntos al nivel y el objeto desaparece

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
	recogido = true  # para no sumarlo dos veces
	get_tree().call_group("nivel", "recoger", tipo, valor)  # llama a recoger() de nivel.gd
	# en la llave y la cerradura este Area2D va dentro de un RigidBody2D:
	# ahí se congela el cuerpo para que no siga cayendo y se anima el cuerpo entero
	var raiz: Node2D = get_parent() if get_parent() is RigidBody2D else self
	if raiz is RigidBody2D:
		raiz.set_deferred("freeze", true)
	# sube, crece y se desvanece; al final se borra
	var tw := raiz.create_tween().set_parallel(true)
	tw.tween_property(raiz, "position:y", raiz.position.y - 70, 0.5)
	tw.tween_property(raiz, "modulate:a", 0.0, 0.5)
	tw.tween_property(raiz, "scale", Vector2(1.6, 1.6), 0.5)
	tw.chain().tween_callback(raiz.queue_free)
