extends Amenaza

# shadow: la amenaza de la ciudad (nivel 3, ciberacoso).
# hablar, atacar() y huir() vienen de amenaza.gd (no parpadea: sus ojos son rendijas)

# --- Variables ---
@export var nombre := "Shadow"

@onready var cuerpo: Node2D = $Cuerpo


# --- Inicio ---
func _ready() -> void:
	tipo = "shadow"
	$Nombre.text = nombre
	escala_ataque = 1.25  # en vez de cambiar de color, crece al embestir
	super()  # ejecuta también el _ready de amenaza.gd


# --- Movimiento ---
# ondula, cambia un poco de transparencia y muestra la burbuja de insultos a ratos
func _process(delta: float) -> void:
	t += delta
	cuerpo.position.y = sin(t * 2.0) * 6.0
	cuerpo.scale.x = 1.0 + sin(t * 3.0) * 0.05
	cuerpo.modulate.a = 0.75 + sin(t * 1.7) * 0.2
	$Cuerpo/Burbuja.visible = fmod(t, 2.4) < 1.4


# --- Reacciones ---
# huye igual que las demás pero además se encoge (empieza cuando termina el temblor)
func huir() -> void:
	super()
	create_tween().tween_property(self, "scale", Vector2(0.4, 0.4), 0.9).set_delay(ANTES_DE_HUIR)
