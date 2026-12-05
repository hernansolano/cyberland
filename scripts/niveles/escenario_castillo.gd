extends Node2D

# fondo del nivel 2: el interior de un castillo de noche, dibujado por código
# el y = 0 es el suelo de inicio y hacia arriba los valores son negativos.
# "alto" lo pone nivel.gd según cuántos retos tiene el nivel.
# se usa un RandomNumberGenerator con semilla fija para que los adornos al azar salgan siempre en el mismo lugar

# --- Variables ---
@export var alto := 1100.0


# --- Dibujo ---
func _draw() -> void:
	var f := ThemeDB.fallback_font
	# piso de baldosas en dos tonos, como tablero
	var filas_piso := int(alto / 34.0) + 1
	for fila in filas_piso:
		for col in 24:
			var c := Color("#5b5b68") if (fila + col) % 2 == 0 else Color("#50505c")
			draw_rect(Rect2(-300 + col * 80, -alto + fila * 34, 80, 34), c)
	# alfombra morada con bordes dorados
	draw_rect(Rect2(560, -alto, 160, alto), Color("#5b2a86"))
	draw_rect(Rect2(568, -alto, 6, alto), Color("#f2c94c"))
	draw_rect(Rect2(706, -alto, 6, alto), Color("#f2c94c"))
	# muros de piedra a los lados
	draw_rect(Rect2(-300, -alto, 380, alto), Color("#3d3650"))
	draw_rect(Rect2(1300, -alto, 380, alto), Color("#3d3650"))
	for y in range(int(-alto), 0, 60):
		draw_line(Vector2(-300, y), Vector2(80, y), Color("#2f2940"), 3)
		draw_line(Vector2(1300, y), Vector2(1680, y), Color("#2f2940"), 3)
	draw_rect(Rect2(76, -alto, 8, alto), Color("#7d6fa3"))
	draw_rect(Rect2(1296, -alto, 8, alto), Color("#7d6fa3"))
	# antorchas en los muros
	for y in range(-180, int(-alto), -270):
		for x in [40, 1340]:
			draw_rect(Rect2(x - 4, y, 8, 26), Color("#6b4423"))
			draw_circle(Vector2(x, y - 6), 26, Color(1, 0.85, 0.2, 0.18))
			draw_circle(Vector2(x, y - 6), 11, Color("#ffb703"))
			draw_circle(Vector2(x, y - 9), 6, Color("#fff176"))
	# suelo de la entrada
	draw_rect(Rect2(-300, 0, 1880, 600), Color("#2a2140"))
	draw_rect(Rect2(-300, -8, 1880, 16), Color("#c9a7ff"))
	# cielo de noche con estrellas y luna
	var cielo := -alto - 700
	draw_rect(Rect2(-300, cielo, 1880, 700), Color("#1b1030"))
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for i in 70:
		draw_circle(Vector2(rng.randf_range(-280, 1560), rng.randf_range(cielo + 20, -alto - 120)), rng.randf_range(1.2, 2.6), Color(1, 1, 0.9, rng.randf_range(0.5, 1)))
	draw_circle(Vector2(1040, -alto - 300), 46, Color("#f5f0d0"))
	draw_circle(Vector2(1058, -alto - 312), 40, Color("#1b1030"))
	# piso de la salida y las dos torres
	draw_rect(Rect2(-300, -alto - 90, 1880, 90), Color("#3d3650"))
	draw_rect(Rect2(-300, -alto - 12, 1880, 16), Color("#c9a7ff"))
	for x in [250, 1030]:
		draw_rect(Rect2(x - 40, -alto - 260, 80, 250), Color("#4b4560"))
		draw_rect(Rect2(x - 50, -alto - 290, 100, 34), Color("#5d5675"))
		draw_colored_polygon(PackedVector2Array([Vector2(x - 54, -alto - 290), Vector2(x, -alto - 360), Vector2(x + 54, -alto - 290)]), Color("#6a3d9a"))
		draw_circle(Vector2(x, -alto - 200), 10, Color("#ffd166"))
	# cartel de ENTRADA
	draw_rect(Rect2(420, 40, 160, 38), Color("#2e1a47"))
	draw_rect(Rect2(420, 40, 160, 4), Color("#f2c94c"))
	draw_string(f, Vector2(420, 67), "ENTRADA", HORIZONTAL_ALIGNMENT_CENTER, 160, 20, Color.WHITE)
