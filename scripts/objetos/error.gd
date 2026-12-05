extends Amenaza

# error: la amenaza del núcleo (nivel 5). la última se llama Error Central desde el inspector
# y es el jefe final. hablar, atacar(), huir() y caer() vienen de amenaza.gd

# --- Variables ---
@export var nombre := "Error"

@onready var cuerpo: Node2D = $Cuerpo


# --- Inicio ---
func _ready() -> void:
	tipo = "error"
	$Nombre.text = nombre
	color_ataque = Color(1.8, 0.5, 0.5)  # se pone rojo al embestir
	super()  # ejecuta también el _ready de amenaza.gd


# --- Movimiento ---
# flota, tiembla a ratos y el brillo parpadea como una alerta
func _process(delta: float) -> void:
	t += delta
	if huyendo:
		return  # al irse deja de moverse para que se vea el giro
	cuerpo.position.y = sin(t * 2.6) * 5.0
	cuerpo.rotation = sin(t * 12.0) * 0.08 if fmod(t, 1.6) < 0.2 else 0.0
	$Cuerpo/Brillo.modulate.a = 0.5 + sin(t * 4.0) * 0.4


# --- Reacciones ---
# huye o cae igual que las demás, pero dando vueltas (solo gira el cuerpo, no el globo)
func huir() -> void:
	super()
	_girar()


func caer() -> void:
	super()
	_girar()


func _girar() -> void:
	create_tween().tween_property(cuerpo, "rotation", -TAU, 0.9).set_delay(ANTES_DE_HUIR)
