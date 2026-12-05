extends Amenaza

# clon: la amenaza del bosque (nivel 4), imita una red wifi.
# hablar, parpadear, atacar() y huir() vienen de amenaza.gd

# --- Variables ---
@export var nombre := "Clon"

@onready var cuerpo: Node2D = $Cuerpo
@onready var ondas: Array = [$Cuerpo/Onda1, $Cuerpo/Onda2, $Cuerpo/Onda3]


# --- Inicio ---
func _ready() -> void:
	tipo = "clon"
	ojos = [$Cuerpo/OjoIzq, $Cuerpo/OjoDer, $Cuerpo/PupilaIzq, $Cuerpo/PupilaDer]
	$Nombre.text = nombre
	color_ataque = Color(1.6, 0.6, 1.2)  # se pone rosado al embestir
	super()  # ejecuta también el _ready de amenaza.gd


# --- Movimiento ---
# se balancea y va encendiendo las ondas de wifi una por una
func _process(delta: float) -> void:
	t += delta
	cuerpo.position.y = 10.0 + sin(t * 2.2) * 5.0
	cuerpo.rotation = sin(t * 1.5) * 0.06
	var paso := int(t * 3.0) % 4  # va de 0 a 3 y vuelve a empezar
	for i in ondas.size():
		ondas[i].modulate.a = 1.0 if i < paso else 0.2
