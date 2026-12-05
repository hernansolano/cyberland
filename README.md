# CyberLand: Aventura en la Red

Videojuego educativo sobre seguridad digital para estudiantes de 10 a 17 años, hecho en **Godot 4.7** como proyecto semestral de *Animación y Producción Digital* (Universidad Tecnológica de Panamá, FISC, Prof. Ing. Samuel Jiménez).

**Grupo 6:** Tiphany Díaz, María Ferrer, Esteban Pinto y Hernán Solano.

El jugador acompaña al robot **Byte** por seis zonas de CyberLand. En cada reto elige una de tres respuestas (A, B o C). Si acierta, la amenaza huye y Byte sube a la siguiente fila. Si se equivoca, pierde un corazón y recibe una pista.

| Nivel | Zona | Tema | Amenaza | Retos |
|---|---|---|---|---|
| Tutorial | Río de práctica | Cómo se juega: mensajes y páginas falsas | Phishito | 2 |
| 1 | Río de los Engaños | Phishing | Phish | 5 |
| 2 | Castillo de los Secretos | Contraseñas y privacidad | Glitch | 5 |
| 3 | Ciudad Conectada | Ciberacoso | Shadow | 5 |
| 4 | Bosque de las Conexiones | Wi‑Fi y sesiones | Clon | 5 |
| 5 | Núcleo de CyberLand | Respuesta a incidentes | Error Central | 5 |

## Cómo abrirlo

1. Instalar [Godot 4.7](https://godotengine.org/download) (versión estándar).
2. En el gestor de proyectos, **Importar** y elegir `project.godot`.
3. Ejecutar con F5. La escena principal es `escenas/menus/menu_principal.tscn`.

**Controles:** clic en el cuadro de la respuesta. `Esc` o el botón PAUSA abre la pausa. El progreso se guarda en `user://progreso.cfg`.

## Estructura

```
escenas/       menús, niveles y objetos (.tscn)
scripts/       un script por escena; juego.gd es el autoload con el progreso
  niveles/datos_niveles.gd   preguntas, respuestas y pistas de cada nivel
assets/        imágenes, fuentes, música y tema de la interfaz
herramientas/  scripts de apoyo para capturas y para sincronizar el trabajo escrito
```

El trabajo escrito está en `Semestral ADP (corregido).docx` y su versión PDF.

## Créditos

Música: "Smooth Jazz Lounge", de Alex Morgan.
