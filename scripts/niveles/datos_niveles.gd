class_name DatosNiveles

# aquí están todas las preguntas del juego, separadas de la lógica.
# cada reto tiene: titulo, pregunta, las 3 opciones, cuál es la correcta (0 = A, 1 = B, 2 = C),
# el texto si aciertas ("bien"), la pista si fallas ("mal"), la pista del comodín
# "Pedir ayuda" ("ayuda") y la frase con la que la amenaza intenta engañarte en ese reto ("trampa").
# para cambiar una pregunta basta con editar el texto aquí, sin tocar nivel.gd

# --- Retos por nivel ---
const RETOS := {
	# --- Nivel tutorial ---
	0: [
		{
			"titulo": "Reto 1 · El mensaje del premio",
			"trampa": "Te mandé algo bonito. ¿Ya lo encontraste?",
			"pregunta": "Te llegaron tres mensajes. ¿Cuál puede ser una estafa?",
			"opciones": [
				"¡Ganaste un celular nuevo! Entra a este link y pon tu contraseña antes de mañana.",
				"Buenas, les recuerdo que la tarea de ciencias es para el lunes. Cualquier duda me escriben.",
				"Llego como a las 6. Hay comida en la nevera, caliéntala en el micro.",
			],
			"correcta": 0,
			"bien": "Nadie regala un celular así porque sí. Si te apuran y te piden la contraseña, es trampa.",
			"mal": "Ese mensaje es normal, no te pide nada raro. Busca el que te promete algo y te pide tus datos.",
			"ayuda": "Fíjate en cuál mensaje te promete algo muy bueno y, además, te pide tus datos.",
		},
		{
			"titulo": "Reto 2 · La página sospechosa",
			"trampa": "Entra y verifica... ¡no te vas a dar cuenta!",
			"pregunta": "Entraste a una página que dice que verifiques tu cuenta. ¿Qué es lo sospechoso?",
			"opciones": [
				"En la barra de arriba sale un candadito al lado de la dirección de la página.",
				"La página tiene un logo de colores, botones bonitos y se ve muy bien hecha.",
				"La dirección es mi-cuenta-verifica.xyz y te pide tu contraseña.",
			],
			"correcta": 2,
			"bien": "Esa dirección no es la de siempre y encima te pide la clave. Ahí no se pone nada.",
			"mal": "Eso solo no la hace peligrosa, y el candado tampoco quiere decir que sea segura. Fíjate en la dirección.",
			"ayuda": "Mira bien la dirección de la página y lo que te pide escribir.",
		},
	],
	# --- Nivel 1: Río de los Engaños ---
	1: [
		{
			"titulo": "Reto 1 · El premio sorpresa",
			"trampa": "¡Felicidades! Eres el ganador número 1000.",
			"pregunta": "Te llega: “¡Ganaste un celular! Entra al enlace y escribe tu contraseña.” ¿Qué haces?",
			"opciones": [
				"Abro el enlace solo para ver si es real, sin escribir nada.",
				"Lo borro sin abrir el enlace, porque es una trampa conocida.",
				"Pongo la contraseña y luego se lo cuento a un adulto.",
			],
			"correcta": 1,
			"bien": "Bien hecho. Un premio que no pediste y que te pide la contraseña es una trampa clásica.",
			"mal": "Pista: nadie regala premios a cambio de tu contraseña, y hasta abrir el enlace es un riesgo. ¿Qué es lo más seguro?",
			"ayuda": "Un premio que no pediste y que te pide la contraseña casi nunca es real. ¿Qué es lo más seguro hacer con él?",
		},
		{
			"titulo": "Reto 2 · El video de tu amigo",
			"trampa": "Jaja, en ese video sales tú. ¡Míralo!",
			"pregunta": "Un amigo te manda “mira este video jaja” con un enlace raro, algo que nunca hace. ¿Qué haces?",
			"opciones": [
				"Le pregunto por otro medio, como una llamada, si lo envió él.",
				"Lo abro, porque mi amigo nunca me mandaría algo malo.",
				"Le respondo por el mismo chat para preguntarle si es real.",
			],
			"correcta": 0,
			"bien": "Exacto. Las cuentas de los amigos también pueden ser robadas; confirmar por otro medio es lo más seguro.",
			"mal": "Pista: si su cuenta fue robada, quien conteste por ese chat puede ser el ladrón. ¿Cómo lo confirmas sin abrir el enlace?",
			"ayuda": "Si el mensaje no suena a tu amigo, confirma con él antes de abrir nada.",
		},
		{
			"titulo": "Reto 3 · El correo urgente",
			"trampa": "Aviso de soporte: tu cuenta tiene un problema grave.",
			"pregunta": "Correo de “soporte@gmai1-seguridad.com”: “Tu cuenta se cerrará en 24 horas, verifica aquí”. ¿Qué haces?",
			"opciones": [
				"Entro al enlace rápido, porque si no me cierran la cuenta.",
				"Respondo el correo para preguntar si es real.",
				"Reviso el remitente y entro yo a la app oficial.",
			],
			"correcta": 2,
			"bien": "Muy bien. “gmai1” no es “gmail”: la urgencia y un remitente falso son señales de phishing.",
			"mal": "Pista: mira con calma la dirección del remitente. ¿Se escribe igual que la oficial?",
			"ayuda": "Lee letra por letra quién envía el correo. Que te apuren es una señal de alerta.",
		},
		{
			"titulo": "Reto 4 · El código por SMS",
			"trampa": "Uy, te llegó un numerito... ¿qué harás con él?",
			"pregunta": "Te piden por SMS el código que te llegó “por error”. ¿Qué haces?",
			"opciones": [
				"Lo envío; solo es un número y no tiene mi contraseña.",
				"No lo comparto con nadie, aunque me insistan mucho.",
				"Lo doy solo si me demuestran que me conocen.",
			],
			"correcta": 1,
			"bien": "Correcto. Ese código es la llave de tu cuenta: quien lo tenga puede entrar en tu lugar.",
			"mal": "Pista: ese “número” sirve para entrar a tu cuenta. ¿Debería tenerlo alguien más?",
			"ayuda": "Ese código es como la llave de tu cuenta: es solo para ti.",
		},
		{
			"titulo": "Reto 5 · La página gemela",
			"trampa": "Bienvenido a tu red social... o eso parece.",
			"pregunta": "Ves una página igual a tu red social, pero la dirección es “faceb00k-login.net”. ¿Qué haces?",
			"opciones": [
				"Cierro y escribo yo la dirección oficial en el navegador.",
				"Inicio sesión, porque el diseño es igual al de siempre.",
				"Entro con una contraseña falsa para ver qué pasa.",
			],
			"correcta": 0,
			"bien": "¡Excelente! Una copia puede verse idéntica; lo que la delata es la dirección con ceros en vez de “o”.",
			"mal": "Pista: que se vea igual no la hace real, y probar claves ahí también es arriesgado. Revisa letra por letra la dirección.",
			"ayuda": "Compara la dirección con la de verdad: los ceros en lugar de letras son una trampa.",
		},
	],
	# --- Nivel 2: Castillo de los Secretos ---
	2: [
		{
			"titulo": "Reto 1 · La contraseña robusta",
			"trampa": "Adivinar claves es mi pasatiempo favorito.",
			"pregunta": "¿Cuál de estas contraseñas es más segura?",
			"opciones": [
				"MiPerroFirulaisNacioEn2010",
				"LunaComePizzaEnMarte#27",
				"12345678",
			],
			"correcta": 1,
			"bien": "¡Primera llave! Una frase larga con símbolos y números es fuerte y fácil de recordar para ti.",
			"mal": "Pista: una clave larga también se adivina si lleva el nombre de tu mascota o un año. Busca una frase rara con símbolos.",
			"ayuda": "Las claves más fuertes son largas, mezclan palabras, números y símbolos, y no usan datos tuyos.",
		},
		{
			"titulo": "Reto 2 · La misma clave en todo",
			"trampa": "Con una sola clave tengo la llave de todo.",
			"pregunta": "Usas la misma contraseña en todo y hackearon una de esas páginas. ¿Qué haces?",
			"opciones": [
				"Solo la cambio en esa página, que fue la que hackearon.",
				"La cambio en todas por una nueva, pero igual en todas.",
				"La cambio en todas, con una clave distinta en cada una.",
			],
			"correcta": 2,
			"bien": "¡Segunda llave! Si una clave se filtra, abre todas las cuentas donde la repetiste.",
			"mal": "Pista: el atacante probará esa clave en tus otras cuentas, y una sola clave nueva repetida tiene el mismo problema.",
			"ayuda": "Si una clave se filtró, todas las cuentas que la usan quedan en peligro.",
		},
		{
			"titulo": "Reto 3 · Los permisos del juego",
			"trampa": "Este juego es inofensivo... palabra de Glitch.",
			"pregunta": "Un juego pide acceso a tus contactos, tu ubicación y tu micrófono. ¿Qué haces?",
			"opciones": [
				"Niego los que no hacen falta y veo si el juego funciona.",
				"Acepto todo, porque si no el juego no va a abrir.",
				"Acepto todo, pero le pido a un adulto que revise después.",
			],
			"correcta": 0,
			"bien": "¡Tercera llave! Cada permiso es una puerta a tus datos: abre solo las que hacen falta.",
			"mal": "Pista: ¿un juego necesita de verdad tus contactos y tu micrófono? Revisar después no sirve si ya entregaste tus datos.",
			"ayuda": "Pregúntate: ¿de verdad un juego necesita todo eso para funcionar?",
		},
		{
			"titulo": "Reto 4 · La foto con datos",
			"trampa": "Qué foto tan linda. Cuántos detalles tiene...",
			"pregunta": "Quieres publicar una foto donde se ve tu uniforme y la dirección de tu casa. ¿Qué haces?",
			"opciones": [
				"La publico solo en mis historias, que se borran al día siguiente.",
				"La subo, pero sin poner mi nombre en la publicación.",
				"Tapo el uniforme y la dirección antes de compartirla.",
			],
			"correcta": 2,
			"bien": "¡Cuarta llave! El uniforme y la dirección dicen dónde estudias y vives; mejor protegerlos.",
			"mal": "Pista: con esa foto un desconocido sabría dónde estudias y vives, aunque dure un día o no lleve tu nombre.",
			"ayuda": "Antes de publicar, revisa si la foto dice dónde vives o dónde estudias.",
		},
		{
			"titulo": "Reto 5 · La verificación en dos pasos",
			"trampa": "¡Qué fácil es entrar a algunas cuentas!",
			"pregunta": "Tu cuenta te ofrece activar la verificación en dos pasos. ¿Qué haces?",
			"opciones": [
				"La dejo para después; mi contraseña ya es bastante fuerte.",
				"La activo para que mi contraseña sola ya no baste para entrar.",
				"La activo y le paso los códigos a mi mejor amigo por si acaso.",
			],
			"correcta": 1,
			"bien": "¡Quinta llave! Con dos pasos, una contraseña robada ya no basta para entrar a tu cuenta.",
			"mal": "Pista: hasta una clave fuerte se puede robar, y el segundo paso solo protege si el código es únicamente tuyo.",
			"ayuda": "Una segunda protección hace que tu contraseña sola no alcance para entrar.",
		},
	],
	# --- Nivel 3: Ciudad Conectada ---
	3: [
		{
			"titulo": "Reto 1 · El grupo del salón",
			"trampa": "Todos se ríen en el grupo. ¿Tú también?",
			"pregunta": "En el grupo del salón empiezan a burlarse de una compañera con memes. ¿Qué es lo mejor que puedes hacer?",
			"opciones": [
				"Me salgo del grupo en silencio para no ser parte de la burla.",
				"No reenvío, guardo capturas y aviso a un adulto de confianza.",
				"Le escribo a mi compañera en privado y no le cuento a nadie más.",
			],
			"correcta": 1,
			"bien": "¡Primera señal! Sin compartir y con pruebas, un adulto puede ayudar a frenar el acoso.",
			"mal": "Pista: salirte o consolarla en secreto no frena la burla. ¿Qué haría que alguien pueda detenerla?",
			"ayuda": "Reenviar o reírse hace crecer la burla. Piensa en cómo ayudar a tu compañera.",
		},
		{
			"titulo": "Reto 2 · La cuenta anónima",
			"trampa": "Nadie sabe quién soy. ¡Ja!",
			"pregunta": "Una cuenta anónima te escribe mensajes ofensivos todos los días. ¿Cuál es la mejor respuesta?",
			"opciones": [
				"Guardo capturas, bloqueo, reporto y se lo cuento a un adulto.",
				"Le contesto con calma para pedirle que deje de escribirme.",
				"Borro los mensajes y después se lo cuento a un adulto.",
			],
			"correcta": 0,
			"bien": "¡Segunda señal! Responder alimenta al acosador; las capturas sirven de prueba al reportar.",
			"mal": "Pista: contestar le da lo que busca y borrar elimina las pruebas. ¿Qué lo frena de verdad?",
			"ayuda": "Contestarle, aunque sea con calma, no lo detiene. Guardar pruebas y contarlo, sí.",
		},
		{
			"titulo": "Reto 3 · La foto que circula",
			"trampa": "Esta foto va de celular en celular...",
			"pregunta": "Te llega una foto vergonzosa de un compañero con el mensaje “pásala”. ¿Qué haces?",
			"opciones": [
				"Solo se la paso a mi mejor amiga, que sabe guardar secretos.",
				"No la paso, pero reacciono con un emoji para no quedar mal.",
				"No la reenvío, pido que la borren y aviso a un adulto.",
			],
			"correcta": 2,
			"bien": "¡Tercera señal! Cada reenvío multiplica el daño; cortar la cadena protege a tu compañero.",
			"mal": "Pista: aunque sea a una sola persona o con un emoji, sigues siendo parte de la burla. ¿Cómo cortas la cadena?",
			"ayuda": "Si la pasas, tú también haces daño. ¿Quién te puede ayudar a detenerla?",
		},
		{
			"titulo": "Reto 4 · El chat del juego",
			"trampa": "Shh... esto queda entre nosotros.",
			"pregunta": "En un juego en línea, un jugador insulta a tu equipo y amenaza con “encontrarte”. ¿Qué haces?",
			"opciones": [
				"Le explico con respeto que eso no está bien y sigo jugando.",
				"Lo silencio, lo reporto y le cuento la amenaza a un adulto.",
				"Salgo de la partida y sigo jugando en otra como si nada.",
			],
			"correcta": 1,
			"bien": "¡Cuarta señal! Una amenaza no es un juego: reportar y avisar a un adulto te protege.",
			"mal": "Pista: ante una amenaza, dialogar o ignorarla no basta. ¿Quién más debería enterarse?",
			"ayuda": "Una amenaza siempre se le cuenta a un adulto, aunque pase en un juego.",
		},
		{
			"titulo": "Reto 5 · Antes de publicar",
			"trampa": "Con enojo se escribe más rápido, ¿no?",
			"pregunta": "Tuviste una pelea con una amistad y, con mucho enojo, quieres contar en redes lo que pasó. ¿Qué es lo mejor?",
			"opciones": [
				"Lo publico, pero sin poner su nombre ni su foto.",
				"Lo subo a mis historias, que se borran solas en 24 horas.",
				"Espero a calmarme y hablo con esa persona en privado.",
			],
			"correcta": 2,
			"bien": "¡Quinta señal! Lo que se publica con enojo puede quedar para siempre; hablar en privado repara mejor.",
			"mal": "Pista: todos sabrán de quién hablas y una historia se puede capturar. ¿Qué evita herir a alguien en público?",
			"ayuda": "Lo que publicas con enojo se queda en internet. Mejor date un tiempo.",
		},
	],
	# --- Nivel 4: Bosque de las Conexiones ---
	4: [
		{
			"titulo": "Reto 1 · Las redes gemelas",
			"trampa": "Dos redes gratis... ¿cuál será la de verdad?",
			"pregunta": "En el centro comercial aparecen dos redes abiertas: “Mall_WiFi_Gratis” y “Mall WiFi Gratis”. Necesitas entrar a tu correo. ¿Qué haces?",
			"opciones": [
				"Me conecto a la que tenga más señal, que debe ser la oficial.",
				"Me conecto a cualquiera; total, solo voy a revisar el correo.",
				"Uso mis datos móviles, porque una puede ser una copia falsa.",
			],
			"correcta": 2,
			"bien": "¡Primera antena! Una red gemela imita el nombre de la real para engañarte, por ejemplo con páginas falsas que piden tu clave.",
			"mal": "Pista: cualquiera puede crear una red con un nombre parecido, y más señal no la hace real. ¿Hay otra forma de conectarte?",
			"ayuda": "Dos redes con casi el mismo nombre pueden ser una trampa. ¿Hay otra forma de conectarte?",
		},
		{
			"titulo": "Reto 2 · La computadora prestada",
			"trampa": "Qué cómoda es una sesión que nadie cierra.",
			"pregunta": "Entraste a tu cuenta escolar en una computadora de la biblioteca. ¿Qué haces antes de irte?",
			"opciones": [
				"Cierro la pestaña del navegador; con eso la cuenta ya queda cerrada.",
				"Cierro sesión y cierro el navegador sin guardar la clave.",
				"Apago la pantalla y le aviso al encargado que ya terminé.",
			],
			"correcta": 1,
			"bien": "¡Segunda antena! Cerrar la pestaña no cierra la sesión: la siguiente persona podría entrar a tu cuenta.",
			"mal": "Pista: la sesión puede seguir abierta aunque ya no la veas. ¿Qué la termina de verdad?",
			"ayuda": "La próxima persona que use esa computadora podría entrar a tu cuenta.",
		},
		{
			"titulo": "Reto 3 · La conexión no privada",
			"trampa": "Los avisos del navegador nadie los lee...",
			"pregunta": "Desde un wifi público abres tu red social y el navegador avisa: “La conexión no es privada”. ¿Qué haces?",
			"opciones": [
				"No continúo; me desconecto y entro luego desde una red de confianza.",
				"Toco “Avanzado” y “Continuar”, porque es una página que uso siempre.",
				"Entro, pero cambio mi contraseña apenas inicie sesión, por si acaso.",
			],
			"correcta": 0,
			"bien": "¡Tercera antena! Ese aviso puede significar que alguien se metió en medio de tu conexión.",
			"mal": "Pista: si alguien espía esa red, verá todo lo que escribas allí, incluso una contraseña nueva.",
			"ayuda": "Ese aviso del navegador es una alarma. No la ignores.",
		},
		{
			"titulo": "Reto 4 · La red recordada",
			"trampa": "Tu celular confía en mí. Ya nos conocemos.",
			"pregunta": "Usaste una vez el wifi abierto de un café y tu celular quedó en “Conectar automáticamente”. ¿Qué es lo mejor?",
			"opciones": [
				"Lo dejo así; ya la usé antes y nunca me pasó nada malo.",
				"Olvido esa red, porque otra red podría copiar su nombre.",
				"Dejo el wifi siempre encendido para que el celular elija la mejor red.",
			],
			"correcta": 1,
			"bien": "¡Cuarta antena! Un celular que se conecta solo puede caer en una red falsa con el mismo nombre.",
			"mal": "Pista: tu celular reconoce la red por su nombre, y cualquiera puede ponerle ese nombre a otra red.",
			"ayuda": "Si tu celular se conecta solo, podría conectarse a una red falsa con el mismo nombre.",
		},
		{
			"titulo": "Reto 5 · La sesión desconocida",
			"trampa": "Saludos desde otra ciudad. ¿Me reconoces?",
			"pregunta": "Tu red social muestra una sesión abierta en un dispositivo que no reconoces, en otra ciudad. ¿Qué haces?",
			"opciones": [
				"Cierro esa sesión, cambio la clave y activo los dos pasos.",
				"Solo cambio la contraseña; con eso el intruso ya debería salir.",
				"Espero un día por si era mi propio celular con otra ubicación.",
			],
			"correcta": 0,
			"bien": "¡Quinta antena! Cerrar la sesión saca al intruso y el segundo paso evita que vuelva a entrar.",
			"mal": "Pista: cambiar la clave no siempre cierra las sesiones abiertas, y esperar le da tiempo al intruso.",
			"ayuda": "Si no reconoces ese dispositivo, alguien más podría estar usando tu cuenta.",
		},
	],
	# --- Nivel 5: Núcleo de CyberLand ---
	5: [
		{
			"titulo": "Reto 1 · La cuenta secuestrada",
			"trampa": "Tus contactos ya recibieron mi mensajito.",
			"pregunta": "Alguien cambió tu contraseña y desde tu cuenta está pidiendo dinero a tus contactos. ¿Qué haces primero?",
			"opciones": [
				"Creo una cuenta nueva y aviso desde ahí que la vieja ya no es mía.",
				"Recupero la cuenta por la vía oficial y aviso a mis contactos.",
				"Espero a que el intruso se aburra y luego le pido ayuda a un adulto.",
			],
			"correcta": 1,
			"bien": "¡Primera cerradura asegurada! Recuperar la cuenta por la vía oficial y alertar a tus contactos detiene el daño.",
			"mal": "Pista: si abandonas la cuenta o esperas, el intruso sigue usando tu nombre. ¿Cómo recuperas el control?",
			"ayuda": "Primero recupera el control de tu cuenta y avisa a los demás para que no caigan.",
		},
		{
			"titulo": "Reto 2 · El archivo extraño",
			"trampa": "Esa computadora ahora trabaja para mí.",
			"pregunta": "Abriste “tarea_final.exe”, que te mandaron, y la computadora se puso lenta y abre ventanas sola. ¿Cuál es el mejor primer paso?",
			"opciones": [
				"Lo desconecto de internet y aviso a un adulto o al encargado.",
				"Borro el archivo de Descargas, reinicio y sigo con mi tarea.",
				"Descargo un “limpiador” gratis que me recomendaron en un video.",
			],
			"correcta": 0,
			"bien": "¡Segunda cerradura asegurada! Desconectar evita que el programa dañino envíe datos o se propague.",
			"mal": "Pista: borrar el archivo no quita lo que ya se instaló, y un limpiador desconocido puede ser otra trampa.",
			"ayuda": "Cuando algo se infecta, lo primero es aislarlo y pedir ayuda.",
		},
		{
			"titulo": "Reto 3 · El orden de las claves",
			"trampa": "Correo, juego y red social... ¡todo con una llave!",
			"pregunta": "Te robaron la contraseña del correo, y era la misma de tu juego y de tu red social. ¿Cuál es el mejor orden?",
			"opciones": [
				"Primero el correo; luego las demás, cada una con su propia clave.",
				"Solo cambio la del correo, porque fue la única que me robaron.",
				"Empiezo por el juego, que es la cuenta que más uso todos los días.",
			],
			"correcta": 0,
			"bien": "¡Tercera cerradura asegurada! Quien controla tu correo puede restablecer todas tus otras cuentas.",
			"mal": "Pista: la misma clave abre tres puertas, y una de ellas sirve para recuperar las otras. ¿Cuál cierras primero?",
			"ayuda": "Piensa: ¿con qué cuenta se recuperan todas las demás?",
		},
		{
			"titulo": "Reto 4 · El chantaje",
			"trampa": "Tengo algo tuyo... y lo sabes.",
			"pregunta": "Alguien te escribe: “Tengo tus fotos y chats privados. Mándame dinero o los publico”. ¿Qué haces?",
			"opciones": [
				"No respondo y borro todos los chats para que nadie los vea nunca.",
				"Le pago una sola vez y le pido que borre todo; así me deja en paz.",
				"No pago ni respondo, guardo pruebas y se lo cuento a un adulto.",
			],
			"correcta": 2,
			"bien": "¡Cuarta cerradura asegurada! Pagar no detiene el chantaje; las pruebas y un adulto sí ayudan a denunciarlo.",
			"mal": "Pista: si pagas, pedirá más, y si borras, pierdes las pruebas. No tienes que enfrentarlo a solas.",
			"ayuda": "Pagar no garantiza nada. Esto se le cuenta a un adulto de inmediato.",
		},
		{
			"titulo": "Reto 5 · El Error Central",
			"trampa": "Volveré a entrar por la misma puerta.",
			"pregunta": "Ya recuperaste tu cuenta después de un hackeo. ¿Qué evita mejor que vuelva a pasar?",
			"opciones": [
				"Pongo una contraseña nueva, parecida a la anterior para no olvidarla.",
				"Activo dos pasos, uso claves distintas y averiguo cómo entraron.",
				"Cambio la contraseña cada semana, aunque siga usando la misma en todo.",
			],
			"correcta": 1,
			"bien": "¡Núcleo restaurado! Entender cómo pasó y cerrar cada puerta es lo que evita un nuevo incidente.",
			"mal": "Pista: una clave parecida se adivina rápido, y cambiarla seguido no sirve si es la misma en todo.",
			"ayuda": "Piensa en cómo entró el intruso y en qué le impediría volver aunque tenga tu clave.",
		},
	],
}

# --- Frases de las amenazas ---
# lo que dice cada amenaza cuando fallas (burlas), cuando la descubres (derrotas)
# y cuando le das clic (truco, explica cómo engaña)
const AMENAZAS := {
	"phish": {
		"burlas": ["¡Picaste el anzuelo!", "¡Ja! Caíste en mi trampa.", "¡Otro clic para mi colección!"],
		"derrotas": ["¡Me descubriste!", "¡Glub! Se me cayó el disfraz.", "¡Revisaste quién escribía!"],
		"truco": "Soy Phish: me disfrazo de premios, bancos o amigos y te apuro para que des tus datos sin pensar.",
	},
	"glitch": {
		"burlas": ["¡Clave adivinada!", "¡Gracias por tus datos!", "¡Puerta abierta para mí!"],
		"derrotas": ["¡Bzzt! Me bloqueaste.", "¡Esa clave no la puedo romper!", "¡Error: acceso denegado!"],
		"truco": "Soy Glitch: me cuelo por claves débiles o repetidas y por los datos que publicas sin pensar.",
	},
	"shadow": {
		"burlas": ["¡Más gente se está riendo!", "¡El chisme sigue creciendo!", "¡Así me hago más grande!"],
		"derrotas": ["¡No, guardaste pruebas!", "¡Le contaste a un adulto!", "¡Sin público no soy nada!"],
		"truco": "Soy Shadow: crezco cuando la gente reenvía burlas y cuando quien sufre el acoso se queda callado.",
	},
	"clon": {
		"burlas": ["¡Te conectaste a la red falsa!", "¡Ahora veo lo que haces!", "¡Sesión atrapada!"],
		"derrotas": ["¡Detectaste la copia!", "¡Cerraste la puerta a tiempo!", "¡No caíste en mi red!"],
		"truco": "Soy Clon: copio el nombre de redes reales y me aprovecho de las sesiones que quedan abiertas.",
	},
	"error": {
		"burlas": ["¡El sistema sigue infectado!", "¡Más errores para el núcleo!", "¡Así no me vas a detener!"],
		"derrotas": ["¡Incidente resuelto!", "¡Sistema restaurado!", "¡Mi código se borra!"],
		"final": "¡Imposible! ¡El núcleo está a salvo!",
		"truco": "Soy Error: aparezco cuando algo ya salió mal. Me vences actuando con calma y en el orden correcto.",
	},
}



# --- Consulta ---
# devuelve la lista de retos de un nivel (nivel.gd la pide al empezar)
static func retos(nivel: int) -> Array:
	return RETOS.get(nivel, [])
