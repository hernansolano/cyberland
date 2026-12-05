extends Node2D

# globo de diálogo de las amenazas. aparece con un pequeño rebote
# y se esconde solo cuando el Timer "Tiempo" termina

@onready var texto: Label = $Panel/Texto


# --- Inicio ---
func _ready() -> void:
	hide()
	$Tiempo.timeout.connect(hide)


# --- Mostrar ---
func mostrar(frase: String, segundos := 3.0) -> void:
	texto.text = frase
	show()
	scale = Vector2(0.6, 0.6)
	create_tween().tween_property(self, "scale", Vector2.ONE, 0.15).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	$Tiempo.start(segundos)  # si ya estaba contando, empieza de nuevo
