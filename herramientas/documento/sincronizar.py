# Sincroniza el trabajo escrito con el proyecto de Godot y rehace la numeración y los índices.
#   py herramientas/documento/sincronizar.py ENTRADA.docx SALIDA.docx [--pdf SALIDA.pdf]
# Pasos: listados de código desde scripts/, tablas de retos desde datos_niveles.gd,
# numeración de tablas (romanos), figuras (arábigos) y referencias (orden de cita),
# índices general, de tablas y de figuras con los números de página que calcula Word.
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

import docx
from docx.oxml.ns import qn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docx_util as U  # noqa: E402

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RE_TABLA = re.compile(r"TABLA (\{T:[^}]+\}|[IVXLC]+)")
RE_FIG = re.compile(r"Figura (\{F:[^}]+\}|\d+)\. ")
RE_REF_ITEM = re.compile(r"^(\{R:[^}]+\}|\[\d+\]|\(\d+\))\t")
NUM = r"(?:[IVXLC]+|\d+)"
RE_MENCION = re.compile(r"\b(Tablas?|Figuras?) (" + NUM + r"(?:(?:, | y | a )" + NUM + r")*)\b")


# ------------------------------------------------------------ clasificación
def es_titulo_tabla(p):
    return RE_TABLA.fullmatch(U.texto(p)) is not None


def es_pie(p):
    return RE_FIG.match(U.texto(p)) is not None and "\t" not in U.texto(p)


def seccion_referencias(doc):
    """(título, [párrafos de la lista]) del capítulo de referencias."""
    ps = U.parrafos_cuerpo(doc)
    for i, p in enumerate(ps):
        if U.estilo(p) == "Heading1" and "REFERENCIAS" in U.texto(p):
            lista = []
            for q in ps[i + 1:]:
                if U.estilo(q) == "Heading1":
                    break
                if RE_REF_ITEM.match(U.texto(q)):
                    lista.append(q)
            return p, lista
    raise RuntimeError("Sin capítulo de referencias")


def nodos_texto(doc):
    """Nodos w:t del cuerpo donde puede haber menciones (párrafos y celdas), sin código ni índices."""
    _, refs = seccion_referencias(doc)
    excl = set(refs)
    for el in U.elementos_cuerpo(doc):
        ps = [el] if el.tag == U.W_P else list(el.iter(U.W_P))
        for p in ps:
            if p in excl or U.es_codigo(p):
                continue
            for t in p.iter(U.W_T):
                yield p, t


# ------------------------------------------------------------ 1. etiquetas -> claves
def a_claves(doc):
    """Convierte números ya resueltos en claves {T:..}/{F:..}/{R:..} (la operación es idempotente)."""
    for p in U.parrafos_cuerpo(doc):
        t = U.texto(p)
        m = RE_TABLA.fullmatch(t)
        if m and not m.group(1).startswith("{"):
            U.poner_texto(p, "TABLA {T:%s}" % m.group(1))
        m = RE_FIG.match(t)
        if m and "\t" not in t and not m.group(1).startswith("{"):
            r0 = p.find(U.W_R)
            r0.find(U.W_T).text = "Figura {F:%s}. " % m.group(1)
    _, refs = seccion_referencias(doc)
    for p in refs:
        r0 = p.find(U.W_R)
        t0 = r0.find(U.W_T)
        m = re.fullmatch(r"[\[(](\d+)[\])]", t0.text or "")
        if m:
            t0.text = "{R:%s}" % m.group(1)
    nrefs = len(refs)

    def mencion(m):
        nums = re.sub(NUM, lambda n: "{%s:%s}" % ("T" if m.group(1).startswith("T") else "F", n.group(0)),
                      m.group(2))
        return f"{m.group(1)} {nums}"

    for p, t in nodos_texto(doc):
        s = t.text or ""
        if es_pie(p) and t is p.find(U.W_R).find(U.W_T):
            continue
        s = RE_MENCION.sub(mencion, s)
        s = re.sub(r"\[(\d+)\]", lambda m: "{R:%s}" % m.group(1), s)
        s = re.sub(r"\((\d{1,2})\)", lambda m: "{R:%s}" % m.group(1) if int(m.group(1)) <= nrefs else m.group(0), s)
        t.text = s


# ------------------------------------------------------------ 2. código
def ruta_script(nombre):
    for base, _, archivos in os.walk(os.path.join(RAIZ, "scripts")):
        if nombre in archivos:
            return os.path.join(base, nombre)
    return None


def sincronizar_codigo(doc, pl):
    cambios = []
    for p in U.parrafos_cuerpo(doc):
        if not es_pie(p):
            continue
        m = re.search(r"\(([\w]+\.gd)\)", U.texto(p))
        if not m or not U.es_codigo(p.getprevious()):
            continue
        ruta = ruta_script(m.group(1))
        if ruta is None:
            raise RuntimeError("No existe el script " + m.group(1))
        viejas = []
        q = p.getprevious()
        while q is not None and q.tag == U.W_P and U.es_codigo(q):
            viejas.append(q)
            q = q.getprevious()
        lineas = open(ruta, encoding="utf-8").read().rstrip("\n").split("\n")
        actuales = [U.texto(x) for x in reversed(viejas)]
        nuevas = [l.replace("\t", "    ") or " " for l in lineas]
        if actuales != nuevas:
            cambios.append(m.group(1))
            U.borrar(*viejas)
            U.insertar_antes(p, *pl.lineas_codigo(lineas))
    return cambios


# ------------------------------------------------------------ 3. tablas de retos
def sincronizar_retos(doc):
    retos = U.leer_retos(RAIZ)
    niveles = U.leer_niveles(RAIZ)
    cambios = []
    for p in U.parrafos_cuerpo(doc):
        m = re.fullmatch(r"RETOS DEL NIVEL (TUTORIAL|DE EJEMPLO|\d)(:.*)?", U.texto(p))
        if not m:
            continue
        n = 0 if not m.group(1).isdigit() else int(m.group(1))
        titulo = "RETOS DEL NIVEL TUTORIAL" if n == 0 else f"RETOS DEL NIVEL {n}: {niveles[n][1].upper()}"
        if U.texto(p) != titulo:
            U.poner_texto(p, titulo)
        tbl = p.getnext()
        datos = U.filas_retos(retos[n])
        actuales = [[U.texto_celda(c) for c in U.celdas(f)] for f in U.filas(tbl)[1:]]
        if actuales != datos:
            cambios.append(n)
            U.llenar_tabla(tbl, datos)
    return cambios


# ------------------------------------------------------------ 3b. capturas
CAPTURAS = os.path.join(RAIZ, "herramientas", "capturas", "salida")


def refrescar_capturas(doc):
    """Vuelve a insertar las imágenes marcadas 'captura:archivo.png' con la versión actual de la carpeta de
    capturas y elimina del paquete las imágenes que ya nadie usa."""
    n = 0
    for dp in doc.element.body.iter(qn("wp:docPr")):
        d = dp.get("descr", "")
        if not d.startswith(U.PREFIJO_CAPTURA):
            continue
        ruta = os.path.join(CAPTURAS, d[len(U.PREFIJO_CAPTURA):])
        if os.path.exists(ruta):
            inline = dp.getparent()
            antes = inline.find(".//" + qn("a:blip")).get(qn("r:embed"))
            ancho = int(inline.find(qn("wp:extent")).get("cx"))  # se respeta el ancho que ya tiene en el documento
            U.poner_imagen(doc, inline, ruta, ancho)
            n += inline.find(".//" + qn("a:blip")).get(qn("r:embed")) != antes
    usados = {b.get(qn("r:embed")) for b in doc.element.body.iter(qn("a:blip"))}
    for rid, rel in list(doc.part.rels.items()):
        if rel.reltype.endswith("/image") and rid not in usados:
            doc.part.drop_rel(rid)
    return n


# ------------------------------------------------------------ 4. claves -> números
def resolver(doc):
    mapas = {"T": {}, "F": {}}
    for p in U.parrafos_cuerpo(doc):
        t = U.texto(p)
        m = RE_TABLA.fullmatch(t)
        if m:
            k = m.group(1)[3:-1]
            assert k not in mapas["T"], "tabla repetida " + k
            mapas["T"][k] = U.romano(len(mapas["T"]) + 1)
            U.poner_texto(p, "TABLA " + mapas["T"][k])
        m = RE_FIG.match(t)
        if m and "\t" not in t:
            k = m.group(1)[3:-1]
            assert k not in mapas["F"], "figura repetida " + k
            mapas["F"][k] = str(len(mapas["F"]) + 1)
            p.find(U.W_R).find(U.W_T).text = "Figura %s. " % mapas["F"][k]

    # referencias en orden de primera cita
    titulo_refs, items = seccion_referencias(doc)
    por_clave = {}
    for p in items:
        por_clave[U.texto(p).split("\t")[0][3:-1]] = p
    orden = []
    for p, t in nodos_texto(doc):
        for k in re.findall(r"\{R:([^}]+)\}", t.text or ""):
            if k not in orden:
                orden.append(k)
    faltan = [k for k in orden if k not in por_clave]
    if faltan:
        raise RuntimeError(f"Citas sin referencia: {faltan}")
    sin_citar = [k for k in por_clave if k not in orden]
    num_ref = {k: str(i + 1) for i, k in enumerate(orden + sin_citar)}

    def sustituir(s):
        s = re.sub(r"\{([TF]):([^}]+)\}", lambda m: mapas[m.group(1)][m.group(2)], s)
        return re.sub(r"\{R:([^}]+)\}", lambda m: "(%s)" % num_ref[m.group(1)], s)

    for p, t in nodos_texto(doc):
        if t.text and "{" in t.text:
            t.text = sustituir(t.text)
    ancla = titulo_refs
    for k in orden + sin_citar:
        p = por_clave[k]
        p.find(U.W_R).find(U.W_T).text = "(%s)" % num_ref[k]
        ancla.addnext(p)
        ancla = p
    return mapas, num_ref, sin_citar


# ------------------------------------------------------------ 5. índices
def regiones_indice(doc):
    els = U.hijos(doc)
    tit = {}
    for i, e in enumerate(els):
        if e.tag == U.W_P and U.texto(e).strip() in ("ÍNDICE", "ÍNDICE DE TABLAS", "ÍNDICE DE FIGURAS"):
            tit[U.texto(e).strip()] = i
    fin = next(i for i in range(tit["ÍNDICE DE FIGURAS"], len(els)) if els[i].tag == U.W_P and U.tiene_sectpr(els[i]))
    return els, tit, fin


def _ind(p):
    ind = p.find(qn("w:pPr") + "/" + qn("w:ind"))
    return ind.get(qn("w:left")) if ind is not None else None


def reconstruir_indices(doc):
    els, tit, fin = regiones_indice(doc)
    gen = els[tit["ÍNDICE"] + 1:tit["ÍNDICE DE TABLAS"]]
    tab = els[tit["ÍNDICE DE TABLAS"] + 1:tit["ÍNDICE DE FIGURAS"]]
    fig = els[tit["ÍNDICE DE FIGURAS"] + 1:fin]
    mod = {}
    for p in gen:
        k = {None: 1, "400": 2, "800": 3}.get(_ind(p))
        if k and k not in mod and "\t" in U.texto(p):
            mod[k] = U.clonar(p)
    mod["t"] = U.clonar(next(p for p in tab if "\t" in U.texto(p)))
    mod["f"] = U.clonar(next(p for p in fig if "\t" in U.texto(p)))
    for r in mod[3].iter(qn("w:rPr")):  # entradas de nivel 3 en 12 pt
        for tag in ("w:sz", "w:szCs"):
            e = r.find(qn(tag))
            if e is not None:
                r.remove(e)
    U.borrar(*gen, *tab, *fig)

    def entrada(m, s):
        p = U.clonar(m)
        U.poner_rotulo(p, s, "\t000")
        return p

    h, t, f = [], [], []
    for p in U.parrafos_cuerpo(doc):
        e = U.estilo(p)
        if e in ("Heading1", "Heading2", "Heading3") and U.texto(p).strip():
            h.append(entrada(mod[int(e[-1])], U.texto(p).strip()))
        elif es_titulo_tabla(p):
            num = U.texto(p).split()[1]
            t.append(entrada(mod["t"], f"Tabla {num}. {U.texto(p.getnext()).strip()}"))
        elif es_pie(p):
            f.append(entrada(mod["f"], U.texto(p).strip()))
    els, tit, fin = regiones_indice(doc)
    U.insertar_despues(els[tit["ÍNDICE"]], *h)
    els, tit, fin = regiones_indice(doc)
    U.insertar_despues(els[tit["ÍNDICE DE TABLAS"]], *t)
    els, tit, fin = regiones_indice(doc)
    U.insertar_despues(els[tit["ÍNDICE DE FIGURAS"]], *f)
    return h, t, f


def word(docx_path, json_path="", pdf_path=""):
    ps1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "paginas.ps1")
    args = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, "-Docx", docx_path]
    if json_path:
        args += ["-Json", json_path]
    if pdf_path:
        args += ["-Pdf", pdf_path]
    subprocess.run(args, check=True)


def poner_paginas(doc, datos):
    h, t, f = [], [], []
    for e in datos["elementos"]:
        {"tabla": t, "figura": f}.get(e["tipo"], h).append(e)
    els, tit, fin = regiones_indice(doc)
    gen = els[tit["ÍNDICE"] + 1:tit["ÍNDICE DE TABLAS"]]
    tab = els[tit["ÍNDICE DE TABLAS"] + 1:tit["ÍNDICE DE FIGURAS"]]
    fig = els[tit["ÍNDICE DE FIGURAS"] + 1:fin]
    for entradas, paginas, nombre in ((gen, h, "títulos"), (tab, t, "tablas"), (fig, f, "figuras")):
        if len(entradas) != len(paginas):
            raise RuntimeError(f"Índice de {nombre}: {len(entradas)} entradas y Word encontró {len(paginas)}")
        for p, e in zip(entradas, paginas):
            ini = U.texto(p).split("\t")[0]
            clave = e["texto"].strip()
            if nombre == "tablas":
                ok = ini.startswith("Tabla " + clave.split()[1] + ".")
            else:
                ok = ini == clave
            if not ok:
                raise RuntimeError(f"No coincide: {ini!r} / {clave!r}")
            U.poner_rotulo(p, ini, "\t%d" % e["pagina"])


# ------------------------------------------------------------ principal
def sincronizar(entrada, salida, pdf=""):
    doc = docx.Document(entrada)
    pl = U.Plantillas(doc)
    a_claves(doc)
    cod = sincronizar_codigo(doc, pl)
    ret = sincronizar_retos(doc)
    cap = refrescar_capturas(doc)
    mapas, refs, sin_citar = resolver(doc)
    reconstruir_indices(doc)
    doc.save(salida)
    tmp = os.path.join(tempfile.gettempdir(), "cyberland_paginas.json")
    word(os.path.abspath(salida), tmp)
    datos = json.load(open(tmp, encoding="utf-8-sig"))
    doc = docx.Document(salida)
    poner_paginas(doc, datos)
    doc.save(salida)
    if pdf:
        word(os.path.abspath(salida), "", os.path.abspath(pdf))
    print(f"Listados actualizados: {cod or 'ninguno'}")
    print(f"Tablas de retos actualizadas: {ret or 'ninguna'}")
    print(f"Capturas cambiadas: {cap}")
    print(f"Tablas: {len(mapas['T'])}  Figuras: {len(mapas['F'])}  Referencias: {len(refs)}")
    if sin_citar:
        print(f"AVISO: referencias sin citar en el texto: {sin_citar}")
    print(f"Páginas: {datos['paginas']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("salida")
    ap.add_argument("--pdf", default="")
    a = ap.parse_args()
    sincronizar(a.entrada, a.salida, a.pdf)
