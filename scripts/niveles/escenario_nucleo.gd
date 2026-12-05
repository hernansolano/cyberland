extends Node2D

# fondo del nivel 5: el núcleo del sistema con circuitos dorados, dibujado por código
# el y = 0 es el suelo de inicio y hacia arriba los valores son negativos.
# "alto" lo pone nivel.gd según cuántos retos tiene el nivel.
# se usa un RandomNumberGenerator con semilla fija para que los adornos al azar salgan siempre en el mismo lugar

# --- Variables ---
@export var alto := 1100.0


# --- Dibujo ---
func _draw() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 55
	var oro := Color("#ffcf3f")
	draw_rect(Rect2(-300, -alto, 1880, alto), Color("#1a1406"))
	# pistas de circuito a los lados (línea, esquina y dos puntos)
	for lado in [-300, 1310]:
		for i in int(alto / 45.0):
			var y := rng.randf_range(-alto + 20, -20)
			var x0: float = lado + rng.randf_range(10, 120)
			var x1: float = x0 + rng.randf_range(80, 220)
			var c := Color(1, 0.81, 0.25, rng.randf_range(0.25, 0.55))
			draw_line(Vector2(x0, y), Vector2(x1, y), c, 3)
			draw_line(Vector2(x1, y), Vector2(x1 + 30, y - 30), c, 3)
			draw_circle(Vector2(x0, y), 5, c)
			draw_circle(Vector2(x1 + 30, y - 30), 5, c)
	# zona central con cuadrícula
	draw_rect(Rect2(70, -alto, 1240, alto), Color("#2a2008"))
	for x in range(70, 1311, 62):
		draw_line(Vector2(x, -alto), Vector2(x, 0), Color("#3d300c"), 2)
	for y in range(0, int(-alto), -62):
		draw_line(Vector2(70, y), Vector2(1310, y), Color("#3d300c"), 2)
	# camino del centro y bordes dorados
	draw_rect(Rect2(560, -alto, 160, alto), Color("#3a2a08"))
	draw_rect(Rect2(568, -alto, 6, alto), Color(1, 0.81, 0.25, 0.7))
	draw_rect(Rect2(706, -alto, 6, alto), Color(1, 0.81, 0.25, 0.7))
	draw_rect(Rect2(70, -alto, 12, alto), oro)
	draw_rect(Rect2(1298, -alto, 12, alto), oro)
	var f := ThemeDB.fallback_font
	# unos y ceros sueltos
	for i in int(alto / 26.0):
		var p := Vector2(rng.randf_range(100, 1270), rng.randf_range(-alto + 20, -20))
		draw_string(f, p, "1" if rng.randf() < 0.5 else "0", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(1, 0.88, 0.45, rng.randf_range(0.15, 0.35)))
	# chips con luz en las orillas
	for y in range(-200, int(-alto), -270):
		for x in [30, 1350]:
			draw_rect(Rect2(x - 18, y - 18, 36, 36), Color("#3a2a08"))
			draw_rect(Rect2(x - 18, y - 18, 36, 36), oro, false, 3)
			draw_circle(Vector2(x, y), 22, Color(1, 0.81, 0.25, 0.15))
			draw_circle(Vector2(x, y), 6, Color("#fff1a8"))
	# suelo de inicio
	draw_rect(Rect2(-300, 0, 1880, 600), Color("#241b07"))
	draw_rect(Rect2(-300, -8, 1880, 16), oro)
	# arriba de la salida: el núcleo brillante con sus rayos
	var cielo := -alto - 700
	draw_rect(Rect2(-300, cielo, 1880, 700), Color("#120d03"))
	var centro := Vector2(640, -alto - 330)
	for k in 16:
		var ang := k * TAU / 16.0
		draw_line(centro + Vector2(cos(ang), sin(ang)) * 150, centro + Vector2(cos(ang), sin(ang)) * 330, Color(1, 0.81, 0.25, 0.18), 6)
	draw_circle(centro, 190, Color(1, 0.81, 0.25, 0.1))
	draw_circle(centro, 140, Color(1, 0.81, 0.25, 0.16))
	draw_arc(centro, 120, 0, TAU, 48, oro, 16)
	draw_arc(centro, 86, 0, TAU, 40, Color("#fff1a8"), 6)
	draw_circle(centro, 60, Color("#3a2a08"))
	draw_circle(centro, 34, oro)
	draw_circle(centro, 16, Color("#fff8d6"))
	# chispas
	for i in 40:
		var p := Vector2(rng.randf_range(-280, 1560), rng.randf_range(cielo + 20, -alto - 120))
		draw_rect(Rect2(p, Vector2(4, 4)), Color(1, 0.88, 0.45, rng.randf_range(0.3, 0.8)))
	draw_rect(Rect2(-300, -alto - 90, 1880, 90), Color("#241b07"))
	draw_rect(Rect2(-300, -alto - 12, 1880, 16), oro)
	# bloques del inicio
	for x in [70, 210, 1070, 1210]:
		draw_rect(Rect2(x - 28, 58, 56, 56), Color("#3a2a08"))
		draw_rect(Rect2(x - 28, 58, 56, 56), Color(1, 0.81, 0.25, 0.6), false, 3)
		draw_circle(Vector2(x, 86), 8, Color("#fff1a8"))
	# cartel de INICIO
	draw_rect(Rect2(440, 40, 120, 38), Color("#3a2a08"))
	draw_rect(Rect2(440, 40, 120, 4), oro)
	draw_string(f, Vector2(440, 67), "INICIO", HORIZONTAL_ALIGNMENT_CENTER, 120, 20, Color.WHITE)
