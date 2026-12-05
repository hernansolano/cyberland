extends Amenaza

# glitch: la amenaza del castillo (nivel 2).
# hablar, parpadear, atacar() y huir() vienen de amenaza.gd

# --- Variables ---
@onready var cuerpo: Node2D = $Cuerpo


# --- Inicio ---
func _ready() -> void:
	tipo = "glitch"
	ojos = [$Cuerpo/OjoIzq, $Cuerpo/OjoDer]
	color_ataque = Color(1.6, 0.6, 0.6)  # se pone rojizo al embestir
	super()  # ejecuta también el _ready de amenaza.gd


# --- Movimiento ---
# flota y cada cierto tiempo tiembla y parpadea, como una falla de pantalla
func _process(delta: float) -> void:
	t += delta
	cuerpo.position.y = sin(t * 2.5) * 5.0
	cuerpo.position.x = sin(t * 9.0) * 2.0 if fmod(t, 1.4) < 0.25 else 0.0
	cuerpo.modulate.a = 0.55 if fmod(t, 0.9) < 0.08 else 1.0
