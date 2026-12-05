# Utilidades para editar el trabajo escrito (Semestral ADP) sin perder su formato.
# Herramienta de documentación: no forma parte del juego.
import copy
import os
import re
import ast

from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from PIL import Image

W_P, W_R, W_T, W_TBL, W_TR, W_TC = (qn(x) for x in ("w:p", "w:r", "w:t", "w:tbl", "w:tr", "w:tc"))
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
ANCHO_IMAGEN = 5038725  # EMU (14 cm), igual que las figuras originales
PREFIJO_CAPTURA = "captura:"

ROMANOS = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
           (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def romano(n: int) -> str:
    s = ""
    for v, r in ROMANOS:
        while n >= v:
            s += r
            n -= v
    return s


# ---------------------------------------------------------------- lectura
def texto(el) -> str:
    """Texto de un párrafo (los tabuladores se devuelven como \\t)."""
    out = []
    for n in el.iter(W_T, qn("w:tab")):
        if n.tag == W_T:
            out.append(n.text or "")
        elif n.getparent().tag == W_R:
            out.append("\t")
    return "".join(out)


def es_codigo(el) -> bool:
    f = el.find(".//" + qn("w:rFonts"))
    return f is not None and f.get(qn("w:ascii")) == "Courier New"


def tiene_imagen(el) -> bool:
    return el.find(".//" + qn("w:drawing")) is not None


def estilo(el) -> str:
    s = el.find(qn("w:pPr") + "/" + qn("w:pStyle"))
    return s.get(qn("w:val")) if s is not None else ""


def tiene_sectpr(el) -> bool:
    return el.find(qn("w:pPr") + "/" + qn("w:sectPr")) is not None


def hijos(doc):
    return list(doc.element.body.iterchildren())


def inicio_cuerpo(doc):
    """Primer elemento del cuerpo: el título 1. INTRODUCCIÓN."""
    for el in hijos(doc):
        if el.tag == W_P and estilo(el) == "Heading1":
            return el
    raise RuntimeError("No se encontró el primer Heading 1")


def elementos_cuerpo(doc):
    els = hijos(doc)
    i = els.index(inicio_cuerpo(doc))
    return [e for e in els[i:] if e.tag in (W_P, W_TBL)]


def parrafos_cuerpo(doc):
    return [e for e in elementos_cuerpo(doc) if e.tag == W_P]


def buscar(doc, inicio: str, *, contiene=False, todos=False):
    """Párrafo del cuerpo (no código) cuyo texto empieza con `inicio` (o lo contiene)."""
    r = []
    for p in parrafos_cuerpo(doc):
        if es_codigo(p):
            continue
        t = texto(p)
        if (inicio in t) if contiene else t.startswith(inicio):
            r.append(p)
    if todos:
        return r
    if len(r) != 1:
        raise RuntimeError(f"Se esperaba 1 párrafo con {inicio!r} y hay {len(r)}")
    return r[0]


def siguiente(el, n=1):
    for _ in range(n):
        el = el.getnext()
    return el


def anterior(el, n=1):
    for _ in range(n):
        el = el.getprevious()
    return el


# ---------------------------------------------------------------- escritura
def clonar(el):
    c = copy.deepcopy(el)
    for n in c.iter():
        for a in list(n.attrib):
            if a.startswith("{" + W14 + "}"):
                del n.attrib[a]
    for n in c.iter(qn("w:lastRenderedPageBreak")):
        n.getparent().remove(n)
    return c


def _poner_t(r, s):
    for t in r.findall(W_T):
        r.remove(t)
    for t in r.findall(qn("w:tab")):
        r.remove(t)
    partes = s.split("\t")
    for i, parte in enumerate(partes):
        if i:
            r.append(r.makeelement(qn("w:tab"), {}))
        t = r.makeelement(W_T, {})
        t.text = parte
        t.set(XML_SPACE, "preserve")
        r.append(t)


def poner_texto(p, s):
    """Reemplaza el texto del párrafo conservando el formato de su primera corrida."""
    runs = [r for r in p.findall(W_R)]
    for h in p.findall(qn("w:hyperlink")):
        p.remove(h)
    if not runs:
        r = p.makeelement(W_R, {})
        p.append(r)
        runs = [r]
    for r in runs[1:]:
        p.remove(r)
    for n in runs[0]:
        if n.tag not in (qn("w:rPr"),):
            runs[0].remove(n)
    _poner_t(runs[0], s)
    return p


def poner_rotulo(p, rotulo, s):
    """Párrafo de dos corridas (rótulo en negrita + texto): pies de figura y entradas de índice."""
    runs = p.findall(W_R)
    _poner_t(runs[0], rotulo)
    for n in list(runs[0]):
        if n.tag == qn("w:lastRenderedPageBreak"):
            runs[0].remove(n)
    _poner_t(runs[1], s)
    for r in runs[2:]:
        p.remove(r)


def insertar_despues(ref, *nuevos):
    for n in nuevos:
        ref.addnext(n)
        ref = n
    return ref


def insertar_antes(ref, *nuevos):
    for n in nuevos:
        ref.addprevious(n)
    return nuevos[-1]


def borrar(*els):
    for e in els:
        e.getparent().remove(e)


# ---------------------------------------------------------------- plantillas
class Plantillas:
    """Copias de párrafos y tablas reales del documento, para crear elementos con el mismo formato."""

    def __init__(self, doc):
        cuerpo = [p for p in parrafos_cuerpo(doc)]
        def primero(cond):
            for p in cuerpo:
                if cond(p):
                    return clonar(p)
            raise RuntimeError("plantilla no encontrada")
        self.h1 = primero(lambda p: estilo(p) == "Heading1")
        self.h2 = primero(lambda p: estilo(p) == "Heading2")
        self.h3 = primero(lambda p: estilo(p) == "Heading3")
        self.cuerpo = primero(lambda p: estilo(p) == "" and not es_codigo(p) and len(texto(p)) > 200
                              and p.find(".//" + qn("w:ind")) is not None)
        self.lista = primero(lambda p: estilo(p) == "ListParagraph")
        self.imagen = primero(tiene_imagen)
        self.pie = primero(lambda p: re.match(r"Figura \S+\. ", texto(p)) is not None
                           and tiene_imagen(p.getprevious()))
        self.pie_codigo = primero(lambda p: re.match(r"Figura \S+\. ", texto(p)) is not None
                                  and es_codigo(p.getprevious()))
        self.codigo = primero(lambda p: es_codigo(p) and p.find(qn("w:pPr")) is None)
        self.tabla_num = primero(lambda p: re.fullmatch(r"TABLA \S+", texto(p)) is not None)
        self.tabla_tit = clonar(self._tit(doc))
        self.ref = primero(lambda p: re.match(r"(\[|\(|\{R:)\S+?(\]|\)|\})\t", texto(p)) is not None)

    @staticmethod
    def _tit(doc):
        for p in parrafos_cuerpo(doc):
            if re.fullmatch(r"TABLA \S+", texto(p)):
                return p.getnext()

    def _con(self, base, s):
        p = clonar(base)
        poner_texto(p, s)
        return p

    def titulo(self, nivel, s):
        return self._con({1: self.h1, 2: self.h2, 3: self.h3}[nivel], s)

    def parrafo(self, s):
        return self._con(self.cuerpo, s)

    def item(self, s):
        return self._con(self.lista, s)

    def referencia(self, clave, s):
        p = clonar(self.ref)
        runs = p.findall(W_R)
        _poner_t(runs[0], clave)
        _poner_t(runs[1], "\t" + s)
        for r in runs[2:]:  # el resto del texto de la referencia copiada
            p.remove(r)
        return p

    def pie_figura(self, clave, s, codigo=False):
        p = clonar(self.pie_codigo if codigo else self.pie)
        poner_rotulo(p, f"Figura {clave}. ", s)
        return p

    def lineas_codigo(self, lineas):
        out = []
        for i, l in enumerate(lineas):
            p = clonar(self.codigo)
            poner_texto(p, l.replace("\t", "    ") or " ")
            if i == 0:
                ppr = p.makeelement(qn("w:pPr"), {})
                sp = ppr.makeelement(qn("w:spacing"), {qn("w:before"): "240"})
                ppr.append(sp)
                p.insert(0, ppr)
            out.append(p)
        return out

    def titulos_tabla(self, clave, s):
        a = clonar(self.tabla_num)
        poner_texto(a, f"TABLA {clave}")
        b = clonar(self.tabla_tit)
        poner_texto(b, s)
        return a, b


# ---------------------------------------------------------------- imágenes
def _medidas(ruta, ancho=ANCHO_IMAGEN):
    with Image.open(ruta) as im:
        w, h = im.size
    return ancho, int(ancho * h / w)


def _siguiente_docpr(doc):
    ids = [int(n.get("id")) for n in doc.element.body.iter(qn("wp:docPr"))]
    return max(ids + [0]) + 1


def poner_imagen(doc, p_img, ruta, ancho=ANCHO_IMAGEN):
    """Cambia la imagen de un párrafo con dibujo por la de `ruta` (respeta la proporción)."""
    rid, _ = doc.part.get_or_add_image(ruta)
    p_img.find(".//" + qn("a:blip")).set(qn("r:embed"), rid)
    # Marca el origen en el texto alternativo para que sincronizar.py pueda refrescar la captura.
    p_img.find(".//" + qn("wp:docPr")).set("descr", PREFIJO_CAPTURA + os.path.basename(ruta))
    cx, cy = _medidas(ruta, ancho)
    for tag in ("wp:extent", "a:ext"):
        e = p_img.find(".//" + qn(tag))
        e.set("cx", str(cx))
        e.set("cy", str(cy))
    return p_img


def nueva_imagen(doc, pl: Plantillas, ruta, ancho=ANCHO_IMAGEN):
    p = clonar(pl.imagen)
    n = _siguiente_docpr(doc)
    dp = p.find(".//" + qn("wp:docPr"))
    dp.set("id", str(n))
    dp.set("name", f"Imagen {n}")
    return poner_imagen(doc, p, ruta, ancho)


# ---------------------------------------------------------------- tablas
def tabla_de(doc, titulo):
    """Tabla que sigue al párrafo de título (texto exacto, p. ej. 'NIVELES DE CYBERLAND')."""
    p = buscar(doc, titulo)
    t = p.getnext()
    assert t.tag == W_TBL, titulo
    return t


def filas(tbl):
    return tbl.findall(W_TR)


def celdas(tr):
    return tr.findall(W_TC)


def poner_celda(tc, s):
    ps = tc.findall(W_P)
    for p in ps[1:]:
        tc.remove(p)
    poner_texto(ps[0], s)


def texto_celda(tc):
    return "\n".join(texto(p) for p in tc.findall(W_P))


def poner_fila(tr, valores):
    cs = celdas(tr)
    assert len(cs) == len(valores), (len(cs), valores)
    for tc, v in zip(cs, valores):
        if v is not None:
            poner_celda(tc, v)


def llenar_tabla(tbl, datos, modelo=1):
    """Deja la tabla con el encabezado + una fila por elemento de `datos` (clonando la fila `modelo`)."""
    fs = filas(tbl)
    base = clonar(fs[modelo])
    for f in fs[1:]:
        tbl.remove(f)
    for valores in datos:
        f = clonar(base)
        poner_fila(f, valores)
        tbl.append(f)
    soltar_filas(tbl)


def soltar_filas(tbl):
    """Solo el encabezado y la primera fila quedan unidos al título: el resto de la tabla puede pasar
    a la página siguiente (si todas las filas se mantienen juntas, Word deja el título solo en una página)."""
    for tr in filas(tbl)[2:]:
        for k in tr.iter(qn("w:keepNext")):
            k.getparent().remove(k)


def quitar_columna(tbl, idx):
    grid = tbl.find(qn("w:tblGrid"))
    cols = grid.findall(qn("w:gridCol"))
    ancho = int(cols[idx].get(qn("w:w")))
    grid.remove(cols[idx])
    for tr in filas(tbl):
        tr.remove(celdas(tr)[idx])
    return ancho


def ajustar_anchos(tbl, anchos):
    grid = tbl.find(qn("w:tblGrid"))
    for c, a in zip(grid.findall(qn("w:gridCol")), anchos):
        c.set(qn("w:w"), str(a))
    for tr in filas(tbl):
        for tc, a in zip(celdas(tr), anchos):
            tc.find(qn("w:tcPr") + "/" + qn("w:tcW")).set(qn("w:w"), str(a))


def nueva_tabla(pl, tbl_modelo, clave, titulo, datos):
    """Títulos + copia de `tbl_modelo` con `datos` + párrafo separador. Devuelve la lista de elementos."""
    a, b = pl.titulos_tabla(clave, titulo)
    t = clonar(tbl_modelo)
    llenar_tabla(t, datos)
    sep = clonar(tbl_modelo.getnext())
    return [a, b, t, sep]


# ---------------------------------------------------------------- contenido del juego
def leer_retos(raiz):
    src = open(os.path.join(raiz, "scripts", "niveles", "datos_niveles.gd"), encoding="utf-8").read()
    cuerpo = src[src.index("const RETOS := ") + len("const RETOS := "):]
    cuerpo = cuerpo[:cuerpo.index("\n}\n") + 2]
    cuerpo = re.sub(r"(?m)^\s*#[^\n]*", "", cuerpo)
    return ast.literal_eval(cuerpo.strip())


def leer_niveles(raiz):
    """Nombre y región de cada nivel según scripts/juego.gd."""
    src = open(os.path.join(raiz, "scripts", "juego.gd"), encoding="utf-8").read()
    return re.findall(r'\{"nombre": "([^"]+)", "region": "([^"]+)"', src)


def filas_retos(retos):
    out = []
    for i, r in enumerate(retos, 1):
        ops = [("✔ " if j == r["correcta"] else "") + o for j, o in enumerate(r["opciones"])]
        out.append([str(i), r["pregunta"]] + ops)
    return out
