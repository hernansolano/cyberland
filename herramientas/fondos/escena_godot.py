# Escribe un escenario (armado con generar_fondos.py) como nodos dentro de una escena de nivel de Godot.
# No forma parte del juego.
#
#   Mundo (Node2D)
#     <Capa> (Node2D)             una por zona del escenario: Pradera, Arboles, Horizonte...
#       <Suelo> (TileMapLayer)    baldosas de Kenney
#       <Dibujo> (Sprite2D)       lo liso (agua, caminos, cielo): un SVG pequeño en assets/fondos/<mundo>/
#       Arbol, Arbol2... (Sprite2D) cada sprite de Kenney por separado, con su Sombra o su Brillo como hijo
import base64
import math
import os
import random
import re
import shutil
import struct

from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
KENNEY = os.path.join(AQUI, "kenney")
SPRITES = os.path.join(RAIZ, "assets", "sprites", "kenney")  # copia de los png que usa el juego
FONDOS = os.path.join(RAIZ, "assets", "fondos")
LADO_BALDOSA = 128  # todas las baldosas de Kenney que se usan miden 128 x 128

# ------------------------------------------------------------------ nombres de los nodos
# cada sprite se llama por lo que es, como si se hubiera arrastrado al editor y renombrado
NOMBRES = [
    (r"foliagePack_0(05|06|12|37)", "Pino"),
    (r"foliagePack_0(0[1-4])", "Flor"),
    (r"foliagePack_0(19|20|21)", "Hierba"),
    (r"foliagePack_0(5[0-3])", "Arbusto"),
    (r"foliagePack_0(5[4-8])", "Roca"),
    (r"foliagePack_", "Arbol"),
    (r"medievalEnvironment_(01|21)", "Arbol"),
    (r"medievalEnvironment_(02|03)", "Pino"),
    (r"medievalEnvironment_05", "Tronco"),
    (r"medievalEnvironment_(07|08|09)", "Roca"),
    (r"medievalEnvironment_(12|19)", "Arbusto"),
    (r"medievalEnvironment_20", "Antorcha"),
    (r"medievalStructure_02", "Torreon"),
    (r"medievalStructure_06", "Porton"),
    (r"medievalStructure_(07|22)", "Puesto"),
    (r"medievalStructure_12", "Estatua"),
    (r"medievalStructure_", "Casa"),
    (r"medievalUnit_", "Aldeano"),
    (r"dinghy", "Bote"),
    (r"ship", "Barco"),
    (r"pirate/tile_6", "Roca"),
    (r"pirate/tile_7", "Planta"),
    (r"barrel", "Barril"),
    (r"car_", "Carro"),
    (r"cone", "Cono"),
    (r"tires", "Llantas"),
    (r"racing/tree", "Arbol"),
    (r"scifiEnvironment_(04|05)", "Roca"),
    (r"scifiEnvironment_(09|1[0-3])", "Cristal"),
    (r"scifiEnvironment_(14|15|17)", "Planta"),
    (r"scifiEnvironment_(18|19)", "Hongo"),
    (r"scifiStructure_(01|12|16)", "Antena"),
    (r"scifiStructure_(02|03|11)", "Maquina"),
    (r"scifiStructure_(14|15)", "Caja"),
    (r"scifiStructure_", "Edificio"),
    (r"scifiUnit_05", "Camion"),
    (r"scifiUnit_", "Robot"),
]


def nombre_de(textura):
    for patron, nombre in NOMBRES:
        if re.search(patron, textura):
            return nombre
    raise ValueError("sprite sin nombre: " + textura)


# ------------------------------------------------------------------ números como los escribe Godot
def num(v, dec=4):
    v = round(float(v), dec)
    if v == int(v):
        return str(int(v))
    return ("%.*f" % (dec, v)).rstrip("0").rstrip(".")


def vec(x, y, dec=4):
    return "Vector2(%s, %s)" % (num(x, dec), num(y, dec))


def color(hexa, alfa=1.0):
    hexa = hexa.lstrip("#")
    r, g, b = (int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return "%s, %s, %s, %s" % (num(r), num(g), num(b), num(alfa))


# ------------------------------------------------------------------ sprites de Kenney
_info = {}


def info(textura):
    """Tamaño del png original y el rectángulo que ocupa el dibujo (sin el borde transparente)."""
    if textura not in _info:
        img = Image.open(os.path.join(KENNEY, textura + ".png")).convert("RGBA")
        _info[textura] = (img.size, img.getchannel("A").getbbox())
    return _info[textura]


def rotar(x, y, grados):
    a = math.radians(grados)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def colocar(sp):
    """Posición, escala y giro del Sprite2D (centrado) para que el dibujo quede donde lo puso el generador."""
    (W, H), (bx0, by0, bx1, by1) = info(sp["textura"])
    w, h = bx1 - bx0, by1 - by0
    k = max(round(sp["k"], 2), 0.01)
    giro = round(sp["giro"]) % 360
    sx = -k if sp["voltear"] else k
    dy = -h if sp["ancla"] == "pie" else -h / 2
    ox, oy = rotar(sx * (W / 2 - w / 2 - bx0), k * (dy - by0 + H / 2), giro)
    return round(sp["x"] + ox), round(sp["y"] + oy), k, giro


def a_local(px, py, k, giro, x, y):
    """Punto del nivel -> coordenadas dentro del sprite (para colgarle la sombra o el brillo)."""
    lx, ly = rotar(x - px, y - py, -giro)
    return lx / k, ly / k


# ------------------------------------------------------------------ medidas de los dibujos SVG
def _atributos(s):
    return dict(re.findall(r'([\w-]+)="([^"]*)"', s))


def _caja_camino(d):
    xs, ys = [], []
    tok = re.findall(r"[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?", d)
    i, cmd, cx, cy, sx, sy = 0, "M", 0.0, 0.0, 0.0, 0.0
    cuantos = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "A": 7, "Z": 0}

    def toma(n):
        nonlocal i
        v = [float(t) for t in tok[i:i + n]]
        i += n
        return v

    while i < len(tok):
        if tok[i].isalpha():
            cmd = tok[i]
            i += 1
            if cmd in "Zz":
                cx, cy = sx, sy
                continue
        rel, C = cmd.islower(), cmd.upper()
        v = toma(cuantos[C])
        bx, by = (cx, cy) if rel else (0.0, 0.0)
        if C in "MLQ":
            pts = [(bx + v[j], by + v[j + 1]) for j in range(0, len(v), 2)]
            for x, y in pts:
                xs.append(x)
                ys.append(y)
            cx, cy = pts[-1]
            if C == "M":
                sx, sy = cx, cy
                cmd = "l" if rel else "L"
        elif C == "H":
            cx = bx + v[0] if rel else v[0]
            xs.append(cx)
            ys.append(cy)
        elif C == "V":
            cy = by + v[0] if rel else v[0]
            xs.append(cx)
            ys.append(cy)
        elif C == "A":
            r = max(v[0], v[1])
            ex, ey = (bx + v[5], by + v[6])
            for x, y in [(cx, cy), (ex, ey)]:
                xs += [x - r, x + r]
                ys += [y - r, y + r]
            cx, cy = ex, ey
    return min(xs), min(ys), max(xs), max(ys)


def caja(s):
    """Rectángulo que ocupa un elemento SVG (con su borde)."""
    a = _atributos(s)
    etiqueta = re.match(r"<(\w+)", s).group(1)
    g = float(a.get("stroke-width", "0") or 0) / 2 if a.get("stroke", "none") != "none" else 0
    if etiqueta == "rect":
        x, y, w, h = (float(a[c]) for c in ("x", "y", "width", "height"))
        c = (x, y, x + w, y + h)
    elif etiqueta == "circle":
        x, y, r = float(a["cx"]), float(a["cy"]), float(a["r"])
        c = (x - r, y - r, x + r, y + r)
    elif etiqueta == "ellipse":
        x, y, rx, ry = (float(a[k]) for k in ("cx", "cy", "rx", "ry"))
        c = (x - rx, y - ry, x + rx, y + ry)
    elif etiqueta == "path":
        c = _caja_camino(a["d"])
    else:
        raise ValueError(etiqueta)
    return c[0] - g, c[1] - g, c[2] + g, c[3] + g


def escribir_svg(ruta, defs, vectores, limite):
    x0, y0, x1, y1 = limite
    cajas = [caja(v) for v in vectores]
    bx0 = max(math.floor(min(c[0] for c in cajas)) - 2, x0)
    by0 = max(math.floor(min(c[1] for c in cajas)) - 2, y0)
    bx1 = min(math.ceil(max(c[2] for c in cajas)) + 2, x1)
    by1 = min(math.ceil(max(c[3] for c in cajas)) + 2, y1)
    w, h = bx1 - bx0, by1 - by0
    usados = [d for d in defs if re.search(r'id="([^"]+)"', d).group(1) in "".join(vectores)]
    with open(ruta, "w", encoding="utf-8", newline="\n") as a:
        a.write('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="%d %d %d %d">\n'
                '<defs>%s</defs>\n%s\n</svg>\n' % (w, h, bx0, by0, w, h, "".join(usados), "\n".join(vectores)))
    return bx0, by0


# ------------------------------------------------------------------ la escena
class Recursos:
    """ext_resource y sub_resource nuevos de la escena, con ids al estilo de Godot."""

    def __init__(self, primer_numero, semilla):
        self.n = primer_numero
        self.rng = random.Random(semilla)
        self.ext = {}  # ruta -> (tipo, id)
        self.sub = []  # bloques de texto
        self.brillos = {}

    def _sufijo(self):
        return "".join(self.rng.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(5))

    def externo(self, tipo, ruta):
        if ruta not in self.ext:
            self.ext[ruta] = (tipo, "%d_%s" % (self.n, self._sufijo()))
            self.n += 1
        return 'ExtResource("%s")' % self.ext[ruta][1]

    def brillo(self, hexa, lado):
        clave = (hexa, lado)
        if clave not in self.brillos:
            sufijo = self._sufijo()
            self.sub.append('[sub_resource type="Gradient" id="Gradient_%s"]\noffsets = PackedFloat32Array(0, 0.5, 1)\n'
                            'colors = PackedColorArray(%s, %s, %s)\n'
                            % (sufijo, color(hexa, 0.55), color(hexa, 0.18), color(hexa, 0)))
            self.sub.append('[sub_resource type="GradientTexture2D" id="GradientTexture2D_%s"]\n'
                            'gradient = SubResource("Gradient_%s")\nwidth = %d\nheight = %d\nfill = 1\n'
                            'fill_from = Vector2(0.5, 0.5)\nfill_to = Vector2(0.5, 0)\n' % (sufijo, sufijo, lado, lado))
            self.brillos[clave] = 'SubResource("GradientTexture2D_%s")' % sufijo
        return self.brillos[clave]

    def texto_ext(self):
        return "".join('[ext_resource type="%s" path="%s" id="%s"]\n' % (t, r, i) for r, (t, i) in self.ext.items())


def res(ruta_absoluta):
    return "res://" + os.path.relpath(ruta_absoluta, RAIZ).replace("\\", "/")


def copiar_sprite(textura):
    destino = os.path.join(SPRITES, textura + ".png")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    shutil.copyfile(os.path.join(KENNEY, textura + ".png"), destino)
    licencia = os.path.join(KENNEY, textura.split("/")[0], "License.txt")
    if os.path.exists(licencia):
        shutil.copyfile(licencia, os.path.join(os.path.dirname(destino), "License.txt"))
    return destino


def tileset(paquete, texturas):
    """Un TileSet por paquete de Kenney, con una fuente por cada baldosa."""
    ruta = os.path.join(SPRITES, paquete, paquete + "_baldosas.tres")
    texturas = sorted(texturas)
    ext = "".join('[ext_resource type="Texture2D" path="%s" id="%d_baldosa"]\n' % (res(copiar_sprite(t)), i + 1)
                  for i, t in enumerate(texturas))
    subs = "".join('[sub_resource type="TileSetAtlasSource" id="TileSetAtlasSource_%d"]\ntexture = ExtResource("%d_baldosa")\n'
                   'texture_region_size = Vector2i(%d, %d)\n0:0/0 = 0\n\n' % (i + 1, i + 1, LADO_BALDOSA, LADO_BALDOSA)
                   for i in range(len(texturas)))
    fuentes = "".join('sources/%d = SubResource("TileSetAtlasSource_%d")\n' % (i, i + 1) for i in range(len(texturas)))
    with open(ruta, "w", encoding="utf-8", newline="\n") as a:
        a.write('[gd_resource type="TileSet" format=3]\n\n%s\n%s[resource]\ntile_size = Vector2i(%d, %d)\n%s'
                % (ext, subs, LADO_BALDOSA, LADO_BALDOSA, fuentes))
    return ruta, texturas


def datos_baldosas(celdas, fuentes):
    b = struct.pack("<H", 0)
    for i, j, t in celdas:
        b += struct.pack("<hhHHHH", i, j, fuentes.index(t), 0, 0, 0)
    return base64.b64encode(b).decode()


TILESETS = {}


def preparar_baldosas(mundos):
    """Arma los TileSet con las baldosas de todos los mundos juntos: castillo y bosque
    comparten el paquete medieval y cada escena debe ver los mismos números de fuente."""
    usadas = {}
    for s in mundos:
        for c in s.capas:
            for suelo in c["suelos"]:
                for _, _, t in suelo["celdas"]:
                    usadas.setdefault(t.split("/")[0], set()).add(t)
    for paquete, texturas in usadas.items():
        TILESETS[paquete] = tileset(paquete, texturas)
    return TILESETS


def bloques(texto):
    """Divide un .tscn en bloques que empiezan con [ ... ]."""
    partes = re.split(r"\n(?=\[)", texto.strip("\n"))
    return [p.strip("\n") for p in partes]


def nodos_mundo(mundo, s, R, limite):
    """Texto de los nodos del escenario y de sus recursos."""
    carpeta = os.path.join(FONDOS, mundo)
    if os.path.isdir(carpeta):
        shutil.rmtree(carpeta)
    os.makedirs(carpeta)
    tilesets = TILESETS or preparar_baldosas([s])

    out = ['[node name="Mundo" type="Node2D" parent="."]']
    total = 0
    for c in s.capas:
        if not (c["vectores"] or c["suelos"] or c["sprites"]):
            continue
        ruta_capa = "Mundo/" + c["nombre"]
        out.append('[node name="%s" type="Node2D" parent="Mundo"]' % c["nombre"])
        for suelo in c["suelos"]:
            paquete = suelo["celdas"][0][2].split("/")[0]
            ruta_ts, fuentes = tilesets[paquete]
            out.append('[node name="%s" type="TileMapLayer" parent="%s"]\nposition = %s\nscale = %s\n'
                       'tile_map_data = PackedByteArray("%s")\ntile_set = %s'
                       % (suelo["nombre"], ruta_capa, vec(suelo["x0"], suelo["y0"]),
                          vec(suelo["lado"] / LADO_BALDOSA, suelo["lado"] / LADO_BALDOSA),
                          datos_baldosas(suelo["celdas"], fuentes), R.externo("TileSet", res(ruta_ts))))
        if c["vectores"]:
            archivo = os.path.join(carpeta, "%s_%s.svg" % (c["nombre"].lower(), c["dibujo"].lower()))
            x, y = escribir_svg(archivo, s.defs, c["vectores"], limite)
            out.append('[node name="%s" type="Sprite2D" parent="%s"]\nposition = %s\ntexture = %s\ncentered = false'
                       % (c["dibujo"], ruta_capa, vec(x, y), R.externo("Texture2D", res(archivo))))
        cuenta = {}
        for sp in c["sprites"]:
            base = nombre_de(sp["textura"])
            cuenta[base] = cuenta.get(base, 0) + 1
            nombre = base if cuenta[base] == 1 else "%s%d" % (base, cuenta[base])
            px, py, k, giro = colocar(sp)
            lineas = ['[node name="%s" type="Sprite2D" parent="%s"]' % (nombre, ruta_capa)]
            if sp["op"] < 1:
                lineas.append("modulate = Color(1, 1, 1, %s)" % num(sp["op"], 2))
            lineas.append("position = " + vec(px, py))
            if giro:
                lineas.append("rotation = " + num(math.radians(giro if giro <= 180 else giro - 360), 7))
            if k != 1:
                lineas.append("scale = " + vec(k, k))
            lineas.append("texture = " + R.externo("Texture2D", res(copiar_sprite(sp["textura"]))))
            if sp["voltear"]:
                lineas.append("flip_h = true")
            out.append("\n".join(lineas))
            total += 1
            for hijo in sp["hijos"]:
                padre = ruta_capa + "/" + nombre
                if hijo["tipo"] == "sombra":
                    pts = []
                    for a in range(20):
                        t = a * math.tau / 20
                        pts += a_local(px, py, k, giro, hijo["x"] + math.cos(t) * hijo["rx"], hijo["y"] + math.sin(t) * hijo["ry"])
                    out.append('[node name="Sombra" type="Polygon2D" parent="%s"]\nshow_behind_parent = true\n'
                               'color = Color(0, 0, 0, %s)\nantialiased = true\npolygon = PackedVector2Array(%s)'
                               % (padre, num(hijo["op"], 2), ", ".join(num(v, 1) for v in pts)))
                else:  # brillo
                    lx, ly = a_local(px, py, k, giro, hijo["x"], hijo["y"])
                    lado = max(round(2 * hijo["r"] / k), 2)
                    out.append('[node name="Brillo" type="Sprite2D" parent="%s"]\nshow_behind_parent = true\n'
                               'position = %s\ntexture = %s' % (padre, vec(lx, ly, 1), R.brillo(hijo["color"], lado)))
    return out, total


def escribir_escena(ruta_tscn, mundo, s, limite):
    with open(ruta_tscn, encoding="utf-8") as a:
        bs = bloques(a.read())
    # se quita lo que había del escenario (la imagen vieja o una pasada anterior de este script)
    quedan, ids_quitados = [], set()
    for b in bs:
        cab = b.split("\n", 1)[0]
        if cab.startswith("[ext_resource") and ("res://assets/fondos/" in cab or "res://assets/sprites/kenney/" in cab):
            ids_quitados.add(re.search(r'id="([^"]+)"', cab).group(1))
            continue
        if cab.startswith("[sub_resource") and ('type="Gradient"' in cab or 'type="GradientTexture2D"' in cab):
            continue
        if cab.startswith("[node") and ('name="Mundo" ' in cab and 'parent="."' in cab or 'parent="Mundo' in cab):
            quedan.append(None)  # marca el lugar del Mundo
            continue
        quedan.append(b)
    numeros = [int(m) for b in quedan if b and b.startswith("[ext_resource")
               for m in re.findall(r'id="(\d+)_', b.split("\n", 1)[0])]
    R = Recursos(max(numeros) + 1, mundo)
    nodos, total = nodos_mundo(mundo, s, R, limite)
    ext = R.texto_ext().strip("\n").split("\n")
    salida, puesto = [], False
    for i, b in enumerate(quedan):
        if b is None:
            if not puesto:
                salida.extend(nodos)
                puesto = True
            continue
        salida.append(b)
        sigue = next((x for x in quedan[i + 1:] if x is not None), "")
        if b.startswith("[ext_resource") and not sigue.startswith("[ext_resource"):
            salida.extend(ext)
            salida.extend(x.strip("\n") for x in R.sub)
    texto = "\n\n".join(salida) + "\n"
    texto = re.sub(r"(\[ext_resource[^\n]*\])\n\n(?=\[ext_resource)", r"\1\n", texto)  # ext_resource van juntos
    with open(ruta_tscn, "w", encoding="utf-8", newline="\n") as a:
        a.write(texto)
    return total
