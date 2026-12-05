extends Node2D

# fondo del nivel 3: una ciudad con edificios y una avenida, dibujado por código
# el y = 0 es el suelo de inicio y hacia arriba los valores son negativos.
# "alto" lo pone nivel.gd según cuántos retos tiene el nivel.
# se usa un RandomNumberGenerator con semilla fija para que los adornos al azar salgan siempre en el mismo lugar

# --- Variables ---
@export var alto := 1100.0


# --- Dibujo ---
func _draw() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 33
	var ventana := Color("#ffe27a")
	draw_rect(Rect2(-300, -alto, 1880, alto), Color("#1d3f66"))
	# edificios a los dos lados, uno encima del otro hasta llenar el alto
	for lado in [-300, 1310]:
		var y := -alto
		while y < -10:
			var h := rng.randf_range(120, 220)
			var c := Color("#2c5a85") if rng.randf() < 0.5 else Color("#264d75")
			draw_rect(Rect2(lado + 14, y + 8, 342, h - 16), c)
			draw_rect(Rect2(lado + 14, y + 8, 342, 6), Color("#7fd3ff", 0.5))
			for fy in range(int(y) + 28, int(y + h) - 24, 30):
				for fx in range(lado + 34, lado + 340, 36):
					var luz := ventana if rng.randf() < 0.45 else Color("#16324f")  # unas ventanas prendidas y otras no
					draw_rect(Rect2(fx, fy, 18, 14), luz)
			y += h
	# la avenida con sus aceras y las líneas del centro
	draw_rect(Rect2(70, -alto, 1240, alto), Color("#3a4a63"))
	draw_rect(Rect2(260, -alto, 860, alto), Color("#44587a"))
	draw_rect(Rect2(70, -alto, 22, alto), Color("#9cc9e8"))
	draw_rect(Rect2(1288, -alto, 22, alto), Color("#9cc9e8"))
	for y in range(-40, int(-alto), -90):
		draw_rect(Rect2(400, y, 8, 46), Color(1, 1, 1, 0.55))
		draw_rect(Rect2(972, y, 8, 46), Color(1, 1, 1, 0.55))
	# pasos peatonales
	for y in range(-330, int(-alto), -540):
		for x in range(110, 1270, 52):
			draw_rect(Rect2(x, y, 30, 70), Color(1, 1, 1, 0.22))
	# faroles
	for y in range(-150, int(-alto), -260):
		for x in [92, 1288]:
			draw_rect(Rect2(x - 3, y, 6, 50), Color("#9aa6b8"))
			draw_circle(Vector2(x, y), 30, Color(0.5, 0.85, 1, 0.18))
			draw_circle(Vector2(x, y), 9, Color("#bff0ff"))
	# puntitos de luz sobre la calle
	for i in int(alto / 70.0):
		var p := Vector2(rng.randf_range(120, 1260), rng.randf_range(-alto + 20, -20))
		draw_circle(p, rng.randf_range(2, 3.5), Color(0.5, 0.94, 1, rng.randf_range(0.3, 0.6)))
	# suelo de inicio
	draw_rect(Rect2(-300, 0, 1880, 600), Color("#26476e"))
	draw_rect(Rect2(-300, -8, 1880, 16), Color("#7fd3ff"))
	# cielo por franjas y edificios de fondo en la salida
	var cielo := -alto - 700
	var franjas := [Color("#173a7a"), Color("#1f4f99"), Color("#2c67b5"), Color("#3f82cc"), Color("#5aa0de"), Color("#7cbcec")]
	for i in franjas.size():
		draw_rect(Rect2(-300, cielo + i * 100, 1880, 100), franjas[i])
	var x := -300.0
	while x < 1580:
		var w := rng.randf_range(70, 140)
		var h := rng.randf_range(140, 330)
		draw_rect(Rect2(x, -alto - 100 - h, w - 8, h), Color("#163457"))
		for fy in range(int(-alto - 100 - h) + 16, int(-alto - 110), 26):
			for fx in range(int(x) + 10, int(x + w) - 20, 22):
				if rng.randf() < 0.4:
					draw_rect(Rect2(fx, fy, 10, 10), ventana)
		x += w
	# antena con señal arriba del todo
	draw_line(Vector2(640, -alto - 560), Vector2(640, -alto - 420), Color("#bfe6ff"), 6)
	for r in [40, 70, 100]:
		draw_arc(Vector2(640, -alto - 560), r, PI + 0.7, TAU - 0.7, 24, Color(0.5, 0.94, 1, 0.7), 5)
	draw_circle(Vector2(640, -alto - 560), 10, Color("#ffd23f"))
	draw_rect(Rect2(-300, -alto - 100, 1880, 100), Color("#26476e"))
	draw_rect(Rect2(-300, -alto - 12, 1880, 16), Color("#7fd3ff"))
	# maceteros del inicio
	for x2 in [70, 210, 1070, 1210]:
		draw_rect(Rect2(x2 - 26, 60, 52, 52), Color("#3a6f9e"))
		draw_circle(Vector2(x2, 86), 18, Color("#5fbf7a"))
	# cartel de INICIO
	var f := ThemeDB.fallback_font
	draw_rect(Rect2(440, 40, 120, 38), Color("#12406b"))
	draw_rect(Rect2(440, 40, 120, 4), Color("#ffd23f"))
	draw_string(f, Vector2(440, 67), "INICIO", HORIZONTAL_ALIGNMENT_CENTER, 120, 20, Color.WHITE)
