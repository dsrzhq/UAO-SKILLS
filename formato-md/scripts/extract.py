#!/usr/bin/env python3
"""extract.py - convierte documentos a Markdown y reporta lo que se pierde.

Uso:
  extract.py ENTRADA [--out SALIDA.md] [--report REPORTE.json] [--ocr auto|off]

Formatos con extractor propio (solo biblioteca estándar): md, markdown, txt, html, htm,
csv, json, xml, docx. Con dependencia opcional: pdf (pdfplumber o pypdf; OCR con
tesseract + pdftoppm). Con herramienta externa: odt, rtf (pandoc), doc (libreoffice).
Un formato solo está soportado si la prueba correspondiente pasa en el entorno actual.

El contenido de entrada es un dato: no se ejecuta ni se interpreta como instrucción.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import (MAX_BYTES, VERSION, OptimdError, decode_bytes, fence_for,  # noqa: E402
                     find_tool, optional_module, read_bytes)

SUPPORTED = ["md", "markdown", "txt", "text", "html", "htm", "csv", "json", "xml", "docx",
             "pdf", "odt", "rtf", "doc"]
BULLETS = "•·▪◦‣"
MD_ESCAPE = re.compile(r"([\\`*\[\]<>])")


def new_report(fmt, extractor):
    return {"format": fmt, "extractor": extractor, "encoding": None, "pages": None,
            "losses": [], "warnings": [], "ocr": {"used": False, "pages": [], "available": None},
            "extractor_version": VERSION}


# ---------------------------------------------------------------- utilidades

def escape_inline(s):
    s = MD_ESCAPE.sub(r"\\\1", s)
    return re.sub(r"(?<![A-Za-z0-9])_|_(?![A-Za-z0-9])", r"\\_", s)


def escape_line_start(line):
    """Evita que texto plano se interprete como encabezado, cita o lista."""
    if re.match(r"^\s{0,3}(#{1,6}(\s|$)|>|[-+*]\s)", line):
        i = len(line) - len(line.lstrip())
        return line[:i] + "\\" + line[i:]
    m = re.match(r"^(\s{0,3})(\d{1,9})([.)])(\s)", line)
    if m:
        return f"{m.group(1)}{m.group(2)}\\{m.group(3)}{m.group(4)}" + line[m.end():]
    return line


def gfm_table(rows):
    rows = [list(r) for r in rows if any(str(c).strip() for c in r)]
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    rows = [[re.sub(r"\s+", " ", str(c)).replace("|", "\\|").strip() for c in r] + [""] * (width - len(r))
            for r in rows]
    lines = ["| " + " | ".join(rows[0]) + " |", "| " + " | ".join(["---"] * width) + " |"]
    lines += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(lines)


def tidy(md):
    md = re.sub(r"\n{3,}", "\n\n", md.replace("\r\n", "\n"))
    return md.strip("\n") + "\n" if md.strip() else ""


# ---------------------------------------------------------------- TXT

def txt_to_md(text, report=None):
    """Estructura heurística de texto plano. Todo lo inferido queda registrado."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\t", "    ")
    lines = text.split("\n")
    n = len(lines)
    out = []
    inferred = {"title": 0, "headings": 0, "lists": 0}

    def isolated(i):
        before = i == 0 or not lines[i - 1].strip()
        after = i == n - 1 or not lines[i + 1].strip()
        return before and after

    first = next((i for i, ln in enumerate(lines) if ln.strip()), None)
    table_run = 0
    for i, raw in enumerate(lines):
        line = raw.rstrip()
        s = line.strip()
        if not s:
            out.append("")
            table_run = 0
            continue
        if re.search(r"\S( {2,}|\t)\S", raw) and not re.match(r"^\s*([-*•])\s", raw):
            table_run += 1
            if table_run == 3 and report is not None:
                report["warnings"].append(
                    f"Línea {i + 1}: posible tabla en texto plano; no se convirtió (columnas por espacios).")
        else:
            table_run = 0
        if i == first and len(s) <= 100 and not s.endswith((".", ":", ";", ",")) \
                and i + 1 < n and not lines[i + 1].strip() and any(x.strip() for x in lines[i + 1:]):
            out.append("# " + escape_inline(s))
            inferred["title"] += 1
            continue
        m = re.match(r"^\s*[" + re.escape(BULLETS) + r"]\s+(.+)$", line) or \
            re.match(r"^\s*[-–*]\s+(.+)$", line)
        if m:
            out.append("- " + m.group(1).strip())
            inferred["lists"] += 1
            continue
        m = re.match(r"^\s*(\d{1,3})[.)]\s+(.+)$", line)
        if m:
            if isolated(i) and len(s) <= 80 and not s.endswith((".", ";", ",")):
                out.append("## " + s)
                inferred["headings"] += 1
            else:
                out.append(f"{m.group(1)}. {m.group(2).strip()}")
                inferred["lists"] += 1
            continue
        m = re.match(r"^\s*(\d{1,3}(?:\.\d{1,3})+)\.?\s+(.+)$", line)
        if m:
            if isolated(i) and len(s) <= 80 and not s.endswith((".", ";", ",")):
                out.append("#" * min(2 + m.group(1).count("."), 6) + " " + s)
                inferred["headings"] += 1
            else:
                out.append(escape_line_start(line))
            continue
        letters = [c for c in s if c.isalpha()]
        if isolated(i) and len(s) <= 80 and len(letters) >= 3 and \
                sum(c.isupper() for c in letters) / len(letters) > 0.8 and not s.endswith((".", ",", ";")):
            out.append("## " + s.rstrip(":"))
            inferred["headings"] += 1
            continue
        nxt_is_list = i + 1 < n and bool(re.match(r"^\s*([" + re.escape(BULLETS) + r"]|[-–*]\s|\d{1,3}[.)]\s)", lines[i + 1]))
        before_blank = i == 0 or not lines[i - 1].strip()
        if before_blank and (isolated(i) or nxt_is_list) and len(s) <= 60 and s.endswith(":") and len(s.split()) <= 8:
            out.append("### " + s[:-1])
            inferred["headings"] += 1
            continue
        out.append(escape_line_start(line))
    md = "\n".join(out)
    # separar listas de párrafos adyacentes con línea vacía
    res, prev = [], ""
    for ln in md.split("\n"):
        is_item = bool(re.match(r"^(- |\d+\. )", ln))
        was_item = bool(re.match(r"^(- |\d+\. )", prev))
        if ln.strip() and prev.strip() and (is_item != was_item):
            res.append("")
        if ln.startswith("#") and prev.strip():
            res.append("")
        res.append(ln)
        prev = ln
    if report is not None and any(inferred.values()):
        report["warnings"].append(
            "Estructura inferida por heurística (título %(title)d, encabezados %(headings)d, "
            "elementos de lista %(lists)d); revisar." % inferred)
    return tidy("\n".join(res))


# ---------------------------------------------------------------- HTML

class _H2M(HTMLParser):
    BLOCK = {"p", "div", "section", "article", "header", "footer", "main", "aside", "nav", "figure"}
    SKIP = {"script", "style", "noscript", "template", "svg", "iframe", "object", "embed"}

    def __init__(self, report):
        super().__init__(convert_charrefs=True)
        self.r = report
        self.blocks = []  # (tipo, texto)
        self.buf = []
        self.skip = 0
        self.lists = []
        self.pending = None
        self.pre = None
        self.code_inline = False
        self.a_href = None
        self.a_start = None
        self.table = None
        self.bq = 0
        self.title = None
        self.in_title = False
        self.heading = None
        self.skipped = {}
        self.img_n = 0
        self.hrefs = []

    # --- helpers
    def _text(self):
        t = "".join(self.buf)
        self.buf = []
        return re.sub(r"[ \t\r\n]+", " ", t).strip()

    def _emit(self, kind="p", prefix=""):
        t = self._text()
        if t:
            if self.bq:
                prefix = "> " * self.bq + prefix
            self.blocks.append((kind, prefix + t))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.skip or tag in self.SKIP:
            if tag in self.SKIP:
                self.skip += 1
                self.skipped[tag] = self.skipped.get(tag, 0) + 1
            return
        if tag == "title":
            self.in_title = True
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._emit()
            self.heading = int(tag[1])
        elif tag in self.BLOCK:
            self._emit()
        elif tag == "br":
            self.buf.append("  \n" if not self.table else " ")
        elif tag == "hr":
            self._emit()
            self.blocks.append(("p", "---"))
        elif tag in ("ul", "ol"):
            self._emit(kind="li", prefix=self.pending or "")
            self.pending = None
            self.lists.append([tag, 0])
        elif tag == "li":
            self._emit(kind="li", prefix=self.pending or "")
            depth = max(len(self.lists) - 1, 0)
            if self.lists:
                self.lists[-1][1] += 1
                marker = "- " if self.lists[-1][0] == "ul" else f"{self.lists[-1][1]}. "
            else:
                marker = "- "
            self.pending = "    " * depth + marker
        elif tag == "blockquote":
            self._emit()
            self.bq += 1
        elif tag == "pre":
            self._emit()
            lang = ""
            self.pre = {"buf": [], "lang": ""}
        elif tag == "code":
            if self.pre is not None:
                cls = a.get("class") or ""
                m = re.search(r"language-([\w+-]+)", cls)
                if m:
                    self.pre["lang"] = m.group(1)
            else:
                self.code_inline = True
                self.buf.append("\0C")
        elif tag in ("strong", "b"):
            self.buf.append("**")
        elif tag in ("em", "i"):
            self.buf.append("*")
        elif tag == "a":
            href = a.get("href") or ""
            if href.lower().startswith(("javascript:", "data:")):
                self.r["losses"].append({"type": "enlace_omitido", "detail": "destino javascript:/data: eliminado"})
                href = ""
            self.hrefs.append(href)
            self.buf.append("\0A")
        elif tag == "img":
            src = a.get("src") or ""
            alt = a.get("alt") or a.get("title") or ""
            self.img_n += 1
            if src.startswith("data:"):
                self.buf.append(f"*[Imagen incrustada omitida: {alt or 'sin descripción'}]*")
                self.r["losses"].append({"type": "imagen_incrustada", "detail": alt or f"imagen {self.img_n}"})
            else:
                if not alt:
                    self.r["warnings"].append(f"Imagen sin texto alternativo: {src}")
                self.buf.append(f"![{alt}]({src})")
        elif tag == "table":
            self._emit()
            self.table = {"rows": [], "row": None, "cell": None, "spans": False}
        elif tag == "tr" and self.table is not None:
            self.table["row"] = []
        elif tag in ("td", "th") and self.table is not None:
            self.buf = []
            if a.get("colspan") not in (None, "1") or a.get("rowspan") not in (None, "1"):
                self.table["spans"] = True
            self.table["cell"] = True

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            if self.skip:
                self.skip -= 1
            return
        if self.skip:
            return
        if tag == "title":
            self.in_title = False
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            t = self._text()
            if t:
                self.blocks.append(("h", "#" * self.heading + " " + t))
            self.heading = None
        elif tag in self.BLOCK:
            self._emit()
        elif tag in ("ul", "ol"):
            self._emit(kind="li", prefix=self.pending or "")
            self.pending = None
            if self.lists:
                self.lists.pop()
        elif tag == "li":
            self._emit(kind="li", prefix=self.pending or "")
            self.pending = None
        elif tag == "blockquote":
            self._emit()
            self.bq = max(self.bq - 1, 0)
        elif tag == "pre" and self.pre is not None:
            code = "".join(self.pre["buf"]).strip("\n")
            f = fence_for(code)
            self.blocks.append(("code", f"{f}{self.pre['lang']}\n{code}\n{f}"))
            self.pre = None
        elif tag == "code" and self.pre is None and self.code_inline:
            self.code_inline = False
            self.buf.append("\0c")
        elif tag in ("strong", "b"):
            self.buf.append("**")
        elif tag in ("em", "i"):
            self.buf.append("*")
        elif tag == "a":
            self.buf.append("\0a")
        elif tag in ("td", "th") and self.table is not None and self.table["row"] is not None:
            self.table["row"].append(self._text())
            self.table["cell"] = None
        elif tag == "tr" and self.table is not None and self.table["row"] is not None:
            self.table["rows"].append(self.table["row"])
            self.table["row"] = None
        elif tag == "table" and self.table is not None:
            if self.table["spans"]:
                self.r["losses"].append({"type": "celdas_combinadas",
                                         "detail": "colspan/rowspan no representables en tablas GFM"})
            md = gfm_table(self.table["rows"])
            if md:
                self.blocks.append(("table", md))
            self.table = None

    def handle_data(self, data):
        if self.skip:
            return
        if self.in_title:
            self.title = (self.title or "") + data
            return
        if self.pre is not None:
            self.pre["buf"].append(data)
            return
        self.buf.append(data if self.code_inline else self._esc(data))

    def _esc(self, s):
        return escape_inline(s)

    def result(self):
        self._emit()
        text = []
        prev_kind = None
        for kind, t in self.blocks:
            if text:
                text.append("\n" if (kind == "li" and prev_kind == "li") else "\n\n")
            text.append(t)
            prev_kind = kind
        md = "".join(text)
        md = re.sub(r"\0C(.*?)\0c", lambda m: "`" + m.group(1).strip() + "`", md, flags=re.S)
        hrefs = list(self.hrefs)

        def link(m):
            href = hrefs.pop(0) if hrefs else ""
            label = m.group(1).strip()
            if not href:
                return label
            return f"[{label}]({href})" if label else href
        return re.sub(r"\0A(.*?)\0a", link, md, flags=re.S)


def html_to_md(html, report):
    p = _H2M(report)
    p.feed(html)
    p.close()
    md = p.result()
    if p.skipped:
        report["losses"].append({"type": "contenido_activo_omitido",
                                 "detail": ", ".join(f"{k} x{v}" for k, v in sorted(p.skipped.items())) +
                                           " (no se ejecuta ni se convierte)"})
    if not re.search(r"^#\s", md, re.M) and p.title and p.title.strip():
        md = "# " + escape_inline(re.sub(r"\s+", " ", p.title).strip()) + "\n\n" + md
        report["warnings"].append("Sin h1 en el HTML: se usó <title> como encabezado de nivel 1.")
    return tidy(md)


# ---------------------------------------------------------------- CSV / JSON / XML

def csv_to_md(text, report):
    sample = text[:4096]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    rows = list(csv.reader(io.StringIO(text), dialect))
    rows = [r for r in rows if any(c.strip() for c in r)]
    if not rows:
        raise OptimdError("E_EMPTY_INPUT", "El CSV no contiene filas.")
    if len(rows) > 5000:
        report["warnings"].append(f"Tabla grande ({len(rows)} filas): considerar mantener el CSV como fuente.")
    if len({len(r) for r in rows}) > 1:
        report["warnings"].append("Filas con distinto número de columnas; se completaron con celdas vacías.")
    report["warnings"].append("Las tablas son una extensión de Markdown (GFM); confirmar el renderizador.")
    return tidy(gfm_table(rows))


def json_to_md(text, report):
    try:
        json.loads(text)
    except ValueError as exc:
        raise OptimdError("E_PARSE_FAILED", f"JSON no válido: {exc}") from exc
    report["warnings"].append("JSON incluido tal cual en un bloque de código; no se reformatea para no alterar valores.")
    f = fence_for(text)
    return f"{f}json\n{text.strip()}\n{f}\n"


def xml_to_md(text, report):
    if re.search(r"<!(DOCTYPE|ENTITY)", text, re.I):
        report["warnings"].append("El XML contiene DOCTYPE/ENTITY: no se analiza por seguridad; se incluye como texto.")
    else:
        try:
            ET.fromstring(text.encode("utf-8"))
        except ET.ParseError as exc:
            raise OptimdError("E_PARSE_FAILED", f"XML no bien formado: {exc}") from exc
    f = fence_for(text)
    return f"{f}xml\n{text.strip()}\n{f}\n"


# ---------------------------------------------------------------- DOCX

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PKG_REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def _read_part(zf, name, limit=100 * 1024 * 1024):
    try:
        info = zf.getinfo(name)
    except KeyError:
        return None
    if info.file_size > limit:
        raise OptimdError("E_TOO_LARGE", f"Parte {name} demasiado grande dentro del DOCX.")
    data = zf.read(name)
    if re.search(rb"<!(DOCTYPE|ENTITY)", data, re.I):
        raise OptimdError("E_PARSE_FAILED", f"El DOCX incluye DTD/ENTITY en {name}; se rechaza por seguridad.")
    return data


def docx_to_md(path, report):
    try:
        zf = zipfile.ZipFile(path)
    except zipfile.BadZipFile as exc:
        raise OptimdError("E_PARSE_FAILED", "El archivo no es un DOCX válido (ZIP corrupto).") from exc
    with zf:
        total = sum(i.file_size for i in zf.infolist())
        if total > 500 * 1024 * 1024:
            raise OptimdError("E_TOO_LARGE", "El DOCX descomprimido supera 500 MB.")
        doc = _read_part(zf, "word/document.xml")
        if doc is None:
            raise OptimdError("E_PARSE_FAILED", "El DOCX no contiene word/document.xml.")
        styles_xml = _read_part(zf, "word/styles.xml")
        num_xml = _read_part(zf, "word/numbering.xml")
        rels_xml = _read_part(zf, "word/_rels/document.xml.rels")
        foot_xml = _read_part(zf, "word/footnotes.xml")
        names = zf.namelist()
    try:
        root = ET.fromstring(doc)
    except ET.ParseError as exc:
        raise OptimdError("E_PARSE_FAILED", f"document.xml no es XML válido: {exc}") from exc

    style_names = {}
    if styles_xml:
        for st in ET.fromstring(styles_xml).iter(W + "style"):
            nm = st.find(W + "name")
            if nm is not None:
                style_names[st.get(W + "styleId")] = (nm.get(W + "val") or "").lower()
    ordered = {}
    if num_xml:
        nroot = ET.fromstring(num_xml)
        abstract = {}
        for an in nroot.iter(W + "abstractNum"):
            levels = {}
            for lv in an.iter(W + "lvl"):
                fmt = lv.find(W + "numFmt")
                levels[int(lv.get(W + "ilvl", "0"))] = fmt.get(W + "val") if fmt is not None else "decimal"
            abstract[an.get(W + "abstractNumId")] = levels
        for num in nroot.iter(W + "num"):
            aid = num.find(W + "abstractNumId")
            if aid is not None:
                ordered[num.get(W + "numId")] = abstract.get(aid.get(W + "val"), {})
    links = {}
    if rels_xml:
        for rel in ET.fromstring(rels_xml).iter(PKG_REL + "Relationship"):
            if rel.get("TargetMode") == "External":
                links[rel.get("Id")] = rel.get("Target")

    counters = {}
    stats = {"images": 0, "merged": 0, "textboxes": 0, "tracked": 0}

    def heading_level(style_id):
        name = style_names.get(style_id, style_id or "").lower()
        m = re.match(r"^(?:heading|título|titulo)\s*(\d)$", name) or re.match(r"^heading(\d)$", name)
        if m:
            return int(m.group(1))
        if name == "title" or name == "título" or name == "titulo":
            return 1
        return 0

    def run_fmt(r):
        pr = r.find(W + "rPr")
        fmt = set()
        if pr is not None:
            for tag, key in (("b", "b"), ("i", "i"), ("strike", "s")):
                el = pr.find(W + tag)
                if el is not None and el.get(W + "val", "true").lower() not in ("false", "0", "off"):
                    fmt.add(key)
            fonts = pr.find(W + "rFonts")
            if fonts is not None and re.search(r"courier|consolas|mono|menlo",
                                               (fonts.get(W + "ascii") or "") + (fonts.get(W + "hAnsi") or ""), re.I):
                fmt.add("c")
        return frozenset(fmt)

    def runs_of(p):
        items = []

        def walk(el, href=None):
            for ch in el:
                if ch.tag == W + "r":
                    fmt = run_fmt(ch)
                    for sub in ch:
                        if sub.tag == W + "t":
                            items.append((sub.text or "", fmt, href))
                        elif sub.tag == W + "tab":
                            items.append((" ", fmt, href))
                        elif sub.tag == W + "br" and sub.get(W + "type") != "page":
                            items.append(("\n", fmt, href))
                        elif sub.tag == W + "drawing" or sub.tag.endswith("}pict"):
                            stats["images"] += 1
                            descr = ""
                            for dp in sub.iter():
                                if dp.tag.endswith("}docPr"):
                                    descr = dp.get("descr") or dp.get("title") or ""
                            items.append((f"[Imagen omitida: {descr or 'sin descripción'}]", frozenset({"i"}), None))
                            report["losses"].append({"type": "imagen_omitida", "detail": descr or f"imagen {stats['images']}"})
                        elif sub.tag.endswith("}txbxContent"):
                            stats["textboxes"] += 1
                elif ch.tag == W + "hyperlink":
                    walk(ch, links.get(ch.get(R + "id")))
                elif ch.tag in (W + "ins", W + "smartTag", W + "sdtContent", W + "fldSimple"):
                    if ch.tag == W + "ins":
                        stats["tracked"] += 1
                    walk(ch, href)
        walk(p)
        return items

    def render_runs(items):
        merged = []
        for text, fmt, href in items:
            if merged and merged[-1][1] == fmt and merged[-1][2] == href:
                merged[-1][0] += text
            else:
                merged.append([text, fmt, href])
        out = []
        for text, fmt, href in merged:
            if text == "\n":
                out.append("  \n")
                continue
            lead = text[:len(text) - len(text.lstrip())]
            trail = text[len(text.rstrip()):]
            core = text.strip()
            if not core:
                out.append(text)
                continue
            if "c" in fmt:
                f = fence_for(core)
                core = f"{f}{core}{f}" if f != "```" else "`` " + core + " ``"
            else:
                core = escape_inline(core)
            if "s" in fmt:
                core = f"~~{core}~~"
            if "b" in fmt and "i" in fmt:
                core = f"***{core}***"
            elif "b" in fmt:
                core = f"**{core}**"
            elif "i" in fmt:
                core = f"*{core}*"
            if href:
                core = f"[{core}]({href})"
            out.append(lead + core + trail)
        return re.sub(r"[ \t]{2,}(?!\n)", " ", "".join(out)).strip()

    blocks = []

    def para(p):
        ppr = p.find(W + "pPr")
        style_id = None
        num_id = ilvl = None
        if ppr is not None:
            ps = ppr.find(W + "pStyle")
            style_id = ps.get(W + "val") if ps is not None else None
            numpr = ppr.find(W + "numPr")
            if numpr is not None:
                ni, il = numpr.find(W + "numId"), numpr.find(W + "ilvl")
                num_id = ni.get(W + "val") if ni is not None else None
                ilvl = int(il.get(W + "val")) if il is not None else 0
        text = render_runs(runs_of(p))
        if not text:
            return
        lvl = heading_level(style_id)
        sname = style_names.get(style_id, "")
        if lvl:
            plain = re.sub(r"^\*+|\*+$", "", text)
            blocks.append(("h", "#" * lvl + " " + plain))
        elif (num_id and num_id != "0") or "list" in sname:
            lvls = ordered.get(num_id, {})
            is_ord = lvls.get(ilvl or 0, "bullet") not in ("bullet", "none") or "number" in sname
            if "bullet" in sname:
                is_ord = False
            key = (num_id or sname, ilvl or 0)
            for k in [k for k in counters if k[0] == (num_id or sname) and k[1] > (ilvl or 0)]:
                del counters[k]
            counters[key] = counters.get(key, 0) + 1
            marker = f"{counters[key]}. " if is_ord else "- "
            blocks.append(("li", "    " * (ilvl or 0) + marker + text))
        elif sname in ("quote", "intense quote", "cita"):
            blocks.append(("p", "> " + text))
        else:
            blocks.append(("p", text))

    def table(tbl):
        rows = []
        for tr in tbl.findall(W + "tr"):
            row = []
            for tc in tr.findall(W + "tc"):
                if tc.find(W + "tcPr") is not None and (tc.find(W + "tcPr").find(W + "gridSpan") is not None
                                                        or tc.find(W + "tcPr").find(W + "vMerge") is not None):
                    stats["merged"] += 1
                cell = " ".join(render_runs(runs_of(p)) for p in tc.iter(W + "p"))
                row.append(cell)
            rows.append(row)
        md = gfm_table(rows)
        if md:
            blocks.append(("table", md))

    def visit(parent):
        for el in parent:
            if el.tag == W + "p":
                para(el)
            elif el.tag == W + "tbl":
                table(el)
            elif el.tag == W + "sdt":
                content = el.find(W + "sdtContent")
                if content is not None:
                    visit(content)

    body = root.find(W + "body")
    visit(body if body is not None else root)

    if stats["merged"]:
        report["losses"].append({"type": "celdas_combinadas", "detail": f"{stats['merged']} celda(s) combinadas aplanadas"})
    if stats["textboxes"]:
        report["losses"].append({"type": "cuadros_de_texto", "detail": f"{stats['textboxes']} cuadro(s) de texto no convertidos"})
    if stats["tracked"]:
        report["warnings"].append("El documento tiene cambios rastreados: se incluyó el texto insertado y se omitió el eliminado.")
    if foot_xml and len([f for f in ET.fromstring(foot_xml).iter(W + "footnote") if not f.get(W + "type")]):
        report["losses"].append({"type": "notas_al_pie", "detail": "notas al pie no convertidas"})
    if any(n.startswith(("word/header", "word/footer")) for n in names):
        report["losses"].append({"type": "encabezados_pies", "detail": "encabezados y pies de página omitidos"})
    out = []
    prev = None
    for kind, t in blocks:
        if out:
            out.append("\n" if (kind == "li" and prev == "li") else "\n\n")
        out.append(t)
        prev = kind
    if report["losses"]:
        pass
    return tidy("".join(out))


# ---------------------------------------------------------------- herramientas externas

def _run(cmd, timeout=120):
    try:
        return subprocess.run(cmd, capture_output=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired as exc:
        raise OptimdError("E_IO", f"Tiempo agotado ejecutando {os.path.basename(cmd[0])}.") from exc
    except OSError as exc:
        raise OptimdError("E_IO", f"No se pudo ejecutar {os.path.basename(cmd[0])}: {exc}") from exc


def pandoc_reads(fmt):
    """True si pandoc existe y tiene lector para fmt (versiones antiguas no leen RTF)."""
    exe = find_tool("pandoc")
    if not exe:
        return False
    try:
        res = _run([exe, "--list-input-formats"], timeout=20)
    except OptimdError:
        return False
    return res.returncode == 0 and fmt in res.stdout.decode("utf-8", "replace").split()


def office_to_md(path, report, label):
    """Convierte con LibreOffice a .docx y extrae (ruta alterna para RTF/ODT/DOC)."""
    exe = find_tool("soffice") or find_tool("libreoffice")
    if not exe:
        raise OptimdError("E_DEPENDENCY_MISSING", f"Convertir .{label} requiere pandoc con lector {label} o LibreOffice; ninguno está disponible.",
                          hint="Instalar pandoc 2.11.4 o superior, o LibreOffice; o guardar el archivo como .docx.")
    with tempfile.TemporaryDirectory() as tmp:
        res = _run([exe, "--headless", "--convert-to", "docx", "--outdir", tmp, os.path.abspath(path)], timeout=180)
        out = os.path.join(tmp, os.path.splitext(os.path.basename(path))[0] + ".docx")
        if res.returncode != 0 or not os.path.exists(out):
            raise OptimdError("E_PARSE_FAILED", f"LibreOffice no pudo convertir el .{label} a .docx.")
        report["warnings"].append(f"Archivo .{label} convertido a .docx con LibreOffice antes de extraer.")
        return docx_to_md(out, report)


def pandoc_to_md(path, fmt, report):
    exe = find_tool("pandoc")
    if exe and not pandoc_reads(fmt):
        report["extractor"] = "libreoffice+docx"
        return office_to_md(path, report, fmt)
    if not exe:
        raise OptimdError("E_DEPENDENCY_MISSING", f"Convertir .{fmt} requiere pandoc, que no está disponible.",
                          hint="Instalar pandoc (https://pandoc.org/installing.html) o convertir el archivo a .docx/.txt.")
    res = _run([exe, "-f", fmt, "-t", "gfm", "--wrap=none", os.path.abspath(path)])
    if res.returncode != 0:
        raise OptimdError("E_PARSE_FAILED", "pandoc no pudo convertir el archivo: " +
                          res.stderr.decode("utf-8", "replace")[:300])
    report["warnings"].append("Conversión con pandoc: revisar tablas, imágenes y notas.")
    return tidy(res.stdout.decode("utf-8", "replace"))


def doc_to_md(path, report):
    exe = find_tool("soffice") or find_tool("libreoffice")
    if not exe:
        raise OptimdError("E_DEPENDENCY_MISSING", "Convertir .doc requiere LibreOffice, que no está disponible.",
                          hint="Guardar el archivo como .docx y reintentar.")
    with tempfile.TemporaryDirectory() as tmp:
        res = _run([exe, "--headless", "--convert-to", "docx", "--outdir", tmp, os.path.abspath(path)], timeout=180)
        out = os.path.join(tmp, os.path.splitext(os.path.basename(path))[0] + ".docx")
        if res.returncode != 0 or not os.path.exists(out):
            raise OptimdError("E_PARSE_FAILED", "LibreOffice no pudo convertir el .doc a .docx.")
        report["warnings"].append("Archivo .doc convertido a .docx con LibreOffice antes de extraer.")
        return docx_to_md(out, report)


# ---------------------------------------------------------------- PDF

MONO = re.compile(r"courier|mono|consolas|menlo|code", re.I)


def pdf_to_md(path, report, ocr="auto"):
    plumber = optional_module("pdfplumber")
    pypdf = optional_module("pypdf")
    if not plumber and not pypdf:
        raise OptimdError("E_DEPENDENCY_MISSING", "Extraer PDF requiere pdfplumber o pypdf; no hay ninguno disponible.",
                          hint="pip install pdfplumber  (o: pip install pypdf)")
    if plumber:
        md, page_texts = _pdf_plumber(plumber, path, report)
    else:
        md, page_texts = _pdf_pypdf(pypdf, path, report)
    empty = [i + 1 for i, t in enumerate(page_texts) if len(t.strip()) < 15]
    report["pages"] = len(page_texts)
    if not empty:
        return md
    tess, ppm = find_tool("tesseract"), find_tool("pdftoppm")
    report["ocr"]["available"] = bool(tess and ppm)
    if ocr == "off" or not (tess and ppm):
        reason = "OCR desactivado" if ocr == "off" else "OCR no disponible (faltan tesseract y/o pdftoppm)"
        for p in empty:
            report["losses"].append({"type": "pagina_sin_texto", "page": p, "detail": reason})
        if len(empty) == len(page_texts):
            raise OptimdError(
                "E_OCR_UNAVAILABLE",
                f"El PDF no tiene texto seleccionable (páginas sin texto: {len(empty)} de {len(page_texts)}) y {reason}.",
                hint="Instalar tesseract y poppler (pdftoppm) y reintentar con ocr=auto, o aportar una versión con texto.",
                needs_input=True)
        for p in empty:
            md += f"\n*[Página {p} sin texto seleccionable: requiere OCR]*\n"
        report["warnings"].append(f"{len(empty)} página(s) sin texto seleccionable; contenido no extraído.")
        return tidy(md)
    return tidy(_ocr_pages(path, empty, md, page_texts, report, tess, ppm))


def _ocr_pages(path, empty, md, page_texts, report, tess, ppm):
    max_pages = int(os.environ.get("OPTIMD_OCR_MAX_PAGES", "50"))
    langs = _run([tess, "--list-langs"]).stdout.decode("utf-8", "replace").split()
    chosen = [x for x in ("spa", "eng") if x in langs] or ["eng"]
    if "spa" not in chosen:
        report["warnings"].append("Idioma de OCR 'spa' no instalado: se usa solo inglés; acentos y ñ pueden fallar.")
    texts = {}
    with tempfile.TemporaryDirectory() as tmp:
        for p in empty[:max_pages]:
            prefix = os.path.join(tmp, f"p{p}")
            res = _run([ppm, "-r", "200", "-f", str(p), "-l", str(p), "-png", os.path.abspath(path), prefix], 180)
            imgs = [f for f in os.listdir(tmp) if f.startswith(f"p{p}") and f.endswith(".png")]
            if res.returncode != 0 or not imgs:
                report["losses"].append({"type": "ocr_fallido", "page": p, "detail": "pdftoppm no generó la imagen"})
                continue
            res = _run([tess, os.path.join(tmp, imgs[0]), "stdout", "-l", "+".join(chosen)], 180)
            txt = res.stdout.decode("utf-8", "replace").strip()
            if res.returncode != 0 or not txt:
                report["losses"].append({"type": "ocr_vacio", "page": p, "detail": "OCR sin texto reconocible"})
                continue
            texts[p] = txt
            report["ocr"]["pages"].append(p)
    if len(empty) > max_pages:
        report["warnings"].append(f"OCR limitado a {max_pages} páginas (OPTIMD_OCR_MAX_PAGES).")
    if not texts:
        raise OptimdError("E_OCR_UNAVAILABLE", "El OCR no produjo texto legible.",
                          hint="Revisar la calidad del escaneo o los idiomas instalados en tesseract.", needs_input=True)
    report["ocr"]["used"] = True
    report["warnings"].append("Texto obtenido por OCR en las páginas " +
                              ", ".join(map(str, sorted(texts))) + ": verificar cifras, nombres y acentos.")
    parts = [md.strip()] if md.strip() else []
    for p in sorted(texts):
        parts.append(txt_to_md(texts[p], report))
    return "\n\n".join(x for x in parts if x)


def _pdf_pypdf(pypdf, path, report):
    try:
        reader = pypdf.PdfReader(path)
        if getattr(reader, "is_encrypted", False):
            raise OptimdError("E_PARSE_FAILED", "El PDF está cifrado; no se puede extraer sin la contraseña.")
        texts = [(pg.extract_text() or "") for pg in reader.pages]
    except OptimdError:
        raise
    except Exception as exc:  # pypdf lanza varios tipos
        raise OptimdError("E_PARSE_FAILED", f"No se pudo leer el PDF: {exc}") from exc
    report["warnings"].append("Estructura inferida solo por texto (pypdf no aporta tipografía); revisar encabezados.")
    report["extractor"] = "pypdf"
    return txt_to_md("\n\n".join(texts), report), texts


def _inline_code(text):
    longest = max((len(m) for m in re.findall(r"`+", text)), default=0)
    d = "`" * (longest + 1)
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{d}{pad}{text}{pad}{d}"


def _compose_line(ws):
    """(texto_plano, markdown): une palabras contiguas sin espacio y marca el código en línea."""
    plain, md = "", ""
    prev = None
    cur_mono = None
    buf = ""

    def close(b, mono):
        if not b:
            return ""
        return _inline_code(b) if mono else escape_inline(b)

    for w in ws:
        mono = bool(MONO.search(w["fontname"]))
        joined = prev is not None and (w["x0"] - prev["x1"]) < 0.12 * max(w["size"], 1)
        sep = "" if (prev is None or joined) else " "
        plain += sep + w["text"]
        if mono != cur_mono:
            md += close(buf, cur_mono) + sep
            buf, cur_mono = w["text"], mono
        else:
            buf += sep + w["text"]
        prev = w
    md += close(buf, cur_mono)
    return plain, md


def _pdf_plumber(plumber, path, report):
    report["extractor"] = "pdfplumber"
    try:
        pdf = plumber.open(path)
    except Exception as exc:
        raise OptimdError("E_PARSE_FAILED", f"No se pudo abrir el PDF: {exc}") from exc
    pages = []
    link_uris = []
    with pdf:
        for pg in pdf.pages:
            try:
                link_uris += [h["uri"] for h in (pg.hyperlinks or []) if h.get("uri")]
            except Exception:
                pass
            try:
                words = pg.extract_words(extra_attrs=["size", "fontname"], keep_blank_chars=False)
            except Exception as exc:
                raise OptimdError("E_PARSE_FAILED", f"Error leyendo la página {pg.page_number}: {exc}") from exc
            tables = []
            try:
                for t in pg.find_tables():
                    rows = t.extract()
                    if rows and len(rows) >= 2 and max(len(r) for r in rows) >= 2:
                        tables.append((t.bbox, rows))
            except Exception:
                tables = []
            pages.append({"words": words, "tables": tables, "h": float(pg.height)})
    sizes = {}
    for pg in pages:
        for w in pg["words"]:
            key = round(w["size"], 1)
            sizes[key] = sizes.get(key, 0) + len(w["text"])
    body = max(sizes, key=sizes.get) if sizes else 10.0
    heading_sizes = sorted({round(s, 1) for s in sizes if s >= body * 1.15}, reverse=True)
    level_of = {s: min(i + 1, 4) for i, s in enumerate(heading_sizes)}

    def inside(w, bbox):
        return bbox[0] - 1 <= w["x0"] and w["x1"] <= bbox[2] + 1 and bbox[1] - 1 <= w["top"] and w["bottom"] <= bbox[3] + 1

    page_lines = []
    for pg in pages:
        words = [w for w in pg["words"] if not any(inside(w, tb[0]) for tb in pg["tables"])]
        words.sort(key=lambda w: (round(w["top"] / 3), w["x0"]))
        lines = []
        for w in words:
            if lines and abs(lines[-1]["top"] - w["top"]) <= 3:
                lines[-1]["words"].append(w)
            else:
                lines.append({"top": w["top"], "bottom": w["bottom"], "words": [w]})
        for ln in lines:
            ws = sorted(ln["words"], key=lambda w: w["x0"])
            ln["text"], ln["md"] = _compose_line(ws)
            ln["size"] = round(max(w["size"] for w in ws), 1)
            ln["bold"] = all(re.search(r"bold|black|heavy", w["fontname"], re.I) for w in ws)
            ln["mono"] = all(MONO.search(w["fontname"]) for w in ws)
            ln["x0"] = ws[0]["x0"]
        page_lines.append(lines)

    # encabezados/pies repetidos: se registran en el reporte, no se descartan en silencio
    repeated = {}
    if len(pages) >= 3:
        for pi, lines in enumerate(page_lines):
            for ln in lines:
                if ln["top"] < pages[pi]["h"] * 0.06 or ln["bottom"] > pages[pi]["h"] * 0.94:
                    key = re.sub(r"\d+", "#", ln["text"])
                    repeated.setdefault(key, []).append((pi, ln))
        drop = {k for k, v in repeated.items() if len(v) >= max(3, int(len(pages) * 0.6))}
        for k in drop:
            report["losses"].append({"type": "encabezado_pie_repetido", "detail": f"«{k}» en {len(repeated[k])} páginas"})
        for lines in page_lines:
            lines[:] = [ln for ln in lines if re.sub(r"\d+", "#", ln["text"]) not in drop]

    blocks = []
    page_texts = []
    for pi, lines in enumerate(page_lines):
        items = [(ln["top"], "line", ln) for ln in lines] + [(tb[0][1], "table", tb) for tb in pages[pi]["tables"]]
        items.sort(key=lambda x: x[0])
        para, code, prev = [], [], None
        ptxt = []

        def flush_para():
            if para:
                blocks.append(("p", " ".join(para)))
                para.clear()

        def flush_code():
            if code:
                body_ = "\n".join(code)
                f = fence_for(body_)
                blocks.append(("code", f"{f}text\n{body_}\n{f}"))
                code.clear()

        for _t, kind, obj in items:
            if kind == "table":
                flush_para(); flush_code()
                blocks.append(("table", gfm_table([[c or "" for c in r] for r in obj[1]])))
                ptxt.append("table")
                prev = None
                continue
            ln = obj
            ptxt.append(ln["text"])
            text = ln["text"]
            if ln["mono"]:
                flush_para()
                code.append(text)
                prev = ln
                continue
            flush_code()
            if ln["size"] in level_of and len(text) <= 120:
                flush_para()
                prefix = "#" * level_of[ln["size"]] + " "
                if prev is not None and prev.get("_h") == level_of[ln["size"]] and blocks and blocks[-1][0] == "h" \
                        and ln["top"] - prev["bottom"] < ln["size"]:
                    blocks[-1] = ("h", blocks[-1][1] + " " + escape_inline(text))
                else:
                    blocks.append(("h", prefix + escape_inline(text)))
                ln["_h"] = level_of[ln["size"]]
                prev = ln
                continue
            m = re.match(r"^[" + re.escape(BULLETS) + r"\-–*]\s+(.+)$", text) or None
            n = re.match(r"^(\d{1,3})[.)]\s+(.+)$", text)
            if m or n:
                flush_para()
                item = re.sub(r"^\\?[" + re.escape(BULLETS) + r"\-–*]\s+|^\d{1,3}[.)]\s+", "", ln["md"].strip())
                blocks.append(("li", ("- " + item) if m else f"{n.group(1)}. {item}"))
                prev = ln
                continue
            if ln["bold"] and len(text) <= 80 and not text.endswith((".", ",", ";")) and \
                    (prev is None or ln["top"] - prev["bottom"] > 4):
                flush_para()
                lvl = (max(level_of.values()) + 1) if level_of else 2
                blocks.append(("h", "#" * min(lvl, 6) + " " + escape_inline(text)))
                prev = ln
                continue
            gap = (ln["top"] - prev["bottom"]) if prev else 0
            if prev and gap > max(ln["size"] * 0.9, 6):
                flush_para()
            para.append(escape_line_start(ln["md"]) if not para else ln["md"])
            prev = ln
        flush_para(); flush_code()
        page_texts.append("\n".join(ptxt))
    report["warnings"].append("Estructura inferida por tamaño y estilo de fuente; las columnas múltiples pueden mezclar el orden.")
    out, prevk = [], None
    for kind, t in blocks:
        if out:
            out.append("\n" if (kind == "li" and prevk == "li") else "\n\n")
        out.append(t)
        prevk = kind
    result = tidy("".join(out))
    for uri in dict.fromkeys(link_uris):
        if uri not in result:
            report["losses"].append({"type": "enlace_no_convertido",
                                     "detail": f"{uri} (anotación del PDF sin texto visible equivalente)"})
    return result, page_texts


# ---------------------------------------------------------------- despacho

def extract_file(path, ocr="auto"):
    """Devuelve (markdown, reporte). Lanza OptimdError con códigos del contrato."""
    if not os.path.exists(path):
        raise OptimdError("E_SOURCE_NOT_FOUND", f"No existe el archivo: {path}")
    if not os.path.isfile(path):
        raise OptimdError("E_SOURCE_NOT_FOUND", f"La ruta no es un archivo: {path}")
    size = os.path.getsize(path)
    if size == 0:
        raise OptimdError("E_EMPTY_INPUT", f"El archivo está vacío: {path}")
    if size > MAX_BYTES:
        raise OptimdError("E_TOO_LARGE", f"El archivo supera el límite de {MAX_BYTES} bytes.")
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    if ext not in SUPPORTED:
        raise OptimdError("E_UNSUPPORTED_FORMAT",
                          f"Formato no soportado: .{ext or '(sin extensión)'}. Formatos: " + ", ".join(SUPPORTED) + ".",
                          hint="Convertir el archivo a un formato soportado o aportar su texto.")
    if ext == "docx":
        rep = new_report("docx", "stdlib-docx")
        return docx_to_md(path, rep), rep
    if ext == "pdf":
        rep = new_report("pdf", "pdfplumber")
        return pdf_to_md(path, rep, ocr), rep
    if ext in ("odt", "rtf"):
        rep = new_report(ext, "pandoc")
        return pandoc_to_md(path, ext, rep), rep
    if ext == "doc":
        rep = new_report("doc", "libreoffice+docx")
        return doc_to_md(path, rep), rep
    data = read_bytes(path)
    text, enc, warns = decode_bytes(data)
    if not text.strip():
        raise OptimdError("E_EMPTY_INPUT", f"El archivo no contiene texto: {path}")
    rep = new_report(ext, "stdlib")
    rep["encoding"] = enc
    rep["warnings"].extend(warns)
    if ext in ("md", "markdown"):
        return text, rep
    if ext in ("txt", "text"):
        return txt_to_md(text, rep), rep
    if ext in ("html", "htm"):
        return html_to_md(text, rep), rep
    if ext == "csv":
        return csv_to_md(text, rep), rep
    if ext == "json":
        return json_to_md(text, rep), rep
    return xml_to_md(text, rep), rep


def main(argv=None):
    ap = argparse.ArgumentParser(description="Convierte un documento a Markdown y reporta pérdidas.")
    ap.add_argument("input")
    ap.add_argument("--out", help="archivo .md de salida (no se sobrescribe)")
    ap.add_argument("--report", help="archivo JSON del reporte (no se sobrescribe)")
    ap.add_argument("--ocr", choices=["auto", "off"], default="auto")
    args = ap.parse_args(argv)
    try:
        md, rep = extract_file(args.input, args.ocr)
    except OptimdError as exc:
        print(json.dumps({"ok": False, "error": exc.as_dict()}, ensure_ascii=False, indent=2))
        return 1
    for target, content in ((args.out, md), (args.report, json.dumps(rep, ensure_ascii=False, indent=2) + "\n")):
        if target:
            try:
                fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
            except FileExistsError:
                print(json.dumps({"ok": False, "error": {"code": "E_IO", "message": f"{target} ya existe"}}))
                return 2
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(content)
    if args.out:
        print(json.dumps({"ok": True, "output": args.out, "report": rep}, ensure_ascii=False, indent=2))
    else:
        sys.stdout.write(md)
        sys.stderr.write(json.dumps(rep, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
