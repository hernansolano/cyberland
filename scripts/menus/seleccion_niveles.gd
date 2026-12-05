extends Control

# selector de niveles: hay un botón por nivel, en el mismo orden que Juego.niveles

# --- Variables ---
@onready var botones: Array = $Grid.get_children()
@onready var lbl_puntos: Label = $Puntos


# --- Inicio ---
func _ready() -> void:
	for i in botones.size():
		var b: Button = botones[i]
		var datos: Dictionary = Juego.niveles[i]
		b.pressed.connect(_on_nivel_pressed.bind(i))  # bind le pasa el número del nivel al botón
		if not Juego.esta_desbloqueado(i):
			b.text = "%s\n%s\n[BLOQUEADO]" % [datos["nombre"], datos["region"]]
			b.disabled = true
		else:
			# si ya se jugó, se muestra su mejor puntaje
			var estrella := "  ★ %d pts" % Juego.puntos_nivel[i] if Juego.puntos_nivel.has(i) else ""
			b.text = "%s\n%s%s" % [datos["nombre"], datos["region"], estrella]
	lbl_puntos.text = "Total de puntos: %d" % Juego.puntos_totales()


# --- Botones ---
func _on_nivel_pressed(i: int) -> void:
	Juego.jugar_nivel(i)


func _on_atras_pressed() -> void:
	get_tree().change_scene_to_file("res://escenas/menus/menu_principal.tscn")
