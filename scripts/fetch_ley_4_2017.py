#!/usr/bin/env python3
"""Download consolidated Ley 4/2017 (BOE-A-2017-10295) into an Obsidian vault.

Fetches the official consolidated XML from BOE Open Data, splits it into
Titulo_*/Capitulo_*.md files with YAML frontmatter and color-coding metadata,
builds INDEX.md, RECLASSIFICATION_GUIDE.md, and BOE_4_2017_Map.canvas, and
merges CSS/graph color coding into .obsidian/ without clobbering user settings.

Usage:
    C:\\Python312\\python.exe scripts\\fetch_ley_4_2017.py
    C:\\Python312\\python.exe scripts\\fetch_ley_4_2017.py --vault "path/to/vault"
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

BOE_ID = "BOE-A-2017-10295"
BOE_API_URL = (
    f"https://www.boe.es/datosabiertos/api/legislacion-consolidada/id/{BOE_ID}/texto"
)
BOE_ACT_URL = f"https://www.boe.es/buscar/act.php?id={BOE_ID}"
BOE_ELI_URL = "https://www.boe.es/eli/es-cn/l/2017/07/13/4/con"
DEFAULT_VAULT = r"H:/My Drive/Architecture & University/Normativa & Urbanismo/BOE_4_2017"

ROMAN_MAP: Dict[str, int] = {
    "PRELIMINAR": 0,
    "I": 1,
    "II": 2,
    "III": 3,
    "IV": 4,
    "V": 5,
    "VI": 6,
    "VII": 7,
    "VIII": 8,
    "IX": 9,
    "X": 10,
    "XI": 11,
    "XII": 12,
}

# Rule-type visual taxonomy (colors shared across CSS, Graph View, and Canvas).
TYPE_META: Dict[str, Dict[str, object]] = {
    "definitions": {
        "label": "Definitions & Principles",
        "hex": "#3aa1cf",
        "graph_rgb": 3842559,
        "canvas_color": "5",
        "prolog_role": "Ontology facts, base predicates, legal terminology",
    },
    "rules-exceptions": {
        "label": "Rules & Exceptions",
        "hex": "#3bb26a",
        "graph_rgb": 3912554,
        "canvas_color": "4",
        "prolog_role": "Defeasible rules, exceptions, s(CASP) NAF & classical negation",
    },
    "deadlines-caps": {
        "label": "Deadlines & Numeric Caps",
        "hex": "#f0a838",
        "graph_rgb": 15772712,
        "canvas_color": "2",
        "prolog_role": "CLP(Q) intervals, time limits, prescription clocks",
    },
    "sanctions-remediation": {
        "label": "Sanctions & Remediation",
        "hex": "#e9564d",
        "graph_rgb": 15292757,
        "canvas_color": "1",
        "prolog_role": "Infraction tiers, subsanacion abduction, restitution",
    },
    "planning-instruments": {
        "label": "Planning Instruments",
        "hex": "#a883f7",
        "graph_rgb": 11044599,
        "canvas_color": "6",
        "prolog_role": "Plan hierarchy, competence, zoning instruments",
    },
    "procedural": {
        "label": "Procedural & Organizational",
        "hex": "#94a3aa",
        "graph_rgb": 9741226,
        "canvas_color": "3",
        "prolog_role": "Administrative bodies, steps, transitions (lower priority)",
    },
}

# Classification table keyed by (titulo_num, capitulo_num).
# Special pseudo-keys: ("preambulo", 0), ("da", 0), ("dt", 0), ("df", 0), ("anexo", 0).
CLASSIFICATION: Dict[Tuple[object, int], Tuple[str, List[str], str]] = {
    ("preambulo", 0): ("definitions", [], "low"),
    ("anexo", 0): ("definitions", [], "medium"),
    ("da", 0): ("rules-exceptions", [], "medium"),
    ("dt", 0): ("deadlines-caps", [], "medium"),
    ("df", 0): ("procedural", [], "low"),
    # Titulo Preliminar
    (0, 1): ("definitions", [], "high"),
    (0, 2): ("definitions", [], "medium"),
    (0, 3): ("procedural", [], "low"),
    # Titulo I: Regimen juridico del suelo
    (1, 1): ("definitions", [], "medium"),
    (1, 2): ("definitions", ["type/rules-exceptions"], "high"),
    (1, 3): ("definitions", [], "medium"),
    (1, 4): ("definitions", ["type/rules-exceptions"], "high"),
    # Titulo II: Utilizacion del suelo rustico
    (2, 1): ("rules-exceptions", [], "high"),
    (2, 2): ("rules-exceptions", [], "high"),
    (2, 3): ("rules-exceptions", [], "high"),
    # Titulo III: Ordenacion del suelo
    (3, 1): ("planning-instruments", [], "low"),
    (3, 2): ("planning-instruments", [], "low"),
    (3, 3): ("planning-instruments", [], "medium"),
    (3, 4): ("planning-instruments", [], "low"),
    (3, 5): ("planning-instruments", [], "low"),
    (3, 6): ("planning-instruments", [], "low"),
    (3, 7): ("planning-instruments", [], "low"),
    (3, 8): ("planning-instruments", [], "medium"),
    # Titulo IV: ENP y Red Natura 2000
    (4, 1): ("definitions", [], "medium"),
    (4, 2): ("rules-exceptions", [], "medium"),
    (4, 3): ("procedural", [], "low"),
    (4, 4): ("rules-exceptions", [], "high"),
    (4, 5): ("procedural", [], "low"),
    # Titulo V: Actuaciones de nueva urbanizacion
    (5, 1): ("procedural", [], "low"),
    (5, 2): ("procedural", [], "low"),
    (5, 3): ("procedural", [], "low"),
    (5, 4): ("procedural", [], "low"),
    (5, 5): ("procedural", [], "low"),
    (5, 6): ("rules-exceptions", [], "medium"),
    (5, 7): ("rules-exceptions", [], "medium"),
    (5, 8): ("procedural", [], "low"),
    # Titulo VI: Actuaciones sobre el medio urbano
    (6, 1): ("planning-instruments", [], "low"),
    (6, 2): ("planning-instruments", [], "low"),
    (6, 3): ("planning-instruments", [], "medium"),
    # Titulo VII: Expropiacion forzosa (no chapters)
    (7, 0): ("procedural", [], "low"),
    # Titulo VIII: Intervencion administrativa
    (8, 1): ("rules-exceptions", [], "high"),
    (8, 2): ("rules-exceptions", [], "high"),
    # Titulo IX: Proteccion de la legalidad
    (9, 1): ("sanctions-remediation", [], "high"),
    (9, 2): ("sanctions-remediation", ["type/deadlines-caps"], "high"),
    (9, 3): ("sanctions-remediation", [], "high"),
    # Titulo X: Regimen sancionador
    (10, 1): ("sanctions-remediation", [], "high"),
    (10, 2): ("deadlines-caps", [], "high"),
    (10, 3): ("procedural", [], "medium"),
    (10, 4): ("deadlines-caps", [], "high"),
}

SHORT_TITLE_SLUGS: Dict[int, str] = {
    0: "Preliminar",
    1: "Regimen_juridico_del_suelo",
    2: "Utilizacion_del_suelo_rustico",
    3: "Ordenacion_del_suelo",
    4: "Espacios_naturales_y_Red_Natura_2000",
    5: "Actuaciones_de_nueva_urbanizacion",
    6: "Actuaciones_sobre_el_medio_urbano",
    7: "Expropiacion_forzosa",
    8: "Intervencion_administrativa",
    9: "Proteccion_de_la_legalidad",
    10: "Regimen_sancionador",
}


@dataclass
class DocSection:
    rel_path: str
    group_key: str
    group_label: str
    titulo_num: object
    titulo: str
    capitulo_num: int
    capitulo: str
    rule_type: str
    secondary_tags: List[str]
    priority: str
    boe_anchor: str
    article_labels: List[str] = field(default_factory=list)
    article_count: int = 0
    body_parts: List[str] = field(default_factory=list)


def strip_accents(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in norm if not unicodedata.combining(ch))


def ascii_slug(text: str, max_len: int = 55) -> str:
    s = strip_accents(text).strip()
    s = re.sub(r"[^A-Za-z0-9]+", "_", s)
    s = s.strip("_")
    if not s:
        return "Sin_titulo"
    if len(s) > max_len:
        cut = s[:max_len]
        if "_" in cut:
            cut = cut.rsplit("_", 1)[0]
        s = cut.rstrip("_")
    return s


def collapse_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def elem_text(el: ET.Element) -> str:
    return collapse_ws("".join(el.itertext()))


def parse_roman(label: str) -> Optional[int]:
    up = strip_accents(label).upper().strip()
    if "PRELIMINAR" in up:
        return 0
    m = re.search(r"\b(PRELIMINAR|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I)\b", up)
    if not m:
        return None
    return ROMAN_MAP.get(m.group(1))


def fmt_date(raw: str) -> str:
    if len(raw) == 8 and raw.isdigit():
        return f"{raw[0:4]}-{raw[4:6]}-{raw[6:8]}"
    return raw


def yaml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def render_table(tbl: ET.Element) -> str:
    rows: List[List[str]] = []
    for tr in tbl.findall(".//tr"):
        cells = []
        for cell in list(tr):
            if cell.tag in ("th", "td"):
                txt = elem_text(cell).replace("|", "\\|")
                cells.append(txt)
        if cells:
            rows.append(cells)
    if not rows:
        return ""
    ncols = max(len(r) for r in rows)
    norm_rows = [r + [""] * (ncols - len(r)) for r in rows]
    lines = [
        "| " + " | ".join(norm_rows[0]) + " |",
        "| " + " | ".join("---" for _ in range(ncols)) + " |",
    ]
    for r in norm_rows[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def render_version_children(
    ver: ET.Element,
    block_id: str,
    block_tipo: str,
    block_titulo: str,
) -> List[str]:
    parts: List[str] = []
    vigencia = fmt_date(ver.get("fecha_vigencia", ""))
    meta_added = False
    is_article = block_tipo == "precepto" and strip_accents(block_titulo).lower().startswith("articulo")

    for child in list(ver):
        tag = child.tag
        if tag == "p":
            pclass = child.get("class", "")
            text = elem_text(child)
            if not text:
                continue
            if pclass == "articulo":
                parts.append(f"## {text}")
                meta_bits = [f"[BOE]({BOE_ACT_URL}#{block_id})"]
                if vigencia:
                    meta_bits.append(f"Vigencia: {vigencia}")
                parts.append(" | ".join(meta_bits))
                meta_added = True
            elif pclass == "seccion":
                parts.append(f"### {text}")
            elif pclass in ("anexo_num", "anexo_tit"):
                parts.append(f"### {text}")
            elif pclass in ("centro_negrita", "centro_redonda", "centro_cursiva"):
                parts.append(f"**{text}**")
            elif pclass in ("sangrado", "sangrado_2", "sangrado_articulo"):
                parts.append(f"  {text}")
            else:
                parts.append(text)
        elif tag == "blockquote":
            qlines: List[str] = []
            for sub in child.iter("p"):
                stxt = elem_text(sub)
                if stxt:
                    qlines.append(f"> {stxt}")
            if qlines:
                parts.append("\n".join(qlines))
            else:
                qtxt = elem_text(child)
                if qtxt:
                    parts.append(f"> {qtxt}")
        elif tag == "table":
            tmd = render_table(child)
            if tmd:
                parts.append(tmd)

    if is_article and not meta_added:
        meta_bits = [f"[BOE]({BOE_ACT_URL}#{block_id})"]
        if vigencia:
            meta_bits.append(f"Vigencia: {vigencia}")
        parts.insert(0, " | ".join(meta_bits))
        parts.insert(0, f"## {block_titulo}")

    return parts


def fetch_boe_xml(url: str) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/xml",
            "User-Agent": "prolog-testing-ley-4-2017-fetcher/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def classify(key: Tuple[object, int]) -> Tuple[str, List[str], str]:
    return CLASSIFICATION.get(key, ("procedural", [], "low"))


def short_art_label(block_titulo: str) -> str:
    txt = strip_accents(block_titulo).strip()
    m = re.match(r"Articulo\s+(.+)", txt, flags=re.IGNORECASE)
    if m:
        return f"Art. {m.group(1)}"
    return txt


def parse_law_sections(xml_bytes: bytes) -> List[DocSection]:
    root = ET.fromstring(xml_bytes)
    blocks = root.findall(".//bloque")

    sections: List[DocSection] = []
    current_section: Optional[DocSection] = None

    titulo_num: Optional[int] = None
    titulo_name = ""
    titulo_folder = ""
    titulo_label = ""
    titulo_anchor = ""

    capitulo_num = 0
    capitulo_name = ""

    special_sections: Dict[str, DocSection] = {}

    def get_special(kind: str, rel_path: str, title: str, anchor: str) -> DocSection:
        if kind not in special_sections:
            rtype, sec_tags, prio = classify((kind, 0))
            grp_key = "preambulo" if kind == "preambulo" else "disposiciones"
            grp_label = "Preambulo" if kind == "preambulo" else "Disposiciones y Anexo"
            sec = DocSection(
                rel_path=rel_path,
                group_key=grp_key,
                group_label=grp_label,
                titulo_num=kind,
                titulo=title,
                capitulo_num=0,
                capitulo=title,
                rule_type=rtype,
                secondary_tags=sec_tags,
                priority=prio,
                boe_anchor=anchor,
            )
            special_sections[kind] = sec
            sections.append(sec)
        return special_sections[kind]

    for b in blocks:
        bid = b.get("id", "")
        btipo = b.get("tipo", "")
        btitulo = collapse_ws(b.get("titulo", ""))
        vers = b.findall("version")
        if not vers:
            continue
        ver = vers[-1]

        if btipo in ("nota_inicial", "firma"):
            continue

        if btipo == "preambulo":
            sec = get_special("preambulo", "00_Preambulo.md", "Preambulo", bid)
            sec.body_parts.append(f"[BOE]({BOE_ACT_URL}#{bid})")
            sec.body_parts.extend(render_version_children(ver, bid, btipo, btitulo))
            current_section = sec
            continue

        if btipo == "encabezado":
            up = strip_accents(btitulo).upper()
            ps = [elem_text(p) for p in ver.findall("p") if elem_text(p)]
            subtitle = ps[1] if len(ps) >= 2 else (ps[0] if ps else "")

            if up.startswith("TITULO"):
                tnum = parse_roman(btitulo)
                titulo_num = tnum if tnum is not None else -1
                titulo_name = subtitle if subtitle and subtitle != btitulo else btitulo
                slug = SHORT_TITLE_SLUGS.get(titulo_num, ascii_slug(titulo_name, 40))
                titulo_folder = f"Titulo_{titulo_num:02d}_{slug}"
                titulo_label = (
                    f"Titulo Preliminar: {titulo_name}"
                    if titulo_num == 0
                    else f"Titulo {titulo_num}: {titulo_name}"
                )
                titulo_anchor = bid
                capitulo_num = 0
                capitulo_name = ""
                current_section = None
                continue

            if up.startswith("CAPITULO"):
                cnum = parse_roman(btitulo)
                capitulo_num = cnum if cnum is not None else 0
                capitulo_name = subtitle if subtitle else btitulo
                cslug = ascii_slug(capitulo_name, 55)
                rel = f"{titulo_folder}/Capitulo_{capitulo_num:02d}_{cslug}.md"
                tnum_key = titulo_num if titulo_num is not None else -1
                rtype, sec_tags, prio = classify((tnum_key, capitulo_num))
                sec = DocSection(
                    rel_path=rel,
                    group_key=titulo_folder,
                    group_label=titulo_label,
                    titulo_num=tnum_key,
                    titulo=titulo_label,
                    capitulo_num=capitulo_num,
                    capitulo=f"Capitulo {capitulo_num}: {capitulo_name}",
                    rule_type=rtype,
                    secondary_tags=sec_tags,
                    priority=prio,
                    boe_anchor=bid,
                )
                sections.append(sec)
                current_section = sec
                continue

            if "ANEXO" in up:
                sec = get_special(
                    "anexo",
                    "Disposiciones/Anexo.md",
                    "Anexo",
                    bid,
                )
                sec.body_parts.extend(render_version_children(ver, bid, btipo, btitulo))
                current_section = sec
                continue

            # Section headings (SECCION ...) stay inside the current chapter.
            if current_section is not None:
                sec_title = " - ".join(ps) if ps else btitulo
                current_section.body_parts.append(f"### {sec_title}")
            continue

        if btipo == "precepto":
            plain = strip_accents(btitulo).lower()
            if plain.startswith("disposicion adicional"):
                sec = get_special(
                    "da",
                    "Disposiciones/Disposiciones_adicionales.md",
                    "Disposiciones adicionales",
                    bid,
                )
                sec.body_parts.extend(render_version_children(ver, bid, btipo, btitulo))
                sec.article_count += 1
                sec.article_labels.append(btitulo)
                continue
            if plain.startswith("disposicion transitoria"):
                sec = get_special(
                    "dt",
                    "Disposiciones/Disposiciones_transitorias.md",
                    "Disposiciones transitorias",
                    bid,
                )
                sec.body_parts.extend(render_version_children(ver, bid, btipo, btitulo))
                sec.article_count += 1
                sec.article_labels.append(btitulo)
                continue
            if plain.startswith("disposicion derogatoria") or plain.startswith("disposicion final"):
                sec = get_special(
                    "df",
                    "Disposiciones/Disposiciones_derogatorias_y_finales.md",
                    "Disposiciones derogatorias y finales",
                    bid,
                )
                sec.body_parts.extend(render_version_children(ver, bid, btipo, btitulo))
                sec.article_count += 1
                sec.article_labels.append(btitulo)
                continue

            # Regular article. If current Titulo has no Capitulo (e.g., Titulo VII),
            # create Capitulo_00_*.md inside the Titulo folder.
            if current_section is None or current_section.group_key != titulo_folder:
                tnum_key = titulo_num if titulo_num is not None else -1
                cslug = SHORT_TITLE_SLUGS.get(tnum_key, ascii_slug(titulo_name, 45))
                rel = f"{titulo_folder}/Capitulo_00_{cslug}.md"
                rtype, sec_tags, prio = classify((tnum_key, 0))
                sec = DocSection(
                    rel_path=rel,
                    group_key=titulo_folder,
                    group_label=titulo_label,
                    titulo_num=tnum_key,
                    titulo=titulo_label,
                    capitulo_num=0,
                    capitulo=titulo_name,
                    rule_type=rtype,
                    secondary_tags=sec_tags,
                    priority=prio,
                    boe_anchor=titulo_anchor or bid,
                )
                sections.append(sec)
                current_section = sec

            if plain.startswith("articulo"):
                current_section.article_count += 1
                current_section.article_labels.append(short_art_label(btitulo))
            current_section.body_parts.extend(render_version_children(ver, bid, btipo, btitulo))

    return sections


def article_range_str(sec: DocSection) -> str:
    if not sec.article_labels:
        return "N/A"
    if len(sec.article_labels) == 1:
        return sec.article_labels[0]
    return f"{sec.article_labels[0]} - {sec.article_labels[-1]}"


def write_section_md(vault: pathlib.Path, sec: DocSection, fetched_date: str) -> None:
    target = vault / pathlib.PurePosixPath(sec.rel_path)
    target.parent.mkdir(parents=True, exist_ok=True)

    art_range = article_range_str(sec)
    boe_url = f"{BOE_ACT_URL}#{sec.boe_anchor}" if sec.boe_anchor else BOE_ACT_URL
    tags = ["ley-4-2017", f"type/{sec.rule_type}"] + sec.secondary_tags + [f"priority/{sec.priority}"]
    # Deduplicate preserving order
    seen = set()
    uniq_tags = [t for t in tags if not (t in seen or seen.add(t))]

    meta = TYPE_META[sec.rule_type]
    fm_lines = [
        "---",
        f"boe_id: {yaml_quote(BOE_ID)}",
        f"titulo_num: {yaml_quote(str(sec.titulo_num))}",
        f"titulo: {yaml_quote(sec.titulo)}",
        f"capitulo_num: {sec.capitulo_num}",
        f"capitulo: {yaml_quote(sec.capitulo)}",
        f"articles: {yaml_quote(art_range)}",
        f"article_count: {sec.article_count}",
        f"rule_type: {yaml_quote(sec.rule_type)}",
        f"priority: {yaml_quote(sec.priority)}",
        'prolog_status: "todo"',
        f"boe_url: {yaml_quote(boe_url)}",
        f"eli_url: {yaml_quote(BOE_ELI_URL)}",
        f"fetched: {yaml_quote(fetched_date)}",
        'parent: "[[INDEX]]"',
        "tags:",
    ]
    for t in uniq_tags:
        fm_lines.append(f"  - {t}")
    fm_lines += [
        "cssclasses:",
        f"  - boe-{sec.rule_type}",
        "---",
        "",
        f"> [!info] {sec.titulo} -- {sec.capitulo}",
        f"> **Articles:** {art_range} ({sec.article_count}) | "
        f"**Type:** `{sec.rule_type}` ({meta['label']}) | "
        f"**Priority:** `{sec.priority}` | "
        f"**Source:** [BOE]({boe_url}) | [ELI]({BOE_ELI_URL})",
        "",
        f"# {sec.capitulo}",
        "",
    ]

    content = "\n".join(fm_lines) + "\n\n".join(sec.body_parts) + "\n"
    target.write_text(content, encoding="utf-8", newline="\n")


def wiki_target(rel_path: str) -> str:
    return rel_path[:-3] if rel_path.endswith(".md") else rel_path


def write_index_md(vault: pathlib.Path, sections: List[DocSection], fetched_date: str) -> None:
    total_articles = sum(
        s.article_count
        for s in sections
        if s.rel_path.startswith("Titulo_")
    )
    total_chapters = sum(1 for s in sections if s.rel_path.startswith("Titulo_"))

    lines = [
        "---",
        f'boe_id: "{BOE_ID}"',
        f'fetched: "{fetched_date}"',
        "tags:",
        "  - ley-4-2017",
        "  - index",
        "---",
        "",
        "# Ley 4/2017 (Canarias) - Suelo y Espacios Naturales Protegidos",
        "",
        f"> [!abstract] Consolidated BOE Snapshot ({fetched_date})",
        f"> **Source:** [BOE-A-2017-10295]({BOE_ACT_URL}) | [ELI Permalink]({BOE_ELI_URL})  ",
        f"> **Scope:** {total_chapters} chapter notes (`Titulo_*/Capitulo_*.md`), "
        f"{total_articles} articles + Preambulo + Disposiciones + Anexo.  ",
        "> **Views:** [[BOE_4_2017_Map.canvas|Visual Canvas Map]] | [[RECLASSIFICATION_GUIDE|Reclassification Guide]]",
        "",
        "## Color-Coding Legend",
        "",
        "| `rule_type` | Color | Hex | Prolog / s(CASP) Role |",
        "| --- | --- | --- | --- |",
    ]
    for rtype, meta in TYPE_META.items():
        lines.append(
            f"| `{rtype}` | `{meta['label']}` | `{meta['hex']}` | {meta['prolog_role']} |"
        )

    lines += [
        "",
        "## High-Priority Chapters (Dataview)",
        "",
        "```dataview",
        "TABLE titulo, capitulo, articles, rule_type, prolog_status",
        'FROM #ley-4-2017 AND #priority/high',
        "SORT titulo_num ASC, capitulo_num ASC",
        "```",
        "",
        "## Chapters Grouped by Rule Type (Dataview)",
        "",
        "```dataview",
        "TABLE length(rows) AS Chapters, rows.file.link AS Files",
        "FROM #ley-4-2017",
        "WHERE rule_type",
        "GROUP BY rule_type",
        "```",
        "",
        "## Complete Table of Contents",
        "",
    ]

    groups: List[Tuple[str, str, List[DocSection]]] = []
    group_idx: Dict[str, int] = {}
    for s in sections:
        if s.group_key not in group_idx:
            group_idx[s.group_key] = len(groups)
            groups.append((s.group_key, s.group_label, []))
        groups[group_idx[s.group_key]][2].append(s)

    for _gkey, glabel, items in groups:
        lines.append(f"### {glabel}")
        lines.append("")
        for s in items:
            wt = wiki_target(s.rel_path)
            art_str = article_range_str(s)
            lines.append(
                f"- [[{wt}|{s.capitulo}]] -- {art_str} (`{s.rule_type}`, `{s.priority}`)"
            )
        lines.append("")

    (vault / "INDEX.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def write_reclassification_guide(vault: pathlib.Path) -> None:
    content = """---
tags:
  - ley-4-2017
  - guide
---

# Reclassification Guide: 3-Layer Method

Keep the official `Titulo_*/Capitulo_*.md` files **intact** so re-running
`scripts/fetch_ley_4_2017.py` never breaks your folder layout. Classify by purpose
across three lightweight layers instead of moving or duplicating text.

## Layer 1: Chapter-Level Frontmatter (already applied)

Every chapter file carries YAML fields:

- `rule_type`: `definitions`, `rules-exceptions`, `deadlines-caps`, `sanctions-remediation`, `planning-instruments`, `procedural`
- `priority`: `high`, `medium`, `low`
- `prolog_status`: `todo` | `triaged` | `encoded` | `verified`
- `tags`: `#ley-4-2017`, `#type/<rule_type>`, `#priority/<priority>`
- `cssclasses`: `boe-<rule_type>` (drives accent borders via `.obsidian/snippets/boe-color-coding.css`)

Color coding updates automatically in:
- **Note headers & tag pills** (CSS snippet `boe-color-coding`)
- **Graph View** (`colorGroups` in `.obsidian/graph.json`)
- **Canvas Map** ([[BOE_4_2017_Map.canvas]])

## Layer 2: Article-Level Inline Tagging (when triaging a chapter)

When reading a chapter to extract Prolog / `s(CASP)` rules, add one compact inline
tag right under each `## Articulo ...` heading (no moving text needed):

- `#art/definition` `[kind:: definition]`
- `#art/rule-exception` `[kind:: rule-exception]`
- `#art/deadline-cap` `[kind:: deadline-cap]`
- `#art/remediation` `[kind:: remediation]`
- `#art/sanction` `[kind:: sanction]`
- `#art/skip` `[kind:: skip]`

Optional Prolog cross-reference field: `[prolog:: ley_4_2017/rules/t09_c02_restablecimiento.pl]`

## Layer 3: Virtual Views via Dataview & Bases (zero duplication)

Use these live queries anywhere in the vault to see all chapters by purpose or
progress without reorganizing folders:

### Encoding Progress Dashboard

```dataview
TABLE titulo, capitulo, rule_type, priority, prolog_status
FROM #ley-4-2017
WHERE prolog_status != "todo" OR priority = "high"
SORT priority ASC, titulo_num ASC, capitulo_num ASC
```

### Triaged Chapters Missing Prolog Encoding

```dataview
LIST articles
FROM #ley-4-2017 AND #priority/high
WHERE prolog_status = "todo"
SORT titulo_num ASC, capitulo_num ASC
```

### Filter by Rule Purpose

- `#type/definitions` -- Ontology & base predicates
- `#type/rules-exceptions` -- Core defeasible rules & exceptions
- `#type/deadlines-caps` -- Continuous time / `CLP(Q)` limits
- `#type/sanctions-remediation` -- Infractions, *subsanacion*, restitution
- `#type/planning-instruments` -- Plan hierarchy & zoning instruments
- `#type/procedural` -- Administrative steps & bodies
"""
    (vault / "RECLASSIFICATION_GUIDE.md").write_text(content, encoding="utf-8", newline="\n")


def write_canvas_map(vault: pathlib.Path, sections: List[DocSection]) -> None:
    groups: List[Tuple[str, str, List[DocSection]]] = []
    group_idx: Dict[str, int] = {}
    for s in sections:
        if s.group_key not in group_idx:
            group_idx[s.group_key] = len(groups)
            groups.append((s.group_key, s.group_label, []))
        groups[group_idx[s.group_key]][2].append(s)

    nodes: List[Dict[str, object]] = []
    edges: List[Dict[str, object]] = []

    cols = 4
    node_w = 340
    node_h = 70
    gap_y = 16
    pad_x = 24
    pad_top = 54
    pad_bottom = 24
    group_w = node_w + 2 * pad_x
    col_gap = 60
    row_gap = 60

    # Place INDEX note at the top center-left.
    nodes.append(
        {
            "id": "node_index",
            "type": "file",
            "file": "INDEX.md",
            "x": 0,
            "y": -160,
            "width": 360,
            "height": 90,
            "color": "5",
        }
    )
    nodes.append(
        {
            "id": "node_guide",
            "type": "file",
            "file": "RECLASSIFICATION_GUIDE.md",
            "x": 420,
            "y": -160,
            "width": 360,
            "height": 90,
            "color": "3",
        }
    )

    row_y = 0
    for row_start in range(0, len(groups), cols):
        row_groups = groups[row_start : row_start + cols]
        max_h = 0
        for col_i, (gkey, glabel, items) in enumerate(row_groups):
            gx = col_i * (group_w + col_gap)
            gy = row_y
            gh = pad_top + len(items) * node_h + max(0, len(items) - 1) * gap_y + pad_bottom
            if gh > max_h:
                max_h = gh
            gid = f"grp_{ascii_slug(gkey, 30)}"
            nodes.append(
                {
                    "id": gid,
                    "type": "group",
                    "label": glabel,
                    "x": gx,
                    "y": gy,
                    "width": group_w,
                    "height": gh,
                }
            )
            for idx, sec in enumerate(items):
                nid = f"file_{ascii_slug(sec.rel_path, 40)}_{idx}"
                ny = gy + pad_top + idx * (node_h + gap_y)
                nodes.append(
                    {
                        "id": nid,
                        "type": "file",
                        "file": sec.rel_path,
                        "x": gx + pad_x,
                        "y": ny,
                        "width": node_w,
                        "height": node_h,
                        "color": str(TYPE_META[sec.rule_type]["canvas_color"]),
                    }
                )
        row_y += max_h + row_gap

    canvas_obj = {"nodes": nodes, "edges": edges}
    (vault / "BOE_4_2017_Map.canvas").write_text(
        json.dumps(canvas_obj, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def update_obsidian_color_config(vault: pathlib.Path) -> None:
    obs = vault / ".obsidian"
    snippets_dir = obs / "snippets"
    snippets_dir.mkdir(parents=True, exist_ok=True)

    clean_css: List[str] = [
        "/* Color coding for Ley 4/2017 (BOE-A-2017-10295) Obsidian vault.",
        "   Works with Minimal theme in both light and dark modes. */",
        "",
    ]
    for rtype, meta in TYPE_META.items():
        hex_col = meta["hex"]
        clean_css += [
            f".boe-{rtype} .inline-title,",
            f".boe-{rtype} .markdown-preview-view h1:first-of-type {{",
            f"    border-left: 5px solid {hex_col};",
            "    padding-left: 10px;",
            f"    color: {hex_col};",
            "}",
            f'.boe-{rtype} .callout[data-callout="info"] {{',
            f"    border-left: 4px solid {hex_col};",
            "}",
            f'a.tag[href="#type/{rtype}"] {{',
            f"    background-color: {hex_col}26;",
            f"    color: {hex_col};",
            f"    border: 1px solid {hex_col}66;",
            "}",
            "",
        ]

    (snippets_dir / "boe-color-coding.css").write_text(
        "\n".join(clean_css), encoding="ascii", newline="\n"
    )

    # Merge appearance.json without losing existing user settings.
    app_path = obs / "appearance.json"
    app_data: Dict[str, object] = {}
    if app_path.exists():
        app_data = json.loads(app_path.read_text(encoding="utf-8"))
    enabled = list(app_data.get("enabledCssSnippets", []))  # type: ignore[arg-type]
    if "boe-color-coding" not in enabled:
        enabled.append("boe-color-coding")
    app_data["enabledCssSnippets"] = enabled
    app_path.write_text(
        json.dumps(app_data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    # Merge graph.json without losing existing user physics/display settings.
    graph_path = obs / "graph.json"
    graph_data: Dict[str, object] = {}
    if graph_path.exists():
        graph_data = json.loads(graph_path.read_text(encoding="utf-8"))
    graph_data["collapse-color-groups"] = False
    graph_data["colorGroups"] = [
        {
            "query": f"tag:#type/{rtype}",
            "color": {"a": 1, "rgb": meta["graph_rgb"]},
        }
        for rtype, meta in TYPE_META.items()
    ]
    graph_path.write_text(
        json.dumps(graph_data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fetch consolidated Ley 4/2017 from BOE into an Obsidian vault."
    )
    parser.add_argument(
        "--vault",
        default=DEFAULT_VAULT,
        help="Target Obsidian vault directory",
    )
    args = parser.parse_args()

    vault = pathlib.Path(args.vault)
    vault.mkdir(parents=True, exist_ok=True)
    fetched_date = dt.date.today().isoformat()

    print(f"Fetching {BOE_API_URL} ...")
    xml_bytes = fetch_boe_xml(BOE_API_URL)
    print(f"Downloaded {len(xml_bytes)} bytes of consolidated XML.")

    sections = parse_law_sections(xml_bytes)
    for sec in sections:
        write_section_md(vault, sec, fetched_date)

    write_index_md(vault, sections, fetched_date)
    write_reclassification_guide(vault)
    write_canvas_map(vault, sections)
    update_obsidian_color_config(vault)

    chapter_files = [s for s in sections if s.rel_path.startswith("Titulo_")]
    total_articles = sum(s.article_count for s in chapter_files)
    other_files = [s for s in sections if not s.rel_path.startswith("Titulo_")]
    print(f"Wrote {len(chapter_files)} Titulo/Capitulo files ({total_articles} articles).")
    print(f"Wrote {len(other_files)} Preambulo/Disposiciones/Anexo files.")
    print(f"Vault ready at: {vault}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
