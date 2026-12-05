class_name DatosNiveles

# aquí están todas las preguntas del juego, separadas de la lógica.
# cada reto tiene: titulo, pregunta, las 3 opciones, cuál es la correcta (0 = A, 1 = B, 2 = C),
# el texto si aciertas ("bien") y la pista si fallas ("mal").
# para cambiar una pregunta basta con editar el texto aquí, sin tocar nivel.gd

# --- Retos por nivel ---
const RETOS := {
	# --- Nivel tutorial ---
	0: [
		{
			"titulo": "Reto 1 · El mensaje del premio",
			"pregunta": "Te llegaron tres mensajes. ¿Cuál puede ser una estafa?",
			"opciones": [
				"¡Felicidades, ganaste un celular nuevo! Entra a este link y pon tus datos y tu contraseña antes de mañana.",
				"Buenas, les recuerdo que la tarea de ciencias es para el lunes.",
				"Llego como a las 6. Hay comida en la nevera.",
			],
			"correcta": 0,
			"bien": "Nadie regala un celular así porque sí. Si te apuran y te piden la contraseña, es trampa.",
			"mal": "Ese mensaje es normal, no te pide nada raro. Busca el que te promete algo y te pide tus datos.",
		},
		{
			"titulo": "Reto 2 · La página sospechosa",
			"pregunta": "Entraste a una página que dice que verifiques tu cuenta. ¿Qué es lo sospechoso?",
			"opciones": [
				"En la barra de arriba sale un candadito al lado de la dirección.",
				"La página tiene un logo de colores y se ve bien hecha.",
				"La dirección es mi-cuenta-verifica.xyz, dice que te van a bloquear la cuenta y te pide la contraseña.",
			],
			"correcta": 2,
			"bien": "Esa dirección no es la de siempre y encima te pide la clave. Ahí no se pone nada.",
			"mal": "Eso solo no la hace peligrosa, y el candado tampoco quiere decir que sea segura. Fíjate en la dirección.",
		},
	],
	# --- Nivel 1: Río de los Engaños ---
	1: [
		{
			"titulo": "Reto 1 · El premio sorpresa",
			"pregunta": "Te llega: “¡Ganaste un celular! Entra al enlace y escribe tu contraseña.” ¿Qué haces?",
			"opciones": [
				"Entro rápido antes de que se acabe.",
				"Lo borro y no abro el enlace.",
				"Lo reenvío a mis amigos.",
			],
			"correcta": 1,
			"bien": "Bien hecho. Un premio que no pediste y que te pide la contraseña es una trampa clásica.",
			"mal": "Pista: nadie regala premios a cambio de tu contraseña. ¿Qué harías para no caer ni hacer caer a otros?",
		},
		{
			"titulo": "Reto 2 · El video de tu amigo",
			"pregunta": "Un amigo te manda “mira este video jaja” con un enlace raro, algo que nunca hace. ¿Qué haces?",
			"opciones": [
				"Le pregunto por otro medio si lo envió él.",
				"Lo abro porque es mi amigo.",
				"Le mando mi contraseña para verificar.",
			],
			"correcta": 0,
			"bien": "Exacto. Las cuentas de los amigos también pueden ser robadas; confirmar por otro medio es lo más seguro.",
			"mal": "Pista: si tu amigo nunca escribe así, su cuenta pudo ser robada. ¿Cómo podrías confirmarlo sin abrir el enlace?",
		},
		{
			"titulo": "Reto 3 · El correo urgente",
			"pregunta": "Correo de “soporte@gmai1-seguridad.com”: “Tu cuenta se cerrará en 24 horas, verifica aquí”. ¿Qué haces?",
			"opciones": [
				"Hago clic porque es urgente.",
				"Respondo con mis datos.",
				"Reviso el remitente y abro por mi cuenta la app oficial.",
			],
			"correcta": 2,
			"bien": "Muy bien. “gmai1” no es “gmail”: la urgencia y un remitente falso son señales de phishing.",
			"mal": "Pista: mira con calma la dirección del remitente. ¿Se escribe igual que la oficial?",
		},
		{
			"titulo": "Reto 4 · El código por SMS",
			"pregunta": "Te piden por SMS el código que te llegó “por error”. ¿Qué haces?",
			"opciones": [
				"Lo envío, solo es un número.",
				"No lo comparto nunca.",
				"Lo doy si me prometen un premio.",
			],
			"correcta": 1,
			"bien": "Correcto. Ese código es la llave de tu cuenta: quien lo tenga puede entrar en tu lugar.",
			"mal": "Pista: ese “número” sirve para entrar a tu cuenta. ¿Debería tenerlo alguien más?",
		},
		{
			"titulo": "Reto 5 · La página gemela",
			"pregunta": "Ves una página igual a tu red social, pero la dirección es “faceb00k-login.net”. ¿Qué haces?",
			"opciones": [
				"Cierro y escribo yo la dirección oficial.",
				"Inicio sesión porque se ve igual.",
				"Pruebo con otra contraseña.",
			],
			"correcta": 0,
			"bien": "¡Excelente! Una copia puede verse idéntica; lo que la delata es la dirección con ceros en vez de “o”.",
			"mal": "Pista: que se vea igual no la hace real. Revisa letra por letra la dirección de arriba.",
		},
	],
	# --- Nivel 2: Castillo de los Secretos ---
	2: [
		{
			"titulo": "Reto 1 · La contraseña robusta",
			"pregunta": "¿Cuál de estas contraseñas es más segura?",
			"opciones": [
				"MiPerro2010",
				"LunaComePizzaEnMarte#27",
				"12345678",
			],
			"correcta": 1,
			"bien": "¡Primera llave! Una frase larga con símbolos y números es fuerte y fácil de recordar para ti.",
			"mal": "Pista: el nombre de tu mascota, un año o números seguidos se adivinan rápido. Busca la más larga y rara.",
		},
		{
			"titulo": "Reto 2 · La misma clave en todo",
			"pregunta": "Usas la misma contraseña en todo y hackearon una de esas páginas. ¿Qué haces?",
			"opciones": [
				"Solo la cambio en esa página.",
				"No hago nada.",
				"La cambio en todas y uso una distinta para cada cuenta.",
			],
			"correcta": 2,
			"bien": "¡Segunda llave! Si una clave se filtra, abre todas las cuentas donde la repetiste.",
			"mal": "Pista: el atacante probará esa misma clave en tus otras cuentas. ¿Dónde más deberías cambiarla?",
		},
		{
			"titulo": "Reto 3 · Los permisos del juego",
			"pregunta": "Un juego pide acceso a tus contactos, tu ubicación y tu micrófono. ¿Qué haces?",
			"opciones": [
				"Solo doy los permisos que necesita para funcionar.",
				"Acepto todo.",
				"Acepto y lo recomiendo.",
			],
			"correcta": 0,
			"bien": "¡Tercera llave! Cada permiso es una puerta a tus datos: abre solo las que hacen falta.",
			"mal": "Pista: ¿un juego necesita de verdad tus contactos y tu micrófono para funcionar?",
		},
		{
			"titulo": "Reto 4 · La foto con datos",
			"pregunta": "Quieres publicar una foto donde se ve tu uniforme y la dirección de tu casa. ¿Qué haces?",
			"opciones": [
				"La publico en público.",
				"Le pongo mi ubicación exacta.",
				"Tapo esos datos y la comparto solo con amigos.",
			],
			"correcta": 2,
			"bien": "¡Cuarta llave! El uniforme y la dirección dicen dónde estudias y vives; mejor protegerlos.",
			"mal": "Pista: un desconocido podría saber dónde estudias y dónde vives con esa foto. ¿Cómo la cuidarías?",
		},
		{
			"titulo": "Reto 5 · La verificación en dos pasos",
			"pregunta": "Tu cuenta te ofrece activar la verificación en dos pasos. ¿Qué haces?",
			"opciones": [
				"La ignoro.",
				"La activo para que mi contraseña sola no baste.",
				"La activo y comparto el código con amigos.",
			],
			"correcta": 1,
			"bien": "¡Quinta llave! Con dos pasos, una contraseña robada ya no basta para entrar a tu cuenta.",
			"mal": "Pista: el segundo paso solo protege si el código es únicamente tuyo.",
		},
	],
	# --- Nivel 3: Ciudad Conectada ---
	3: [
		{
			"titulo": "Reto 1 · El grupo del salón",
			"pregunta": "En el grupo del salón empiezan a burlarse de una compañera con memes. ¿Qué es lo mejor que puedes hacer?",
			"opciones": [
				"Me salgo del grupo para no ser parte de eso.",
				"No reenvío nada, guardo capturas y le aviso a un adulto de confianza.",
				"No digo nada; si yo no participo, no es mi problema.",
			],
			"correcta": 1,
			"bien": "¡Primera señal! Sin compartir y con pruebas, un adulto puede ayudar a frenar el acoso.",
			"mal": "Pista: alejarte o quedarte callado no ayuda a tu compañera. ¿Qué haría que alguien pueda detenerlo?",
		},
		{
			"titulo": "Reto 2 · La cuenta anónima",
			"pregunta": "Una cuenta anónima te escribe mensajes ofensivos todos los días. ¿Cuál es la mejor respuesta?",
			"opciones": [
				"Guardo capturas, bloqueo y reporto la cuenta, y se lo cuento a un adulto.",
				"Le contesto con calma para pedirle que pare.",
				"Borro los mensajes para no volver a verlos.",
			],
			"correcta": 0,
			"bien": "¡Segunda señal! Responder alimenta al acosador; las capturas sirven de prueba al reportar.",
			"mal": "Pista: contestar le da lo que busca y borrar elimina las pruebas. ¿Qué lo frena de verdad?",
		},
		{
			"titulo": "Reto 3 · La foto que circula",
			"pregunta": "Te llega una foto vergonzosa de un compañero con el mensaje “pásala”. ¿Qué haces?",
			"opciones": [
				"Solo se la paso a mi mejor amiga, que sabe guardar secretos.",
				"No la paso, pero reacciono con un emoji para no quedar mal.",
				"No la reenvío, pido que la borren y aviso a un adulto.",
			],
			"correcta": 2,
			"bien": "¡Tercera señal! Cada reenvío multiplica el daño; cortar la cadena protege a tu compañero.",
			"mal": "Pista: aunque sea a una sola persona o con un emoji, sigues siendo parte de la burla. ¿Cómo cortas la cadena?",
		},
		{
			"titulo": "Reto 4 · El chat del juego",
			"pregunta": "En un juego en línea, un jugador insulta a tu equipo y amenaza con “encontrarte”. ¿Qué haces?",
			"opciones": [
				"Le explico con respeto que eso no está bien.",
				"Lo silencio, lo reporto en el juego y le cuento la amenaza a un adulto.",
				"Salgo de la partida y sigo jugando en otra como si nada.",
			],
			"correcta": 1,
			"bien": "¡Cuarta señal! Una amenaza no es un juego: reportar y avisar a un adulto te protege.",
			"mal": "Pista: ante una amenaza, dialogar o ignorarla no basta. ¿Quién más debería enterarse?",
		},
		{
			"titulo": "Reto 5 · Antes de publicar",
			"pregunta": "Tuviste una pelea con una amistad y, con mucho enojo, quieres contar en redes lo que pasó. ¿Qué es lo mejor?",
			"opciones": [
				"Lo publico, pero sin poner su nombre.",
				"Lo subo a mis historias, que se borran en 24 horas.",
				"Espero a calmarme y hablo con esa persona en privado.",
			],
			"correcta": 2,
			"bien": "¡Quinta señal! Lo que se publica con enojo puede quedar para siempre; hablar en privado repara mejor.",
			"mal": "Pista: todos sabrán de quién hablas y una historia se puede capturar. ¿Qué evita herir a alguien en público?",
		},
	],
	# --- Nivel 4: Bosque de las Conexiones ---
	4: [
		{
			"titulo": "Reto 1 · Las redes gemelas",
			"pregunta": "En el centro comercial aparecen dos redes abiertas: “Mall_WiFi_Gratis” y “Mall WiFi Gratis”. Necesitas entrar a tu correo. ¿Qué haces?",
			"opciones": [
				"Me conecto a la que tenga más señal, que debe ser la oficial.",
				"Me conecto, pero solo reviso el correo y nada del banco.",
				"Uso mis datos móviles: una de esas redes puede ser una copia falsa.",
			],
			"correcta": 2,
			"bien": "¡Primera antena! Una red gemela imita el nombre de la real para espiar lo que escribes.",
			"mal": "Pista: cualquiera puede crear una red con un nombre parecido, y más señal no la hace real. ¿Hay otra forma de conectarte?",
		},
		{
			"titulo": "Reto 2 · La computadora prestada",
			"pregunta": "Entraste a tu cuenta escolar en una computadora de la biblioteca. ¿Qué haces antes de irte?",
			"opciones": [
				"Cierro la pestaña; así la cuenta ya queda cerrada.",
				"Cierro sesión, no guardo la contraseña y cierro el navegador.",
				"Apago la pantalla para que nadie vea lo que hacía.",
			],
			"correcta": 1,
			"bien": "¡Segunda antena! Cerrar la pestaña no cierra la sesión: la siguiente persona podría entrar a tu cuenta.",
			"mal": "Pista: la sesión puede seguir abierta aunque ya no la veas. ¿Qué la termina de verdad?",
		},
		{
			"titulo": "Reto 3 · La conexión no privada",
			"pregunta": "Desde un wifi público abres tu red social y el navegador avisa: “La conexión no es privada”. ¿Qué haces?",
			"opciones": [
				"No continúo; me desconecto y entro luego desde una red de confianza.",
				"Toco “Avanzado” y “Continuar”, porque es una página que uso siempre.",
				"Entro, pero cambio mi contraseña apenas inicie sesión.",
			],
			"correcta": 0,
			"bien": "¡Tercera antena! Ese aviso puede significar que alguien se metió en medio de tu conexión.",
			"mal": "Pista: si alguien espía esa red, verá todo lo que escribas allí, incluso una contraseña nueva.",
		},
		{
			"titulo": "Reto 4 · La red recordada",
			"pregunta": "Usaste una vez el wifi abierto de un café y tu celular quedó en “Conectar automáticamente”. ¿Qué es lo mejor?",
			"opciones": [
				"Lo dejo así; ya la usé antes y no pasó nada.",
				"Olvido esa red: otra podría copiar su nombre y mi celular se conectaría solo.",
				"Dejo el wifi siempre encendido para que el celular elija la mejor red.",
			],
			"correcta": 1,
			"bien": "¡Cuarta antena! Un celular que se conecta solo puede caer en una red falsa con el mismo nombre.",
			"mal": "Pista: tu celular reconoce la red por su nombre, y cualquiera puede ponerle ese nombre a otra red.",
		},
		{
			"titulo": "Reto 5 · La sesión desconocida",
			"pregunta": "Tu red social muestra una sesión abierta en un dispositivo que no reconoces, en otra ciudad. ¿Qué haces?",
			"opciones": [
				"Cierro esa sesión, cambio la contraseña y activo la verificación en dos pasos.",
				"Solo cambio la contraseña; con eso ya debería salir.",
				"Espero un día por si era mi propio celular con otra ubicación.",
			],
			"correcta": 0,
			"bien": "¡Quinta antena! Cerrar la sesión saca al intruso y el segundo paso evita que vuelva a entrar.",
			"mal": "Pista: cambiar la clave no siempre cierra las sesiones abiertas, y esperar le da tiempo al intruso.",
		},
	],
	# --- Nivel 5: Núcleo de CyberLand ---
	5: [
		{
			"titulo": "Reto 1 · La cuenta secuestrada",
			"pregunta": "Alguien cambió tu contraseña y desde tu cuenta está pidiendo dinero a tus contactos. ¿Qué haces primero?",
			"opciones": [
				"Creo una cuenta nueva y aviso que la vieja ya no es mía.",
				"Recupero la cuenta por la opción oficial y aviso a mis contactos por otro medio.",
				"Espero a que el intruso se aburra y luego intento entrar.",
			],
			"correcta": 1,
			"bien": "¡Primera cerradura asegurada! Recuperar la cuenta por la vía oficial y alertar a tus contactos detiene el daño.",
			"mal": "Pista: si abandonas la cuenta o esperas, el intruso sigue usando tu nombre. ¿Cómo recuperas el control?",
		},
		{
			"titulo": "Reto 2 · El archivo extraño",
			"pregunta": "Abriste “tarea_final.exe”, que te mandaron, y la computadora se puso lenta y abre ventanas sola. ¿Cuál es el mejor primer paso?",
			"opciones": [
				"Desconecto el equipo de internet y aviso a un adulto o al encargado de informática.",
				"Borro el archivo de Descargas y sigo trabajando.",
				"Descargo un “limpiador” gratis que encontré en internet.",
			],
			"correcta": 0,
			"bien": "¡Segunda cerradura asegurada! Desconectar evita que el programa dañino envíe datos o se propague.",
			"mal": "Pista: borrar el archivo no quita lo que ya se instaló, y un limpiador desconocido puede ser otra trampa.",
		},
		{
			"titulo": "Reto 3 · El orden de las claves",
			"pregunta": "Te robaron la contraseña del correo, y era la misma de tu juego y de tu red social. ¿Cuál es el mejor orden?",
			"opciones": [
				"Primero el correo, porque con él se recuperan las demás; luego las otras, cada una con clave distinta.",
				"Solo cambio la del correo, porque fue la única que robaron.",
				"Empiezo por el juego, que es la cuenta que más uso.",
			],
			"correcta": 0,
			"bien": "¡Tercera cerradura asegurada! Quien controla tu correo puede restablecer todas tus otras cuentas.",
			"mal": "Pista: la misma clave abre tres puertas, y una de ellas sirve para recuperar las otras. ¿Cuál cierras primero?",
		},
		{
			"titulo": "Reto 4 · El chantaje",
			"pregunta": "Alguien te escribe: “Tengo tus fotos y chats privados. Mándame dinero o los publico”. ¿Qué haces?",
			"opciones": [
				"No respondo y borro todo para que nadie lo vea.",
				"Le pago una sola vez para que me deje en paz.",
				"No pago ni respondo, guardo pruebas, bloqueo y se lo cuento a un adulto.",
			],
			"correcta": 2,
			"bien": "¡Cuarta cerradura asegurada! Pagar no detiene el chantaje; las pruebas y un adulto sí ayudan a denunciarlo.",
			"mal": "Pista: si pagas, pedirá más, y si borras, pierdes las pruebas. No tienes que enfrentarlo a solas.",
		},
		{
			"titulo": "Reto 5 · El Error Central",
			"pregunta": "Ya recuperaste tu cuenta después de un hackeo. ¿Qué evita mejor que vuelva a pasar?",
			"opciones": [
				"Pongo una contraseña nueva, parecida a la anterior para no olvidarla.",
				"Activo dos pasos, uso claves distintas, reviso sesiones y permisos y averiguo cómo entraron.",
				"Cambio la contraseña cada semana, aunque siga usando la misma en todo.",
			],
			"correcta": 1,
			"bien": "¡Núcleo restaurado! Entender cómo pasó y cerrar cada puerta es lo que evita un nuevo incidente.",
			"mal": "Pista: una clave parecida o repetida se adivina rápido. ¿Qué combinación de hábitos cierra todas las puertas?",
		},
	],
}


# --- Consulta ---
# devuelve la lista de retos de un nivel (nivel.gd la pide al empezar)
static func retos(nivel: int) -> Array:
	return RETOS.get(nivel, [])
