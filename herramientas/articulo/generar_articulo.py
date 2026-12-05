# -*- coding: utf-8 -*-
"""Genera el artículo IEEE de CyberLand (DOCX y PDF) a partir de articulo/articulo.txt.

Uso (desde la carpeta del proyecto):
    py herramientas/articulo/generar_articulo.py            -> DOCX + PDF (el PDF requiere Word)
    py herramientas/articulo/generar_articulo.py --sin-pdf  -> solo DOCX

Formato de la fuente: ver herramientas/articulo/LEEME.txt.
Los fragmentos de código (!codigo) se leen de los scripts reales del juego,
así que al volver a generar el artículo quedan sincronizados con el código.
"""
import os
import re
import subprocess
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FUENTE = os.path.join(RAIZ, "articulo", "articulo.txt")
TEMP = os.path.join(RAIZ, "articulo", "_compuestas")
SALIDA_DOCX = os.path.join(RAIZ, "Articulo IEEE CyberLand.docx")
SALIDA_PDF = os.path.join(RAIZ, "Articulo IEEE CyberLand.pdf")
PS_PAGINAS = os.path.join(RAIZ, "herramientas", "documento", "paginas.ps1")
LETRA_FIG = os.path.join(RAIZ, "assets", "fuentes", "DejaVuSans-Bold.ttf")

TNR = "Times New Roman"
COURIER = "Courier New"
ANCHO_COLUMNA = (8.5 - 2 * 0.68 - 0.17) / 2  # 3.485 pulgadas


# ------------------------------------------------------------------ utilidades
def romano(n):
    valores = [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    s = ""
    for v, r in valores:
        while n >= v:
            s += r
            n -= v
    return s


def fuente_run(run, size=None, bold=None, italic=None, small_caps=None, font=TNR):
    run.font.name = font
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for atr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(atr), font)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if small_caps is not None:
        run.font.small_caps = small_caps
    run.font.color.rgb = RGBColor(0, 0, 0)
    return run


def formato_parrafo(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sangria=0.14, antes=0, despues=0, keep=False):
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Inches(sangria) if sangria else Inches(0)
    pf.left_indent = Inches(0)
    pf.space_before = Pt(antes)
    pf.space_after = Pt(despues)
    pf.line_spacing = 1.0
    pf.keep_with_next = keep
    pf.widow_control = True


def texto_enriquecido(p, texto, size=10, bold=False, italic=False):
    """Escribe texto con *cursiva* y **negrita** en el párrafo."""
    partes = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", texto)
    for parte in partes:
        if not parte:
            continue
        b, i = bold, italic
        if parte.startswith("**") and parte.endswith("**"):
            parte, b = parte[2:-2], True
        elif parte.startswith("*") and parte.endswith("*"):
            parte, i = parte[1:-1], not italic
        fuente_run(p.add_run(parte), size, b, i)


def borde_tabla(tabla):
    tbl_pr = tabla._tbl.tblPr
    bordes = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + lado)
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), "000000")
        bordes.append(e)
    tbl_pr.append(bordes)


def margenes_celda(tabla, izq=50, der=50):
    tbl_pr = tabla._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for lado, v in (("left", izq), ("right", der), ("top", 10), ("bottom", 10)):
        e = OxmlElement("w:" + lado)
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    tbl_pr.append(mar)


def sombrear(celda, color):
    tc_pr = celda._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tc_pr.append(shd)


def fila_no_dividir(fila, encabezado=False):
    tr_pr = fila._tr.get_or_add_trPr()
    e = OxmlElement("w:cantSplit")
    tr_pr.append(e)
    if encabezado:
        tr_pr.append(OxmlElement("w:tblHeader"))


# ------------------------------------------------------------------ figuras
def ruta_proyecto(r):
    r = r.strip()
    return r if os.path.isabs(r) else os.path.join(RAIZ, r)


def componer(rutas, clave):
    """Une varias imágenes en una cuadrícula de 2 columnas con etiquetas (a), (b)..."""
    os.makedirs(TEMP, exist_ok=True)
    imgs = [Image.open(ruta_proyecto(r)).convert("RGB") for r in rutas]
    ancho_celda = 900
    # la celda toma la proporción más apaisada; las imágenes verticales se encogen para caber
    alto_celda = min(int(ancho_celda * im.height / im.width) for im in imgs)
    cols = 2 if len(imgs) > 1 else 1
    filas = (len(imgs) + cols - 1) // cols
    sep, etiqueta = 24, 64
    lienzo = Image.new("RGB", (cols * ancho_celda + (cols - 1) * sep,
                               filas * (alto_celda + etiqueta) + (filas - 1) * sep), "white")
    dib = ImageDraw.Draw(lienzo)
    try:
        letra = ImageFont.truetype(LETRA_FIG, 40)
    except OSError:
        letra = ImageFont.load_default()
    for k, im in enumerate(imgs):
        f, c = divmod(k, cols)
        escala = min(ancho_celda / im.width, alto_celda / im.height)
        im2 = im.resize((int(im.width * escala), int(im.height * escala)), Image.LANCZOS)
        x0 = c * (ancho_celda + sep)
        y0 = f * (alto_celda + etiqueta + sep)
        lienzo.paste(im2, (x0 + (ancho_celda - im2.width) // 2, y0 + (alto_celda - im2.height) // 2))
        txt = "(%s)" % "abcdefgh"[k]
        w = dib.textlength(txt, font=letra)
        dib.text((x0 + (ancho_celda - w) / 2, y0 + alto_celda + 10), txt, fill="black", font=letra)
    salida = os.path.join(TEMP, clave + ".png")
    lienzo.save(salida)
    return salida


# ------------------------------------------------------------------ código
def extraer_funciones(ruta, nombres):
    lineas = open(ruta_proyecto(ruta), encoding="utf-8").read().splitlines()
    salida = []
    for nombre in nombres:
        ini = next((i for i, l in enumerate(lineas) if re.match(r"func\s+%s\s*\(" % re.escape(nombre), l)), None)
        if ini is None:
            raise SystemExit("No se encontró la función %s en %s" % (nombre, ruta))
        fin = ini + 1
        while fin < len(lineas) and (lineas[fin].startswith(("\t", " ")) or lineas[fin].strip() == ""):
            fin += 1
        bloque = lineas[ini:fin]
        while bloque and not bloque[-1].strip():
            bloque.pop()
        if salida:
            salida.append("")
        salida.extend(bloque)
    return [l.replace("\t", "  ") for l in salida]


# ------------------------------------------------------------------ lectura de la fuente
def leer_fuente():
    meta = {"autores": [], "afiliacion": [], "correo": []}
    bloques = []
    lineas = open(FUENTE, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lineas):
        l = lineas[i].rstrip()
        i += 1
        if not l.strip() or l.startswith("#"):
            continue
        if l.startswith("@"):
            clave, _, valor = l[1:].partition(":")
            clave, valor = clave.strip(), valor.strip()
            if clave in ("afiliacion", "correo"):
                meta[clave].append(valor)
            elif clave == "autores":
                meta["autores"] = [a.strip() for a in valor.split(",")]
            else:
                meta[clave] = valor
            continue
        m = re.match(r"^(=+)(\*?)\s+(.*?)\s*(\{#(\w+)\})?$", l)
        if m and len(m.group(1)) <= 2:
            bloques.append(("h%d" % len(m.group(1)), m.group(3), m.group(5), bool(m.group(2))))
            continue
        if l.startswith("=== "):
            titulo, _, cuerpo = l[4:].partition("|")
            bloques.append(("h3", titulo.strip(), cuerpo.strip()))
            continue
        if l.startswith("- "):
            bloques.append(("vineta", l[2:].strip()))
            continue
        if l.startswith("!fig "):
            clave, archivos, ancho, pie = [x.strip() for x in l[5:].split("|", 3)]
            bloques.append(("fig", clave, [a.strip() for a in archivos.split("+")], float(ancho), pie))
            continue
        if l.startswith("!tabla "):
            clave, titulo, anchos = [x.strip() for x in l[7:].split("|", 2)]
            filas = []
            while i < len(lineas) and lineas[i].strip() != "!fin":
                fila = lineas[i].strip()
                if fila.startswith("|"):
                    filas.append([c.strip() for c in fila[1:].split("|")])
                i += 1
            i += 1
            bloques.append(("tabla", clave, titulo, [float(a) for a in anchos.split(",")], filas))
            continue
        if l.startswith("!codigo "):
            clave, ruta, funcs, pie = [x.strip() for x in l[8:].split("|", 3)]
            bloques.append(("codigo", clave, ruta, [f.strip() for f in funcs.split(",")], pie))
            continue
        m = re.match(r"^\[@(\w+)\]\s+(.*)$", l)
        if m:
            bloques.append(("ref", m.group(1), m.group(2)))
            continue
        bloques.append(("p", l.strip()))
    return meta, bloques


# ------------------------------------------------------------------ numeración y referencias cruzadas
def numerar(bloques):
    sec, fig, tab = {}, {}, {}
    n1 = n2 = nf = nt = 0
    for b in bloques:
        if b[0] == "h1" and not b[3] and b[1].lower() != "referencias":
            n1 += 1
            n2 = 0
            if b[2]:
                sec[b[2]] = romano(n1)
        elif b[0] == "h2":
            n2 += 1
            if b[2]:
                sec[b[2]] = "%s.%s" % (romano(n1), "ABCDEFGHIJ"[n2 - 1])
        elif b[0] in ("fig", "codigo"):
            nf += 1
            fig[b[1]] = nf
        elif b[0] == "tabla":
            nt += 1
            tab[b[1]] = romano(nt)
    return sec, fig, tab


def resolver(texto, sec, fig, tab, citas, refs):
    def r_fig(m):
        return "Fig. %d" % fig[m.group(1)]

    def r_tab(m):
        return "Tabla %s" % tab[m.group(1)]

    def r_sec(m):
        return "sección %s" % sec[m.group(1)]

    def r_cita(m):
        numeros = []
        for clave in re.findall(r"@(\w+)", m.group(1)):
            if clave not in refs:
                raise SystemExit("Cita sin referencia: @%s" % clave)
            if clave not in citas:
                citas.append(clave)
            numeros.append("[%d]" % (citas.index(clave) + 1))
        return ", ".join(numeros)

    texto = re.sub(r"\{fig:(\w+)\}", r_fig, texto)
    texto = re.sub(r"\{tab:(\w+)\}", r_tab, texto)
    texto = re.sub(r"\{sec:(\w+)\}", r_sec, texto)
    texto = re.sub(r"\[(@\w+(?:\s*,\s*@\w+)*)\]", r_cita, texto)
    return texto


# ------------------------------------------------------------------ construcción del documento
def preparar_documento():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = TNR
    st.font.size = Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), TNR)
    st.paragraph_format.space_after = Pt(0)
    st.paragraph_format.line_spacing = 1.0
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    sec.top_margin, sec.bottom_margin = Inches(0.75), Inches(1)
    sec.left_margin = sec.right_margin = Inches(0.68)
    sec.header_distance = sec.footer_distance = Inches(0.3)
    # idioma español para la revisión ortográfica
    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "es-PA")
    st.element.get_or_add_rPr().append(lang)
    return doc


def bloque_titulo(doc, meta):
    p = doc.add_paragraph()
    formato_parrafo(p, WD_ALIGN_PARAGRAPH.CENTER, 0, 0, 6)
    fuente_run(p.add_run(meta["titulo"]), 24)
    p = doc.add_paragraph()
    formato_parrafo(p, WD_ALIGN_PARAGRAPH.CENTER, 0, 0, 6)
    fuente_run(p.add_run(", ".join(meta["autores"])), 11)
    for a in meta["afiliacion"]:
        p = doc.add_paragraph()
        formato_parrafo(p, WD_ALIGN_PARAGRAPH.CENTER, 0)
        fuente_run(p.add_run(a), 10, italic=True)
    for k, c in enumerate(meta["correo"]):
        p = doc.add_paragraph()
        formato_parrafo(p, WD_ALIGN_PARAGRAPH.CENTER, 0, 4 if k == 0 else 0, 0)
        fuente_run(p.add_run(c), 9, font=COURIER)
    p = doc.add_paragraph()
    formato_parrafo(p, WD_ALIGN_PARAGRAPH.CENTER, 0, 0, 6)


def resumen(doc, etiqueta, texto, antes=0):
    p = doc.add_paragraph()
    formato_parrafo(p, WD_ALIGN_PARAGRAPH.JUSTIFY, 0.14, antes, 4)
    fuente_run(p.add_run(etiqueta + "—"), 9, bold=True, italic=True)
    fuente_run(p.add_run(texto), 9, bold=True)


def generar(con_pdf=True):
    meta, bloques = leer_fuente()
    sec, fig, tab = numerar(bloques)
    refs = {b[1]: b[2] for b in bloques if b[0] == "ref"}
    citas = []

    doc = preparar_documento()
    bloque_titulo(doc, meta)
    nueva = doc.add_section(WD_SECTION.CONTINUOUS)
    cols = nueva._sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        nueva._sectPr.append(cols)
    cols.set(qn("w:num"), "2")
    cols.set(qn("w:space"), str(int(0.17 * 1440)))

    resumen(doc, "Resumen", meta["resumen"])
    resumen(doc, "Palabras clave", meta["palabras"] + ".")
    resumen(doc, "Abstract", meta["abstract"], 4)
    resumen(doc, "Keywords", meta["keywords"] + ".")

    n1 = n2 = n3 = 0
    en_referencias = False
    previo = None
    for b in bloques:
        tipo = b[0]
        if tipo == "h1":
            titulo, sin_numero = b[1], b[3]
            en_referencias = titulo.lower() == "referencias"
            p = doc.add_paragraph(style="Heading 1")
            formato_parrafo(p, WD_ALIGN_PARAGRAPH.CENTER, 0, 10, 5, keep=True)
            if sin_numero or en_referencias:
                etiqueta = titulo
            else:
                n1 += 1
                n2 = 0
                etiqueta = "%s. %s" % (romano(n1), titulo)
            fuente_run(p.add_run(etiqueta), 10, False, False, True)
        elif tipo == "h2":
            n2 += 1
            n3 = 0
            p = doc.add_paragraph(style="Heading 2")
            formato_parrafo(p, WD_ALIGN_PARAGRAPH.LEFT, 0, 6, 3, keep=True)
            fuente_run(p.add_run("%s. %s" % ("ABCDEFGHIJ"[n2 - 1], b[1])), 10, False, True)
        elif tipo == "h3":
            n3 += 1
            p = doc.add_paragraph()
            formato_parrafo(p, antes=3)
            fuente_run(p.add_run("%d) %s: " % (n3, b[1])), 10, italic=True)
            texto_enriquecido(p, resolver(b[2], sec, fig, tab, citas, refs))
        elif tipo == "p":
            p = doc.add_paragraph()
            formato_parrafo(p, antes=2 if previo in ("fig", "tabla", "codigo") else 0)
            texto_enriquecido(p, resolver(b[1], sec, fig, tab, citas, refs))
        elif tipo == "vineta":
            p = doc.add_paragraph()
            formato_parrafo(p, sangria=0)
            pf = p.paragraph_format
            pf.left_indent = Inches(0.25)
            pf.first_line_indent = Inches(-0.14)
            pf.tab_stops.add_tab_stop(Inches(0.25))
            fuente_run(p.add_run("•\t"), 10)
            texto_enriquecido(p, resolver(b[1], sec, fig, tab, citas, refs))
        elif tipo == "fig":
            _, clave, archivos, ancho, pie = b
            ruta = componer(archivos, clave) if len(archivos) > 1 else ruta_proyecto(archivos[0])
            p = doc.add_paragraph()
            formato_parrafo(p, WD_ALIGN_PARAGRAPH.CENTER, 0, 6, 2, keep=True)
            p.add_run().add_picture(ruta, width=Inches(min(ancho, ANCHO_COLUMNA)))
            pie_figura(doc, fig[clave], resolver(pie, sec, fig, tab, citas, refs))
        elif tipo == "codigo":
            _, clave, ruta, funciones, pie = b
            agregar_codigo(doc, extraer_funciones(ruta, funciones))
            pie_figura(doc, fig[clave], resolver(pie, sec, fig, tab, citas, refs))
        elif tipo == "tabla":
            _, clave, titulo, anchos, filas = b
            agregar_tabla(doc, tab[clave], titulo, anchos,
                          [[resolver(c, sec, fig, tab, citas, refs) for c in f] for f in filas])
        elif tipo == "ref":
            pass
        previo = tipo

    # referencias en orden de primera cita
    sin_citar = [k for k in refs if k not in citas]
    for k in sin_citar:
        print("AVISO: la referencia @%s no se cita en el texto; se agrega al final." % k)
    for n, clave in enumerate(citas + sin_citar, 1):
        p = doc.add_paragraph()
        formato_parrafo(p, WD_ALIGN_PARAGRAPH.LEFT, 0, 0, 2)
        pf = p.paragraph_format
        pf.left_indent = Inches(0.3)
        pf.first_line_indent = Inches(-0.3)
        pf.tab_stops.add_tab_stop(Inches(0.3))
        fuente_run(p.add_run("[%d]\t" % n), 8)
        texto_enriquecido(p, refs[clave], size=8)

    doc.save(SALIDA_DOCX)
    print("DOCX:", SALIDA_DOCX)
    print("Figuras: %d  Tablas: %d  Referencias: %d" % (len(fig), len(tab), len(citas) + len(sin_citar)))
    if con_pdf:
        exportar_pdf()


def pie_figura(doc, numero, texto):
    p = doc.add_paragraph()
    formato_parrafo(p, WD_ALIGN_PARAGRAPH.JUSTIFY, 0, 2, 8)
    fuente_run(p.add_run("Fig. %d  " % numero), 8)
    texto_enriquecido(p, texto, size=8)


def agregar_codigo(doc, lineas):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borde_tabla(t)
    margenes_celda(t, 70, 40)
    celda = t.rows[0].cells[0]
    celda.width = Inches(ANCHO_COLUMNA)
    sombrear(celda, "F2F2F2")
    fila_no_dividir(t.rows[0])
    for k, linea in enumerate(lineas):
        p = celda.paragraphs[0] if k == 0 else celda.add_paragraph()
        formato_parrafo(p, WD_ALIGN_PARAGRAPH.LEFT, 0, 0, 0, keep=True)
        fuente_run(p.add_run(linea if linea else " "), 6.5, font=COURIER)


def agregar_tabla(doc, numero, titulo, anchos, filas):
    p = doc.add_paragraph()
    formato_parrafo(p, WD_ALIGN_PARAGRAPH.CENTER, 0, 8, 0, keep=True)
    fuente_run(p.add_run("TABLA %s" % numero), 8)
    p = doc.add_paragraph()
    formato_parrafo(p, WD_ALIGN_PARAGRAPH.CENTER, 0, 0, 3, keep=True)
    fuente_run(p.add_run(titulo), 8, small_caps=True)
    total = sum(anchos)
    if total > ANCHO_COLUMNA:
        anchos = [a * ANCHO_COLUMNA / total for a in anchos]
    t = doc.add_table(rows=len(filas), cols=len(anchos))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    borde_tabla(t)
    margenes_celda(t)
    for i, fila in enumerate(filas):
        fila_no_dividir(t.rows[i], encabezado=(i == 0))
        for j, ancho in enumerate(anchos):
            celda = t.rows[i].cells[j]
            celda.width = Inches(ancho)
            p = celda.paragraphs[0]
            formato_parrafo(p, WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT, 0,
                            keep=(i < len(filas) - 1))
            texto_enriquecido(p, fila[j] if j < len(fila) else "", size=8, bold=(i == 0))
    # espacio después de la tabla
    p = doc.add_paragraph()
    formato_parrafo(p, sangria=0)
    p.paragraph_format.line_spacing = Pt(6)


def exportar_pdf():
    if not os.path.exists(PS_PAGINAS):
        print("No se encontró paginas.ps1; se omite el PDF.")
        return
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", PS_PAGINAS,
                        "-Docx", SALIDA_DOCX, "-Pdf", SALIDA_PDF], capture_output=True, text=True)
    if r.returncode != 0:
        print("Word no pudo exportar el PDF:\n" + r.stderr)
    else:
        print("PDF:", SALIDA_PDF)


if __name__ == "__main__":
    generar(con_pdf="--sin-pdf" not in sys.argv)
