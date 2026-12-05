extends Control

# pantalla entre un nivel y otro: mensaje del nivel, puntos y cuál sigue

# --- Variables ---
@onready var byte = $Byte
var siguiente := -1  # -1 quiere decir que ya no hay más niveles


# --- Inicio ---
func _ready() -> void:
	var i: int = Juego.nivel_actual
	var datos: Dictionary = Juego.niveles[i]
	$Region.text = "%s · %s" % [datos["nombre"], datos["region"]]
	$Mensaje.text = "“%s”" % datos["mensaje"]
	$Puntos.text = "Puntos del nivel: %d   ·   Total: %d" % [Juego.puntos_nivel.get(i, 0), Juego.puntos_totales()]

	siguiente = i + 1
	if siguiente < Juego.niveles.size():
		var sig: Dictionary = Juego.niveles[siguiente]
		$Siguiente.text = "Siguiente: %s · %s" % [sig["nombre"], sig["region"]]
	else:
		$Siguiente.text = "¡Completaste CyberLand!"
		siguiente = -1
		$Botones/Continuar.text = "CRÉDITOS"

	# el título cae desde 80 px más arriba con rebote
	$Titulo.position.y -= 80
	create_tween().tween_property($Titulo, "position:y", $Titulo.position.y + 80, 0.7).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	byte.celebrar()


# --- Botones ---
func _on_continuar_pressed() -> void:
	if siguiente >= 0:
		Juego.jugar_nivel(siguiente)
	else:
		get_tree().change_scene_to_file("res://escenas/menus/creditos.tscn")


func _on_niveles_pressed() -> void:
	get_tree().change_scene_to_file(Juego.ESCENA_SELECCION)
