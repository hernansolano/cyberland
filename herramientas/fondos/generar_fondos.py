# Arma los escenarios de los seis niveles como nodos dentro de sus escenas (escenas/niveles/nivel_*.tscn).
# No forma parte del juego. Se usó para pasar los fondos, que antes eran una sola imagen SVG por nivel,
# a nodos de Godot: cada árbol, casa, barco o carro es su propio Sprite2D, las baldosas van en un
# TileMapLayer y solo lo liso (agua, caminos, cielo) queda como un SVG pequeño. Ver escena_godot.py.
# Después de esa pasada, los escenarios se retocan a mano en el editor de Godot.
# OJO: volver a correrlo reemplaza el nodo Mundo de las seis escenas (y lo que se haya retocado en él).
# Uso: py herramientas/fondos/generar_fondos.py
#
# Los sprites son de Kenney (kenney.nl, licencia CC0), guardados en herramientas/fondos/kenney/;
# el juego usa una copia en assets/sprites/kenney/.
#
# Las coordenadas son las mismas del nivel: y = 0 es el suelo de inicio y hacia arriba es negativo.
# Cada escenario va de x = -300 a 1580 y de y = -(alto + 700) a 600.
# "alto" sale de la última fila del nivel: alto = -(y_ultima_fila - 310) - 80.
import math
import os
import random

import escena_godot

AQUI = os.path.dirname(os.path.abspath(__file__))
ESCENAS = os.path.join(AQUI, "..", "..", "escenas", "niveles")
X0, ANCHO = -300, 1880
IZQ, DER = 280, 1262  # bordes del camino: a la izquierda queda la orilla donde esperan las amenazas


# ------------------------------------------------------------------ piezas básicas
class Svg:
    """Va anotando el escenario por capas: baldosas, dibujos vectoriales y sprites, en el orden en que se ven."""

    def __init__(self, alto):
        self.alto = alto
        self.top = -alto - 700
        self.defs = []
        self.capas = []
        self.pendientes = []  # sombra o brillo que se cuelga del próximo sprite

    def capa(self, nombre, dibujo="Dibujo"):
        """Empieza una capa nueva (un Node2D dentro de Mundo). Lo que se agregue después queda encima."""
        self.capas.append({"nombre": nombre, "dibujo": dibujo, "vectores": [], "suelos": [], "sprites": []})

    def add(self, s):
        c = self.capas[-1]
        if c["sprites"]:
            c["tarde"] = c.get("tarde", 0) + 1  # dibujo que se pone debajo de sprites que iban antes
        c["vectores"].append(s)

    def lineal(self, id_, paradas, vertical=True):
        x2, y2 = ("0", "1") if vertical else ("1", "0")
        st = "".join('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (o, c, a) for o, c, a in paradas)
        self.defs.append('<linearGradient id="%s" x1="0" y1="0" x2="%s" y2="%s">%s</linearGradient>' % (id_, x2, y2, st))
        return "url(#%s)" % id_

    def radial(self, id_, paradas):
        st = "".join('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (o, c, a) for o, c, a in paradas)
        self.defs.append('<radialGradient id="%s" cx="0.5" cy="0.5" r="0.5">%s</radialGradient>' % (id_, st))
        return "url(#%s)" % id_

    def sprite(self, nombre):
        """Tamaño del dibujo del png (sin el borde transparente)."""
        _, (x0, y0, x1, y1) = escena_godot.info(nombre)
        return nombre, x1 - x0, y1 - y0

    def pon(self, nombre, x, y, alto=None, ancho=None, ancla="pie", voltear=False, giro=0, op=1.0):
        """Coloca un sprite. ancla "pie": (x, y) es el centro de abajo; "centro": el centro."""
        _, w, h = self.sprite(nombre)
        k = (alto / h) if alto else (ancho / w) if ancho else 1.0
        self.capas[-1]["sprites"].append({"textura": nombre, "x": x, "y": y, "k": k, "ancla": ancla,
                                          "voltear": voltear, "giro": giro, "op": op, "hijos": self.pendientes})
        self.pendientes = []
        return w * k, h * k

    def brillo(self, x, y, r, color):
        """Resplandor redondo detrás del próximo sprite (queda como su hijo Brillo)."""
        self.pendientes.append({"tipo": "brillo", "x": x, "y": y, "r": r, "color": color})

    def mosaico(self, nombres, x0, y0, x1, y1, lado, rng, nombre="Suelo"):
        """Llena un rectángulo con baldosas (escogidas al azar de la lista): un TileMapLayer."""
        celdas, j, y = [], 0, y0
        while y < y1:
            i, x = 0, x0
            while x < x1:
                celdas.append((i, j, rng.choice(nombres)))
                x += lado
                i += 1
            y += lado
            j += 1
        self.capas[-1]["suelos"].append({"nombre": nombre, "x0": x0, "y0": y0, "lado": lado, "celdas": celdas})


def f(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def f3(v):
    return ("%.3f" % v).rstrip("0").rstrip(".")


def rect(x, y, w, h, fill, op=1.0, rx=0):
    return '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" opacity="%s"/>' % (f(x), f(y), f(w), f(h), f(rx), fill, op)


def circ(cx, cy, r, fill, op=1.0):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="%s"/>' % (f(cx), f(cy), f(r), fill, op)


def elip(cx, cy, rx, ry, fill, op=1.0):
    return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" opacity="%s"/>' % (f(cx), f(cy), f(rx), f(ry), fill, op)


def camino(d, fill="none", op=1.0, stroke="none", sw=0, cap="round"):
    return ('<path d="%s" fill="%s" opacity="%s" stroke="%s" stroke-width="%s" stroke-linecap="%s" stroke-linejoin="round"/>'
            % (d, fill, op, stroke, f(sw), cap))


def poli(pts, fill, op=1.0):
    return camino("M" + " L".join("%s %s" % (f(x), f(y)) for x, y in pts) + " Z", fill, op)


def suave(pts, cerrar=False):
    """Curva suave que pasa cerca de los puntos (une los puntos medios con curvas)."""
    d = "M%s %s" % (f(pts[0][0]), f(pts[0][1]))
    for i in range(1, len(pts) - 1):
        mx, my = (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2
        d += " Q%s %s %s %s" % (f(pts[i][0]), f(pts[i][1]), f(mx), f(my))
    d += " L%s %s" % (f(pts[-1][0]), f(pts[-1][1]))
    return d + (" Z" if cerrar else "")


def borde_ondulado(x, y_ini, y_fin, amp, rng, paso=60):
    """Puntos de una orilla vertical con curvas (de abajo hacia arriba)."""
    fase = rng.uniform(0, 6)
    pts, y = [], y_ini
    while y > y_fin:
        pts.append((x + math.sin(y / 140 + fase) * amp + rng.uniform(-amp * 0.3, amp * 0.3), y))
        y -= paso
    pts.append((x, y_fin))
    return pts


def orillas(s, rng, color_tierra, color_borde, ancho_borde, amp=14):
    """Tierra a los dos lados del camino, con el borde curvo."""
    alto = s.alto
    izq = borde_ondulado(IZQ, 30, -alto - 30, amp, rng)
    der = borde_ondulado(DER, 30, -alto - 30, amp, rng)
    s.add(camino(suave([(X0, 30)] + izq + [(X0, -alto - 30)], True), color_tierra))
    s.add(camino(suave([(X0 + ANCHO, 30)] + der + [(X0 + ANCHO, -alto - 30)], True), color_tierra))
    s.add(camino(suave(izq), stroke=color_borde, sw=ancho_borde))
    s.add(camino(suave(der), stroke=color_borde, sw=ancho_borde))


def resplandor(s, id_, color):
    return s.radial(id_, [(0, color, 0.55), (0.5, color, 0.18), (1, color, 0)])


def sombra(s, x, y, ancho, op=0.22):
    """Sombra ovalada debajo del próximo sprite (queda como su hijo Sombra)."""
    s.pendientes.append({"tipo": "sombra", "x": x, "y": y, "rx": ancho / 2, "ry": ancho * 0.13, "op": op})


def filas(alto):
    """Altura de cada fila de cuadros (cada 270 px a partir de -230)."""
    n = 2 if alto < 1000 else 5
    return [-230 - 270 * k for k in range(n)]


def huecos(alto):
    """Centro de los espacios libres entre filas, donde se ve el piso."""
    return [y - 135 for y in filas(alto)]


def orilla_izq(rng, alto, n):
    """Puntos en la orilla izquierda (lo que se ve va de x = 0 a 280) y fuera de cámara."""
    return [(rng.uniform(-280, IZQ - 40), rng.uniform(-alto + 20, -20)) for _ in range(n)]


def orilla_der(rng, alto, n):
    return [(rng.uniform(DER + 30, 1560), rng.uniform(-alto + 20, -20)) for _ in range(n)]


def por_altura(pts):
    return sorted(pts, key=lambda p: p[1])


def estrellas(s, rng, n, y_min, y_max, color="#ffffff"):
    for _ in range(n):
        x, y = rng.uniform(-280, 1560), rng.uniform(y_min, y_max)
        r = rng.uniform(1, 2.6)
        s.add(circ(x, y, r, color, round(rng.uniform(0.4, 0.95), 2)))
        if r > 2.3:
            s.add(camino("M%s %s h12 M%s %s v12" % (f(x - 6), f(y), f(x), f(y - 6)), stroke=color, sw=1, op=0.5))


def nubes(s, pts, op=0.95):
    for cx, cy, k in pts:
        for dx, dy, r in [(-40, 8, 26), (0, 0, 36), (42, 6, 28), (16, -16, 26)]:
            s.add(circ(cx + dx * k, cy + dy * k, r * k, "#ffffff", op))


def kenney(prefijo, numeros):
    return ["%s%03d" % (prefijo, n) for n in numeros]


ARBOLES_VERDES = kenney("foliage/foliagePack_", [7, 8, 9, 10, 11, 38, 39, 41, 42])
ARBOLES_OTONO = kenney("foliage/foliagePack_", [13, 14, 16, 17, 44, 45, 47])
PINOS = kenney("foliage/foliagePack_", [5, 6, 37])
FLORES = kenney("foliage/foliagePack_", [1, 2, 3, 4])
MATAS = kenney("foliage/foliagePack_", [50, 51, 52, 53])
HIERBAS = kenney("foliage/foliagePack_", [19, 20, 21])
ROCAS = kenney("foliage/foliagePack_", [54, 55, 56, 57, 58])


def arbol(s, nombre, x, y, alto, voltear=False):
    _, w, h = s.sprite(nombre)
    sombra(s, x, y, w * alto / h * 0.9)
    s.pon(nombre, x, y, alto=alto, voltear=voltear)


# ------------------------------------------------------------------ tutorial: pradera con arroyo
def practica(alto):
    s, rng = Svg(alto), random.Random(7)
    s.capa("Pradera", "Terreno")
    pasto = ["tower/towerDefense_tile024", "tower/towerDefense_tile157", "tower/towerDefense_tile162"]
    s.mosaico(pasto, X0, -alto - 100, X0 + ANCHO, 600, 112, rng, "Pasto")
    # caminito de arena que sube por el centro
    pts = [(640 + math.sin(y / 230) * 120, y) for y in range(620, int(-alto) - 160, -60)]
    s.add(camino(suave(pts), stroke="#c99a52", sw=330))
    s.add(camino(suave(pts), stroke="#f3d79a", sw=300))
    for _ in range(int(alto / 4)):
        y = rng.uniform(-alto - 100, 560)
        x = 640 + math.sin(y / 230) * 120 + rng.uniform(-130, 130)
        s.add(circ(x, y, rng.uniform(2, 5), "#d9b571", 0.8))
    # arroyo que cruza entre las dos filas, con su puente de madera
    y_a = huecos(alto)[1]
    borde = [(x, y_a + math.sin(x / 120) * 10) for x in range(-300, 1601, 50)]
    s.add(camino(suave(borde), stroke="#e9f7c8", sw=96))
    s.add(camino(suave(borde), stroke="#5fc6ee", sw=78))
    s.add(camino(suave(borde), stroke="#8fdcf7", sw=40))
    for _ in range(26):
        x = rng.uniform(-280, 1560)
        s.add(camino("M%s %s q12 -5 24 0" % (f(x), f(y_a + math.sin(x / 120) * 10 + rng.uniform(-20, 20))), stroke="#ffffff", sw=3, op=0.7))
    for x in [60, 180, 1320, 1450]:
        s.pon("pirate/tile_71", x, y_a + math.sin(x / 120) * 10, alto=60, ancla="centro", giro=rng.uniform(0, 360))
    y_p = y_a + math.sin(640 / 120) * 10
    s.add(rect(540, y_p - 62, 200, 124, "#7a4a24", rx=8))
    for k in range(9):
        s.add(rect(546, y_p - 58 + k * 13, 188, 11, "#c98a4a" if k % 2 == 0 else "#b87a3e", rx=3))
    s.add(rect(536, y_p - 66, 10, 132, "#5c3618", rx=4))
    s.add(rect(734, y_p - 66, 10, 132, "#5c3618", rx=4))
    # flores, matas y piedras en los huecos y en la orilla
    s.capa("Plantas")
    cosas = []
    for y in huecos(alto)[:1]:
        for x in range(300, 1260, 70):
            cosas.append((x + rng.uniform(-20, 20), y + rng.uniform(-40, 40)))
    cosas += orilla_izq(rng, alto, 40) + orilla_der(rng, alto, 30)
    for x, y in por_altura(cosas):
        if abs(x - 640 - math.sin(y / 230) * 120) < 160 or abs(y - y_a) < 60:
            continue  # no tapa el caminito ni el arroyo
        r = rng.random()
        if r < 0.55:
            s.pon(rng.choice(FLORES), x, y, alto=rng.uniform(28, 40))
        elif r < 0.8:
            s.pon(rng.choice(HIERBAS), x, y, alto=rng.uniform(24, 34))
        elif r < 0.92:
            s.pon(rng.choice(MATAS), x, y, alto=rng.uniform(34, 46), voltear=rng.random() < 0.5)
        else:
            s.pon(rng.choice(ROCAS), x, y, alto=rng.uniform(26, 36))
    # árboles grandes en las orillas (fuera de donde está la amenaza)
    s.capa("Arboles")
    for x, y in por_altura([(-220, -40), (-90, -250), (-240, -480), (30, -660), (1330, -60), (1460, -300), (1300, -560), (1480, -700)]):
        arbol(s, rng.choice(ARBOLES_VERDES), x, y, rng.uniform(190, 250), rng.random() < 0.5)
    # suelo de inicio con un jardín
    s.capa("Jardin")
    for x in range(-280, 1580, 36):
        if abs(x - 640) > 220:
            s.pon(rng.choice(FLORES), x + rng.uniform(-8, 8), rng.uniform(70, 130), alto=rng.uniform(30, 40))
    for x, y in [(70, 210), (1220, 220)]:
        arbol(s, rng.choice(ARBOLES_VERDES), x, y, 230)
    # cielo, colinas y salida
    s.capa("Horizonte", "Cielo")
    cielo = s.lineal("cielo", [(0, "#62b8ff", 1), (1, "#d9f3ff", 1)])
    s.add(rect(X0, s.top, ANCHO, 640, cielo))
    s.add(circ(1150, -alto - 520, 120, resplandor(s, "sol", "#fff59d")))
    s.add(circ(1150, -alto - 520, 54, "#ffe45c"))
    nubes(s, [(120, -alto - 560, 1), (520, -alto - 610, 1.2), (900, -alto - 470, 0.9), (1400, -alto - 600, 1.1)])
    s.add(camino(suave([(X0, -alto - 40)] + [(x, -alto - 230 - math.sin(x / 260) * 70) for x in range(-300, 1601, 100)] + [(1580, -alto - 40)], True), "#9bd67e"))
    s.add(camino(suave([(X0, -alto - 40)] + [(x, -alto - 160 - math.cos(x / 200) * 45) for x in range(-300, 1601, 100)] + [(1580, -alto - 40)], True), "#6fc25a"))
    for x in range(-280, 1600, 95):
        if abs(x - 640) > 170:
            s.pon(rng.choice(ARBOLES_VERDES), x + rng.uniform(-20, 20), -alto - 110, alto=rng.uniform(120, 170), voltear=rng.random() < 0.5)
    s.add(rect(X0, -alto - 110, ANCHO, 18, "#4e9f3d", 0.6))
    return s


# ------------------------------------------------------------------ nivel 1: río al atardecer
def rio(alto):
    s, rng = Svg(alto), random.Random(21)
    s.capa("Rio", "Agua")
    agua = s.lineal("agua", [(0, "#14b3ad", 1), (1, "#0b8e90", 1)])
    centro = s.lineal("centro", [(0, "#ffffff", 0), (0.5, "#ffffff", 0.14), (1, "#ffffff", 0)], vertical=False)
    s.add(rect(X0, -alto - 40, ANCHO, alto + 80, agua))
    s.add(rect(IZQ, -alto - 40, DER - IZQ, alto + 80, centro))
    # reflejos del atardecer
    for i in range(int(alto / 5)):
        x, y = rng.uniform(IZQ + 30, DER - 70), rng.uniform(-alto + 10, -10)
        w = rng.uniform(20, 70)
        s.add(camino("M%s %s q%s -5 %s 0" % (f(x), f(y), f(w / 2), f(w)), stroke="#ffb38a" if i % 2 == 0 else "#ffffff", sw=3, op=round(rng.uniform(0.3, 0.6), 2)))
    # en los huecos: botes, rocas con algas, hojas flotando y troncos
    s.capa("Barcos")
    for k, y in enumerate(huecos(alto)):
        xs = [rng.uniform(340, 560), rng.uniform(700, 900), rng.uniform(1020, 1200)]
        rng.shuffle(xs)
        if k % 2 == 0:  # un barco grande navegando de lado
            s.pon("pirate/ship (%d)" % rng.choice([3, 4, 5, 6, 7, 9]), xs[0], y, alto=210, ancla="centro", giro=rng.choice([90, -90]) + rng.uniform(-6, 6))
        else:
            s.pon("pirate/" + rng.choice(["dinghyLarge1", "dinghyLarge2", "dinghyLarge3"]), xs[0], y, alto=96, ancla="centro", giro=90 + rng.uniform(-20, 20))
        s.pon("pirate/" + rng.choice(["tile_65", "tile_66", "tile_67"]), xs[1], y, alto=80, ancla="centro", giro=rng.uniform(0, 360))
        for _ in range(3):
            s.pon("pirate/" + rng.choice(["tile_70", "tile_71", "tile_72"]), xs[2] + rng.uniform(-40, 40), y + rng.uniform(-30, 30), alto=rng.uniform(44, 60), ancla="centro", giro=rng.uniform(0, 360))
    # playas de arena a los lados
    s.capa("Orillas", "Arena")
    arena = s.lineal("arena", [(0, "#ffe3a3", 1), (1, "#f2c77e", 1)], vertical=False)
    orillas(s, rng, arena, "#ffffff", 14)
    for _ in range(int(alto / 2)):  # granitos de arena
        x = rng.choice([rng.uniform(-290, IZQ - 20), rng.uniform(DER + 20, 1570)])
        s.add(circ(x, rng.uniform(-alto - 30, 20), rng.uniform(2, 4), "#e0a85e", 0.6))
    # barcos grandes junto a la orilla derecha (se asoman) y fuera de cámara
    for k, y in enumerate(range(-120, int(-alto), -330)):
        s.pon("pirate/ship (%d)" % rng.choice([3, 4, 5, 6, 7, 9]), 1335 if k % 2 == 0 else 1420, y, alto=230, ancla="centro", giro=rng.choice([0, 180]) + rng.uniform(-12, 12))
    # palmeras, matas, piedras y conchas en la arena
    cosas = orilla_izq(rng, alto, 60) + orilla_der(rng, alto, 24)
    for x, y in por_altura(cosas):
        if 90 < x < 250 and rng.random() < 0.5:
            continue  # deja libre el lugar de la amenaza
        r = rng.random()
        if r < 0.35:
            s.pon("pirate/" + rng.choice(["tile_70", "tile_71", "tile_72"]), x, y, alto=rng.uniform(70, 100), ancla="centro", giro=rng.uniform(0, 360))
        elif r < 0.6:
            s.pon(rng.choice(MATAS), x, y, alto=rng.uniform(30, 44), voltear=rng.random() < 0.5)
        elif r < 0.8:
            s.pon(rng.choice(ROCAS), x, y, alto=rng.uniform(26, 40))
        else:
            s.add(circ(x, y, 7, "#ff9fb5"))
            s.add(circ(x, y, 3, "#ffffff"))
    for x, y in por_altura([(-230, -100), (-120, -620), (-250, -900), (-140, -1350), (40, -1520)]):
        arbol(s, rng.choice(ARBOLES_VERDES), x, y, rng.uniform(190, 240), rng.random() < 0.5)
    # playa de inicio
    s.capa("Playa", "Arena")
    playa = s.lineal("playa", [(0, "#ffe3a3", 1), (1, "#e9b56c", 1)])
    borde = [(x, 4 + math.sin(x / 110) * 8) for x in range(-300, 1601, 50)]
    s.add(camino(suave([(X0, 600), (X0, 4)] + borde + [(1580, 600)], True), playa))
    s.add(camino(suave(borde), stroke="#ffffff", sw=10, op=0.8))
    for x, y in [(70, 160), (1220, 170)]:
        s.pon("pirate/tile_72", x, y, alto=120, ancla="centro", giro=rng.uniform(0, 360))
    for x in range(-260, 1580, 120):
        if abs(x - 640) > 220:
            s.pon(rng.choice(ROCAS + MATAS), x + rng.uniform(-30, 30), rng.uniform(80, 140), alto=rng.uniform(30, 42))
    # cielo del atardecer con sol, colinas y aves
    s.capa("Horizonte", "Cielo")
    cielo = s.lineal("cielo", [(0, "#ff6b4a", 1), (0.45, "#ffa585", 1), (0.8, "#ffc6c0", 1), (1, "#f7a8c4", 1)])
    s.add(rect(X0, s.top, ANCHO, 700, cielo))
    s.add(circ(640, -alto - 150, 240, resplandor(s, "sol", "#ffd166")))
    s.add(circ(640, -alto - 150, 95, "#ffd166"))
    s.add(circ(640, -alto - 150, 70, "#ffe29a"))
    s.add(camino(suave([(X0, -alto - 60)] + [(x, -alto - 170 - math.sin(x / 230) * 60) for x in range(-300, 1601, 100)] + [(1580, -alto - 60)], True), "#b45a6a", 0.85))
    for _ in range(9):
        x, y = rng.uniform(-200, 1500), rng.uniform(-alto - 640, -alto - 380)
        w = rng.uniform(10, 18)
        s.add(camino("M%s %s q%s -%s %s 0 q%s -%s %s 0" % (f(x), f(y), f(w / 2), f(w / 2), f(w), f(w / 2), f(w / 2), f(w)), stroke="#5a2a3a", sw=2.5))
    s.add(rect(X0, -alto - 100, ANCHO, 140, playa))
    s.add(camino(suave([(x, -alto - 10 + math.sin(x / 110) * 8) for x in range(-300, 1601, 50)]), stroke="#ffffff", sw=10, op=0.8))
    for x in range(-260, 1600, 150):
        if abs(x - 640) > 200:
            s.pon(rng.choice(ARBOLES_VERDES), x + rng.uniform(-30, 30), -alto - 60, alto=rng.uniform(130, 180), voltear=rng.random() < 0.5)
    return s


# ------------------------------------------------------------------ nivel 2: castillo al anochecer
def castillo(alto):
    s, rng = Svg(alto), random.Random(5)
    # pasto afuera y patio de piedra adentro
    s.capa("Patio", "Murallas")
    s.mosaico(["medieval/medievalTile_57", "medieval/medievalTile_58"], X0, -alto - 100, X0 + ANCHO, 40, 96, rng, "Pasto")
    s.mosaico(["medieval/medievalTile_01", "medieval/medievalTile_02"], IZQ, -alto - 100, DER, 40, 96, rng, "Piedra")
    # alfombra real con rombos dorados
    s.add(rect(690, -alto - 40, 170, alto + 80, "#7b2fbf"))
    s.add(rect(698, -alto - 40, 7, alto + 80, "#f2c94c"))
    s.add(rect(845, -alto - 40, 7, alto + 80, "#f2c94c"))
    for y in range(-80, int(-alto), -120):
        s.add(poli([(775, y - 22), (797, y), (775, y + 22), (753, y)], "#f2c94c", 0.7))
    # murallas con almenas a los dos lados del patio
    for x in [IZQ - 22, DER - 22]:
        s.add(rect(x, -alto - 40, 44, alto + 80, "#8a8fa3"))
        s.add(rect(x + 4, -alto - 40, 36, alto + 80, "#a9aec2"))
        for y in range(int(-alto) - 40, 40, 36):
            s.add(rect(x + 4, y, 36, 16, "#c3c8d8", rx=3))
    # torres redondas sobre la muralla, con antorcha
    for k, y in enumerate(range(-100, int(-alto), -270)):
        for x in [IZQ, DER]:
            s.add(circ(x, y, 40, "#6f7488"))
            s.add(circ(x, y, 32, "#9aa0b6"))
            for a in range(8):
                ang = a * math.tau / 8
                s.add(rect(x + math.cos(ang) * 34 - 6, y + math.sin(ang) * 34 - 6, 12, 12, "#c3c8d8", rx=2))
            s.brillo(x, y, 70, "#ffb703")
            s.pon("medieval/medievalEnvironment_20", x, y + 14, alto=40)
    # en los huecos: barriles, estatuas, puestos y gente del pueblo
    s.capa("Mercado")
    puestos = ["medieval/medievalStructure_07", "medieval/medievalStructure_22", "medieval/medievalStructure_12"]
    for y in huecos(alto):
        for x in [rng.uniform(330, 520), rng.uniform(930, 1180)]:
            s.pon(rng.choice(puestos), x, y + 40, alto=80)
        for _ in range(4):
            s.pon("medieval/medievalUnit_%02d" % rng.randint(1, 24), rng.uniform(320, 1220), y + rng.uniform(-30, 40), alto=40)
    # afuera: casas, molinos, bosque y rocas
    s.capa("Afueras")
    casas = ["medieval/medievalStructure_%02d" % n for n in [9, 16, 17, 18, 19, 20, 21, 23]]
    cosas = orilla_izq(rng, alto, 26) + orilla_der(rng, alto, 20)
    for x, y in por_altura(cosas):
        if 60 < x < 260 and rng.random() < 0.7:
            continue  # deja libre el lugar de la amenaza
        r = rng.random()
        if r < 0.35:
            s.pon(rng.choice(casas), x, y, alto=rng.uniform(100, 130))
        elif r < 0.75:
            s.pon("medieval/medievalEnvironment_%02d" % rng.choice([1, 2, 3, 21]), x, y, alto=rng.uniform(70, 100))
        else:
            s.pon("medieval/medievalEnvironment_%02d" % rng.choice([7, 8, 9, 12, 19]), x, y, alto=rng.uniform(36, 56))
    for y in range(-300, int(-alto), -500):
        s.pon("medieval/medievalStructure_02", 40, y, alto=110)
    # entrada: pasto con un camino de piedra hasta el portón
    s.capa("Entrada", "Borde")
    s.mosaico(["medieval/medievalTile_57", "medieval/medievalTile_58"], X0, 0, X0 + ANCHO, 600, 96, rng, "Pasto")
    s.mosaico(["medieval/medievalTile_01", "medieval/medievalTile_02"], 448, 0, 832, 600, 96, rng, "Camino")
    s.add(rect(X0, -10, ANCHO, 20, "#c9a7ff"))
    for x in [70, 1210]:
        s.pon("medieval/medievalStructure_06", x, 200, alto=170)
    # cielo del anochecer, luna y el castillo al fondo
    s.capa("Horizonte", "Cielo")
    cielo = s.lineal("cielo", [(0, "#24104a", 1), (0.6, "#7a3d9a", 1), (1, "#ff9a8b", 1)])
    s.add(rect(X0, s.top, ANCHO, 700, cielo))
    estrellas(s, rng, 70, s.top + 20, -alto - 380, "#fff8d6")
    s.add(circ(1080, -alto - 520, 120, resplandor(s, "luna", "#f5f0d0")))
    s.add(circ(1080, -alto - 520, 50, "#f5f0d0"))
    s.add(circ(1102, -alto - 534, 44, "#3a1d5e"))
    s.add(rect(X0, -alto - 180, ANCHO, 100, "#4b3f6b"))
    for x in range(-300, 1580, 70):
        s.add(rect(x, -alto - 210, 40, 32, "#4b3f6b"))
    for x in [230, 1050]:
        s.add(rect(x - 50, -alto - 380, 100, 300, "#5a4d80"))
        for x2 in range(x - 55, x + 55, 30):
            s.add(rect(x2, -alto - 405, 20, 28, "#5a4d80"))
        s.add(poli([(x - 64, -alto - 402), (x, -alto - 500), (x + 64, -alto - 402)], "#c0392b"))
        s.add(rect(x - 12, -alto - 320, 24, 36, "#ffd166", rx=12))
        s.add(circ(x, -alto - 302, 54, resplandor(s, "ventana%d" % x, "#ffd166")))
        s.add(rect(x - 2, -alto - 560, 4, 60, "#ffffff"))
        s.add(poli([(x + 2, -alto - 560), (x + 42, -alto - 548), (x + 2, -alto - 536)], "#f2c94c"))
    s.capa("Salida", "Borde")
    s.mosaico(["medieval/medievalTile_01", "medieval/medievalTile_02"], X0, -alto - 95, X0 + ANCHO, -alto + 40, 96, rng, "Piedra")
    s.add(rect(X0, -alto - 12, ANCHO, 16, "#c9a7ff"))
    return s


# ------------------------------------------------------------------ nivel 3: ciudad al anochecer
def ciudad(alto):
    s, rng = Svg(alto), random.Random(33)
    s.capa("Avenida", "Calle")
    # aceras de baldosas y avenida
    s.add(rect(X0, -alto - 40, ANCHO, alto + 80, "#9fb3c8"))
    for y in range(int(-alto) - 40, 40, 48):
        for x in range(-300, 1580, 48):
            s.add(rect(x + 2, y + 2, 44, 44, "#b4c6d9" if (x // 48 + y // 48) % 2 else "#a9bcd0", rx=4))
    asfalto = s.lineal("asfalto", [(0, "#3a4a63", 1), (0.5, "#46597b", 1), (1, "#3a4a63", 1)], vertical=False)
    s.add(rect(IZQ + 20, -alto - 40, DER - IZQ - 40, alto + 80, asfalto))
    s.add(rect(IZQ + 14, -alto - 40, 8, alto + 80, "#e8eef5"))
    s.add(rect(DER - 22, -alto - 40, 8, alto + 80, "#e8eef5"))
    for y in range(-40, int(-alto), -90):
        for x in [612, 932]:
            s.add(rect(x, y, 10, 50, "#ffffff", 0.7, rx=3))
    # en los huecos: paso de cebra y carros
    carros = ["racing/car_%s_%d" % (c, n) for c in ["blue", "red", "yellow", "green", "black"] for n in [1, 2, 3, 5]]
    for k, y in enumerate(huecos(alto)):
        if k % 2 == 0:
            for x in range(IZQ + 40, DER - 40, 54):
                s.add(rect(x, y - 40, 32, 80, "#ffffff", 0.85, rx=3))
        else:  # carros subiendo y bajando por sus carriles
            s.pon(rng.choice(carros), 456, y, alto=100, ancla="centro", giro=180)
            s.pon(rng.choice(carros), 772, y + 10, alto=100, ancla="centro")
            s.pon(rng.choice(carros), 1086, y - 6, alto=100, ancla="centro")
    # a la izquierda: árboles, faroles y bancas sobre la acera
    s.capa("Acera", "Faroles")
    for y in range(-60, int(-alto), -180):
        if rng.random() < 0.5:
            s.pon("racing/tree_" + rng.choice(["large", "small"]), rng.uniform(30, 110), y, alto=rng.uniform(90, 120), ancla="centro")
        else:
            s.pon("racing/" + rng.choice(["barrel_blue", "barrel_red", "cone_straight", "tires_red"]), rng.uniform(40, 120), y, alto=36, ancla="centro")
    for k, y in enumerate(range(-150, int(-alto), -260)):
        for x in [IZQ - 10, DER + 10]:
            s.add(rect(x - 3, y, 6, 56, "#9aa6b8"))
            s.add(circ(x, y, 64, resplandor(s, "farol%d%d" % (k, x), "#bff0ff")))
            s.add(circ(x, y, 9, "#e8fbff"))
    # edificios a los dos lados (techos vistos desde arriba)
    s.capa("Edificios")
    techos = ["scifi/scifiStructure_%02d" % n for n in [4, 5, 6, 7, 8, 9, 10]]
    for lado in [(-300, -60), (1300, 1580)]:
        y = -alto - 40
        while y < 0:
            h = rng.uniform(170, 240)
            x = rng.uniform(*lado)
            s.pon(rng.choice(techos), x, y + h, alto=h * 1.05)
            y += h
    # plaza de inicio
    s.capa("Plaza", "Piso")
    s.add(rect(X0, 0, ANCHO, 600, "#26476e"))
    for y in range(14, 600, 46):
        for x in range(-300, 1580, 92):
            s.add(rect(x + (23 if (y // 46) % 2 else 0), y, 88, 42, "#2f5888", rx=4))
    s.add(rect(X0, -8, ANCHO, 16, "#7fd3ff"))
    for x in [70, 210, 1070, 1210]:
        s.add(rect(x - 46, 54, 92, 92, "#3a6f9e", rx=12))
        s.pon("racing/tree_large", x, 100, alto=100, ancla="centro")
    for x in [140, 1140]:
        s.pon("racing/" + rng.choice(["barrel_blue", "cone_straight"]), x, 130, alto=34, ancla="centro")
    # cielo, edificios del fondo y antena
    s.capa("Horizonte", "Cielo")
    cielo = s.lineal("cielo", [(0, "#122a5c", 1), (0.6, "#2c67b5", 1), (1, "#ffb27a", 1)])
    s.add(rect(X0, s.top, ANCHO, 700, cielo))
    estrellas(s, rng, 40, s.top + 20, -alto - 450)
    ventana = "#ffe27a"
    x = -300.0
    while x < 1580:
        w, h = rng.uniform(70, 140), rng.uniform(150, 340)
        s.add(rect(x, -alto - 90 - h, w - 8, h, rng.choice(["#163457", "#1d3f6a", "#25497a"])))
        for fy in range(int(-alto - 90 - h) + 16, int(-alto - 110), 26):
            for fx in range(int(x) + 10, int(x + w) - 20, 22):
                if rng.random() < 0.45:
                    s.add(rect(fx, fy, 10, 10, rng.choice([ventana, ventana, "#7fe3ff", "#ff9ecf"])))
        x += w
    s.add(rect(632, -alto - 560, 16, 200, "#bfe6ff"))
    for r in [40, 70, 100]:
        a1, a2 = math.pi + 0.7, math.tau - 0.7
        x1, y1 = 640 + math.cos(a1) * r, -alto - 560 + math.sin(a1) * r
        x2, y2 = 640 + math.cos(a2) * r, -alto - 560 + math.sin(a2) * r
        s.add(camino("M%s %s A%s %s 0 0 1 %s %s" % (f(x1), f(y1), r, r, f(x2), f(y2)), stroke="#7ff0ff", sw=6, op=0.8))
    s.add(circ(640, -alto - 560, 40, resplandor(s, "punta", "#ffd23f")))
    s.add(circ(640, -alto - 560, 11, "#ffd23f"))
    s.add(rect(X0, -alto - 95, ANCHO, 140, "#26476e"))
    s.add(rect(X0, -alto - 12, ANCHO, 16, "#7fd3ff"))
    return s


# ------------------------------------------------------------------ nivel 4: bosque al anochecer
def bosque(alto):
    s, rng = Svg(alto), random.Random(44)
    s.capa("Bosque", "Sendero")
    s.mosaico(["medieval/medievalTile_57", "medieval/medievalTile_58"], X0, -alto - 100, X0 + ANCHO, 40, 96, rng, "Pasto")
    # sendero de tierra
    pts = [(775 + math.sin(y / 260) * 90, y) for y in range(80, int(-alto) - 100, -60)]
    s.add(camino(suave(pts), stroke="#7a5230", sw=500))
    s.add(camino(suave(pts), stroke="#a8743f", sw=460))
    for _ in range(int(alto / 4)):
        y = rng.uniform(-alto - 40, 40)
        x = 775 + math.sin(y / 260) * 90 + rng.uniform(-220, 220)
        s.add(circ(x, y, rng.uniform(2, 5), "#8d5f33", 0.8))
    # tinte del anochecer sobre todo el suelo
    s.add(rect(X0, -alto - 100, ANCHO, alto + 140, "#1b1450", 0.28))
    # líneas de red que cruzan el bosque
    for y in huecos(alto):
        a, b = (IZQ + 20, y + 30), (DER - 20, y - 30)
        s.add(camino("M%s %s L%s %s" % (f(a[0]), f(a[1]), f(b[0]), f(b[1])), stroke="#6ef0b4", sw=3, op=0.35))
        for k in range(8):
            s.add(circ(a[0] + (b[0] - a[0]) * k / 7, a[1] + (b[1] - a[1]) * k / 7, 6, "#6ef0b4", 0.6))
    # en los huecos: troncos, hongos que brillan y flores
    s.capa("Claros")
    for k, y in enumerate(huecos(alto)):
        s.pon("medieval/medievalEnvironment_05", rng.uniform(380, 560), y + 20, ancho=110)
        for _ in range(4):
            x = rng.uniform(320, 1220)
            s.brillo(x, y - 12, 34, "#c77dff")
            s.pon("scifi/scifiEnvironment_%02d" % rng.choice([18, 19, 19]), x, y + 10, alto=rng.uniform(44, 64))
        for _ in range(3):
            s.pon(rng.choice(FLORES), rng.uniform(320, 1220), y + rng.uniform(-30, 40), alto=30)
        for x in [rng.uniform(300, 420), rng.uniform(1150, 1240)]:
            arbol(s, rng.choice(ARBOLES_VERDES + ARBOLES_OTONO), x, y + 50, rng.uniform(110, 130), rng.random() < 0.5)
    # árboles a los lados, verdes y de otoño
    s.capa("Arboles")
    cosas = orilla_izq(rng, alto, 26) + orilla_der(rng, alto, 30)
    for x, y in por_altura(cosas):
        if 60 < x < 260 and rng.random() < 0.6:
            continue  # deja libre el lugar de la amenaza
        nombre = rng.choice(ARBOLES_VERDES + ARBOLES_OTONO + PINOS)
        arbol(s, nombre, x, y, rng.uniform(150, 220), rng.random() < 0.5)
    for y in range(-200, int(-alto), -300):
        s.pon(rng.choice(MATAS), DER + 20, y, alto=46)
    # antenas pequeñas
    s.capa("Luces", "Luces")
    for y in range(-260, int(-alto), -300):
        for x in [40, 1240]:
            s.add(camino("M%s %s l-14 0 l14 -60 l14 60 z" % (f(x), f(y)), stroke="#9aa6b8", sw=3))
            s.add(circ(x, y - 66, 44, resplandor(s, "ant%d%d" % (y, x), "#d4ff5c")))
            s.add(circ(x, y - 66, 7, "#d4ff5c"))
    # luciérnagas
    for i in range(int(alto / 14)):
        x, y = rng.uniform(-260, 1560), rng.uniform(-alto + 10, -10)
        s.add(circ(x, y, 10, "#d4ff5c", 0.18))
        s.add(circ(x, y, 2.5, "#eaffb0"))
    # claro de inicio
    s.capa("Inicio", "Tinte")
    s.mosaico(["medieval/medievalTile_57", "medieval/medievalTile_58"], X0, 0, X0 + ANCHO, 600, 96, rng, "Pasto")
    s.add(rect(X0, 0, ANCHO, 600, "#1b1450", 0.28))
    s.add(rect(X0, -8, ANCHO, 16, "#6ef0b4"))
    for x in [70, 210, 1070, 1210]:
        arbol(s, rng.choice(ARBOLES_OTONO), x, 180, 190)
    for i in range(30):
        x = rng.uniform(-280, 1560)
        if abs(x - 640) > 200:
            s.pon(rng.choice(FLORES + HIERBAS), x, rng.uniform(60, 130), alto=30)
    # cielo con aurora, pinos y la antena grande
    s.capa("Horizonte", "Cielo")
    cielo = s.lineal("cielo", [(0, "#05101c", 1), (1, "#163450", 1)])
    s.add(rect(X0, s.top, ANCHO, 700, cielo))
    estrellas(s, rng, 80, s.top + 20, -alto - 250)
    for banda, (color, op) in enumerate([("#6ef0b4", 0.45), ("#5ad7ff", 0.35), ("#c77dff", 0.3)]):
        pts = [(-300 + k * 47, s.top + 200 + banda * 60 + math.sin(k * 0.45 + banda) * 40) for k in range(42)]
        s.add(camino(suave(pts), stroke=color, sw=30 - banda * 6, op=op))
    for i in range(22):
        x = -300 + i * 88 + rng.uniform(-10, 10)
        s.pon(rng.choice(PINOS + ["foliage/foliagePack_012"]), x, -alto - 70, alto=rng.uniform(160, 240))
    s.capa("Torre", "Torre")
    s.add(camino("M640 %s L640 %s M600 %s L640 %s L680 %s" % (f(-alto - 90), f(-alto - 380), f(-alto - 90), f(-alto - 300), f(-alto - 90)), stroke="#9aa6b8", sw=6))
    for r in [34, 60, 86]:
        a1, a2 = -math.pi * 0.8, -math.pi * 0.2
        x1, y1 = 640 + math.cos(a1) * r, -alto - 388 + math.sin(a1) * r
        x2, y2 = 640 + math.cos(a2) * r, -alto - 388 + math.sin(a2) * r
        s.add(camino("M%s %s A%s %s 0 0 1 %s %s" % (f(x1), f(y1), r, r, f(x2), f(y2)), stroke="#d4ff5c", sw=5, op=0.65))
    s.add(circ(640, -alto - 388, 50, resplandor(s, "torre", "#d4ff5c")))
    s.add(circ(640, -alto - 388, 12, "#d4ff5c"))
    s.add(rect(X0, -alto - 95, ANCHO, 140, "#1f4a2c"))
    s.add(rect(X0, -alto - 12, ANCHO, 16, "#6ef0b4"))
    return s


# ------------------------------------------------------------------ nivel 5: núcleo
def nucleo(alto):
    s, rng = Svg(alto), random.Random(55)
    oro = "#ffcf3f"
    # suelo rojizo con cristales afuera y piso de metal con circuitos adentro
    s.capa("Piso", "Circuitos")
    s.mosaico(["scifi/scifiTile_41", "scifi/scifiTile_42"], X0, -alto - 100, X0 + ANCHO, 40, 96, rng, "Suelo")
    centro = s.lineal("centro", [(0, "#241b06", 1), (0.5, "#33280c", 1), (1, "#241b06", 1)], vertical=False)
    s.add(rect(IZQ, -alto - 40, DER - IZQ, alto + 80, centro))
    for x in range(IZQ, DER + 1, 62):
        s.add(rect(x, -alto - 40, 2, alto + 80, "#4a3a10"))
    for y in range(0, int(-alto) - 40, -62):
        s.add(rect(IZQ, y, DER - IZQ, 2, "#4a3a10"))
    for _ in range(int(alto / 14)):
        y = rng.uniform(-alto + 20, -20)
        x0 = rng.uniform(IZQ + 20, DER - 220)
        x1 = x0 + rng.uniform(80, 200)
        op = round(rng.uniform(0.35, 0.7), 2)
        s.add(camino("M%s %s H%s l30 -30" % (f(x0), f(y), f(x1)), stroke=oro, sw=3, op=op))
        s.add(circ(x0, y, 5, oro, op))
        s.add(circ(x1 + 30, y - 30, 5, oro, op))
    s.add(rect(695, -alto - 40, 160, alto + 80, "#3a2a08"))
    s.add(rect(703, -alto - 40, 6, alto + 80, oro, 0.8))
    s.add(rect(841, -alto - 40, 6, alto + 80, oro, 0.8))
    s.add(rect(IZQ - 6, -alto - 40, 12, alto + 80, oro))
    s.add(rect(DER - 6, -alto - 40, 12, alto + 80, oro))
    # en los huecos: robots trabajando, cajas y chips encendidos
    s.capa("Taller")
    for k, y in enumerate(huecos(alto)):
        for x in [rng.uniform(330, 520), rng.uniform(950, 1200)]:
            s.brillo(x, y, 60, oro)
            s.pon("scifi/scifiStructure_%02d" % rng.choice([2, 3, 11, 14, 15]), x, y + 40, alto=70)
        for _ in range(3):
            s.pon("scifi/scifiUnit_%02d" % rng.choice([1, 2, 3, 4, 5, 12, 13, 14, 15, 16]), rng.uniform(330, 1200), y + rng.uniform(-30, 40), alto=42)
    # afuera: edificios, cristales y plantas
    s.capa("Afueras")
    edificios = ["scifi/scifiStructure_%02d" % n for n in [4, 5, 6, 7, 8, 9, 10]]
    cosas = orilla_izq(rng, alto, 26) + orilla_der(rng, alto, 22)
    for x, y in por_altura(cosas):
        if 60 < x < 260 and rng.random() < 0.7:
            continue  # deja libre el lugar de la amenaza
        r = rng.random()
        if r < 0.3:
            s.pon(rng.choice(edificios), x, y, alto=rng.uniform(110, 140))
        elif r < 0.75:
            nombre = "scifi/scifiEnvironment_%02d" % rng.choice([9, 10, 11, 12, 13])
            s.brillo(x, y - 30, 50, "#7fe3ff")
            s.pon(nombre, x, y, alto=rng.uniform(70, 96))
        else:
            s.pon("scifi/scifiEnvironment_%02d" % rng.choice([4, 5, 14, 15, 17]), x, y, alto=rng.uniform(50, 76))
    # piso de inicio
    s.capa("Inicio", "Plataforma")
    s.mosaico(["scifi/scifiTile_41", "scifi/scifiTile_42"], X0, 0, X0 + ANCHO, 600, 96, rng, "Suelo")
    s.add(rect(400, 0, 480, 600, "#2f240a"))
    for y in range(20, 600, 60):
        s.add(rect(400, y, 480, 2, "#4a3a10"))
    s.add(rect(394, 0, 6, 600, oro))
    s.add(rect(880, 0, 6, 600, oro))
    s.add(rect(X0, -8, ANCHO, 16, oro))
    for x in [70, 210, 1070, 1210]:
        s.brillo(x, 90, 56, "#fff1a8")
        s.pon("scifi/scifiStructure_%02d" % rng.choice([1, 12, 16]), x, 130, alto=80)
    # el núcleo brillante
    s.capa("Horizonte", "Nucleo")
    cielo = s.lineal("cielo", [(0, "#0b0802", 1), (1, "#2a1f07", 1)])
    s.add(rect(X0, s.top, ANCHO, 700, cielo))
    c = (640, -alto - 330)
    s.add(circ(c[0], c[1], 340, resplandor(s, "nucleo", oro)))
    for k in range(16):
        a = k * math.tau / 16
        s.add(camino("M%s %s L%s %s" % (f(c[0] + math.cos(a) * 150), f(c[1] + math.sin(a) * 150), f(c[0] + math.cos(a) * 340), f(c[1] + math.sin(a) * 340)), stroke=oro, sw=6, op=0.25))
    s.add('<circle cx="%s" cy="%s" r="120" fill="none" stroke="%s" stroke-width="16"/>' % (f(c[0]), f(c[1]), oro))
    s.add('<circle cx="%s" cy="%s" r="86" fill="none" stroke="#fff1a8" stroke-width="6"/>' % (f(c[0]), f(c[1])))
    s.add(circ(c[0], c[1], 60, "#3a2a08"))
    s.add(circ(c[0], c[1], 34, oro))
    s.add(circ(c[0], c[1], 16, "#fff8d6"))
    for _ in range(60):
        s.add(rect(rng.uniform(-280, 1560), rng.uniform(s.top + 20, -alto - 120), 4, 4, "#ffe08a", round(rng.uniform(0.3, 0.8), 2)))
    s.capa("Torres")
    for x in [150, 380, 900, 1130]:
        s.brillo(x, -alto - 150, 60, "#7fe3ff")
        s.pon("scifi/scifiStructure_%02d" % rng.choice([4, 5, 10]), x, -alto - 80, alto=150)
    s.capa("Salida", "Borde")
    s.add(rect(X0, -alto - 95, ANCHO, 140, "#241b07"))
    s.add(rect(X0, -alto - 12, ANCHO, 16, oro))
    return s


# ------------------------------------------------------------------ generar
FONDOS = {"practica": (practica, 730), "rio": (rio, 1540), "castillo": (castillo, 1540),
          "ciudad": (ciudad, 1540), "bosque": (bosque, 1540), "nucleo": (nucleo, 1540)}

ESCENA = {"practica": "nivel_tutorial", "rio": "nivel_1", "castillo": "nivel_2",
          "ciudad": "nivel_3", "bosque": "nivel_4", "nucleo": "nivel_5"}

if __name__ == "__main__":
    mundos = {nombre: funcion(alto) for nombre, (funcion, alto) in FONDOS.items()}
    escena_godot.preparar_baldosas(mundos.values())
    for nombre, s in mundos.items():
        limite = (X0, s.top, X0 + ANCHO, 600)
        ruta = os.path.join(ESCENAS, ESCENA[nombre] + ".tscn")
        n = escena_godot.escribir_escena(ruta, nombre, s, limite)
        for c in s.capas:
            if c.get("tarde"):
                print("   aviso:", c["nombre"], c["tarde"], "dibujos quedan debajo de sprites anteriores")
        print(nombre, "capas:", len([c for c in s.capas if c["vectores"] or c["suelos"] or c["sprites"]]), "sprites:", n)
