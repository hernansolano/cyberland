extends Amenaza

# phish: el pez de los niveles de phishing (tutorial y nivel 1).
# hablar, parpadear, atacar() y huir() vienen de amenaza.gd

# --- Variables ---
@export var nombre := "Phish"
@export var color_cuerpo := Color("#ef476f")
@export var color_cola := Color("#d62828")

@onready var pez: Node2D = $Pez


# --- Inicio ---
# el nombre y los colores se cambian desde el inspector (en el tutorial es Phishito, naranja)
func _ready() -> void:
	tipo = "phish"
	ojos = [$Pez/Forma/Ojo, $Pez/Forma/Pupila]
	$Pez/Nombre.text = nombre
	$Pez/Forma/Cuerpo.color = color_cuerpo
	$Pez/Forma/Cola.color = color_cola
	super()  # ejecuta también el _ready de amenaza.gd


# --- Movimiento ---
# flota de arriba a abajo con un seno
func _process(delta: float) -> void:
	t += delta
	pez.position.y = sin(t * 2.5) * 5.0
