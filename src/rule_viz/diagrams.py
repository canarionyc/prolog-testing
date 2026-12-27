"""Pure-ASCII, mobile-first SVG diagram generators for automatic rule verification."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

from .runner import clip_polygon_halfplanes, extract_halfplanes, format_term

FONT_STACK = "'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO_STACK = "'Cascadia Mono', Consolas, 'Courier New', monospace"


def _svg_root(width: int, height: int) -> ET.Element:
    """Create a responsive mobile-first SVG root element with arrow markers."""
    root = ET.Element(
        "svg",
        {
            "xmlns": "http://www.w3.org/2000/svg",
            "viewBox": f"0 0 {width} {height}",
            "width": str(width),
            "height": str(height),
            "style": f"max-width:100%;height:auto;display:block;font-family:{FONT_STACK};",
        },
    )
    defs = ET.SubElement(root, "defs")
    for marker_id, color in (
        ("arrow-green", "#059669"),
        ("arrow-red", "#DC2626"),
        ("arrow-slate", "#64748B"),
    ):
        marker = ET.SubElement(
            defs,
            "marker",
            {
                "id": marker_id,
                "viewBox": "0 0 10 10",
                "refX": "8",
                "refY": "5",
                "markerWidth": "7",
                "markerHeight": "7",
                "orient": "auto-start-reverse",
            },
        )
        ET.SubElement(
            marker,
            "path",
            {"d": "M 0 1.5 L 9 5 L 0 8.5 z", "fill": color},
        )
    return root


def _rect(
    parent: ET.Element,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fill: str = "#FFFFFF",
    stroke: str = "none",
    stroke_width: float = 1.0,
    rx: float = 0.0,
    fill_opacity: str | None = None,
    stroke_dasharray: str | None = None,
) -> ET.Element:
    attrs: dict[str, str] = {
        "x": f"{x:.1f}",
        "y": f"{y:.1f}",
        "width": f"{w:.1f}",
        "height": f"{h:.1f}",
        "fill": fill,
    }
    if stroke != "none":
        attrs["stroke"] = stroke
        attrs["stroke-width"] = f"{stroke_width:.1f}"
    if rx > 0:
        attrs["rx"] = f"{rx:.1f}"
    if fill_opacity is not None:
        attrs["fill-opacity"] = fill_opacity
    if stroke_dasharray is not None:
        attrs["stroke-dasharray"] = stroke_dasharray
    return ET.SubElement(parent, "rect", attrs)


def _text(
    parent: ET.Element,
    x: float,
    y: float,
    content: str,
    *,
    size: float = 13.0,
    weight: str = "400",
    fill: str = "#0F172A",
    anchor: str = "start",
    family: str | None = None,
) -> ET.Element:
    attrs: dict[str, str] = {
        "x": f"{x:.1f}",
        "y": f"{y:.1f}",
        "font-size": f"{size:.1f}",
        "font-weight": weight,
        "fill": fill,
        "text-anchor": anchor,
    }
    if family is not None:
        attrs["font-family"] = family
    elem = ET.SubElement(parent, "text", attrs)
    elem.text = content
    return elem


def _line(
    parent: ET.Element,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    *,
    stroke: str = "#CBD5E1",
    stroke_width: float = 1.0,
    dasharray: str | None = None,
    marker_end: str | None = None,
) -> ET.Element:
    attrs: dict[str, str] = {
        "x1": f"{x1:.1f}",
        "y1": f"{y1:.1f}",
        "x2": f"{x2:.1f}",
        "y2": f"{y2:.1f}",
        "stroke": stroke,
        "stroke-width": f"{stroke_width:.1f}",
    }
    if dasharray is not None:
        attrs["stroke-dasharray"] = dasharray
    if marker_end is not None:
        attrs["marker-end"] = marker_end
    return ET.SubElement(parent, "line", attrs)


def _write_svg(root: ET.Element, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    xml_str = svg_to_string(root)
    out_path.write_text(xml_str, encoding="utf-8")
    return out_path


def svg_to_string(root: ET.Element) -> str:
    """Serialize an SVG ElementTree into a UTF-8 pure-ASCII XML string."""
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode") + "\n"


# ---------------------------------------------------------------------------
# 1. Landscape Comparison Diagram (Lean 4 vs Prolog+CLP vs s(CASP))
# ---------------------------------------------------------------------------

def build_landscape_svg() -> str:
    """Build the vertical mobile-friendly Lean 4 vs Prolog vs s(CASP) SVG string."""
    root = _svg_root(640, 760)
    _rect(root, 0, 0, 640, 760, fill="#F8FAFC")

    # Header
    _rect(root, 0, 0, 640, 82, fill="#0F172A")
    _text(root, 24, 34, "Automatic Rule Verification Stack", size=20, weight="700", fill="#FFFFFF")
    _text(
        root,
        24,
        58,
        "From Lean 4 theorem proving to s(CASP) and CLP visualizers",
        size=13,
        fill="#CBD5E1",
    )

    cards = [
        {
            "y": 96,
            "h": 144,
            "title": "1. Lean 4 -- Interactive Theorem Proving",
            "badge": "UNIVERSAL PROOFS",
            "accent": "#4F46E5",
            "badge_bg": "#EEF2FF",
            "card_bg": "#FFFFFF",
            "lines": [
                "Model: Dependent type theory (Curry-Howard correspondence)",
                "Strength: Proves forall-x theorems over infinite structures",
                "Workflow: Tactic scripts + kernel-verified proof terms",
                "Visuals: Interactive InfoView goal and hypothesis state",
            ],
        },
        {
            "y": 254,
            "h": 144,
            "title": "2. SWI-Prolog + CLP(B) / CLP(Q)",
            "badge": "SYMBOLIC + SOLVERS",
            "accent": "#2563EB",
            "badge_bg": "#EFF6FF",
            "card_bg": "#FFFFFF",
            "lines": [
                "Model: SLD resolution + Boolean BDDs + rational simplex",
                "Strength: Exhaustive rule search, sat_count/2, exact polyhedra",
                "Workflow: Query logic directly or export structured JSON",
                "Visuals: Reduced BDD DAGs and continuous feasibility regions",
            ],
        },
        {
            "y": 412,
            "h": 182,
            "title": "3. s(CASP) / ssCASP (Installed Here)",
            "badge": "THIS WORKSPACE",
            "accent": "#059669",
            "badge_bg": "#D1FAE5",
            "card_bg": "#ECFDF5",
            "lines": [
                "Model: Goal-directed ASP without grounding (NMR + duals)",
                "Strength: Defaults + exceptions (not vs -), continuous rules",
                "Workflow: swipl sscasp --tree --human --html / --json",
                "Visuals: Collapsible HTML audit trees, SVG proofs, Marimo",
                "Audit key: Proves BOTH why approved AND why rejected (-)",
            ],
        },
    ]

    for card in cards:
        cy = card["y"]
        ch = card["h"]
        accent = card["accent"]
        _rect(root, 20, cy, 600, ch, fill=card["card_bg"], stroke=accent, stroke_width=2.0, rx=10)
        _rect(root, 20, cy, 8, ch, fill=accent, rx=2)
        _text(root, 40, cy + 28, card["title"], size=15.5, weight="700", fill="#0F172A")

        _rect(root, 464, cy + 10, 142, 24, fill=card["badge_bg"], stroke=accent, stroke_width=1.0, rx=12)
        _text(root, 535, cy + 26, card["badge"], size=10.5, weight="700", fill=accent, anchor="middle")

        for idx, line_txt in enumerate(card["lines"]):
            ly = cy + 56 + idx * 24
            _text(root, 40, ly, line_txt, size=12.5, fill="#1E293B")

    # Bottom Strip: 4 Live Visualizers
    _rect(root, 20, 610, 600, 132, fill="#FFFFFF", stroke="#CBD5E1", stroke_width=1.5, rx=10)
    _text(root, 36, 636, "Four Live Visualization Outputs Built in This Tutorial", size=14, weight="700", fill="#0F172A")

    tiles = [
        (36, 650, "1. Justification Proof Trees", "SVG + collapsible HTML (TRUE / NOT / FALSE)"),
        (328, 650, "2. CLP(Q) Feasible Regions", "Exact 2D rational compliance polyhedra"),
        (36, 694, "3. CLP(B) Decision BDDs", "Reduced Boolean policy graph + sat_count"),
        (328, 694, "4. Local Interactive Web UIs", "Built-in s(CASP) http.pl + Marimo dashboard"),
    ]
    for tx, ty, title_t, sub_t in tiles:
        _rect(root, tx, ty, 276, 36, fill="#F1F5F9", stroke="#E2E8F0", stroke_width=1.0, rx=6)
        _text(root, tx + 10, ty + 15, title_t, size=11.5, weight="700", fill="#0F172A")
        _text(root, tx + 10, ty + 30, sub_t, size=10.0, fill="#475569")

    return svg_to_string(root)


def render_landscape_svg(out_path: Path) -> Path:
    """Write ``verification_landscape.svg`` to ``out_path``."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(build_landscape_svg(), encoding="utf-8")
    return out_path


# ---------------------------------------------------------------------------
# 2. Live s(CASP) Proof Tree Diagram
# ---------------------------------------------------------------------------

_TRUTH_STYLE: dict[str, dict[str, str]] = {
    "true": {
        "accent": "#059669",
        "fill": "#ECFDF5",
        "border": "#A7F3D0",
        "badge": "TRUE",
        "prefix": "",
    },
    "false": {
        "accent": "#DC2626",
        "fill": "#FEF2F2",
        "border": "#FECACA",
        "badge": "FALSE",
        "prefix": "-",
    },
    "unlikely": {
        "accent": "#D97706",
        "fill": "#FFFBEB",
        "border": "#FDE68A",
        "badge": "NOT",
        "prefix": "not ",
    },
    "possible": {
        "accent": "#4F46E5",
        "fill": "#EEF2FF",
        "border": "#C7D2FE",
        "badge": "POSS",
        "prefix": "not -",
    },
}


def _flatten_proof_forest(
    forest: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], int]:
    """Flatten an ``sscasp`` JSON tree list into drawable rows and count NMR checks."""
    rows: list[dict[str, Any]] = []
    nmr_checks = 0

    def walk(node_obj: dict[str, Any], depth: int, parent_idx: int | None) -> None:
        nonlocal nmr_checks
        node_info = node_obj.get("node", {})
        val = node_info.get("value", {})
        if val.get("type") == "atom" and val.get("value") == "$nmr":
            nmr_checks = max(1, len(node_obj.get("children", [])))
            return

        truth = str(node_info.get("truth", "true"))
        style = _TRUTH_STYLE.get(truth, _TRUTH_STYLE["true"])
        label = style["prefix"] + format_term(val)
        idx = len(rows)
        rows.append(
            {
                "idx": idx,
                "parent_idx": parent_idx,
                "depth": depth,
                "truth": truth,
                "label": label,
            }
        )
        for child in node_obj.get("children", []):
            walk(child, depth + 1, idx)

    for top in forest:
        walk(top, 0, None)

    return rows, nmr_checks


def _draw_proof_section(
    root: ET.Element,
    start_y: float,
    title: str,
    subtitle: str,
    answer: dict[str, Any] | None,
    empty_msg: str,
) -> float:
    """Draw one proof tree section and return the next available Y coordinate."""
    _rect(root, 20, start_y, 600, 44, fill="#1E293B", rx=8)
    _text(root, 34, start_y + 19, title, size=13.5, weight="700", fill="#FFFFFF")
    _text(root, 34, start_y + 36, subtitle, size=11.5, fill="#94A3B8", family=MONO_STACK)

    cur_y = start_y + 54
    if answer is None:
        _rect(root, 20, cur_y, 600, 42, fill="#FEF2F2", stroke="#FECACA", stroke_width=1.2, rx=8)
        _text(root, 36, cur_y + 26, empty_msg, size=12.5, weight="600", fill="#991B1B")
        return cur_y + 58

    rows, nmr_checks = _flatten_proof_forest(answer.get("tree", []))
    card_h = 32.0
    step_y = 40.0
    base_x = 24.0
    indent_x = 22.0

    # Pre-compute card coordinates
    coords: list[tuple[float, float, float]] = []
    for i, row in enumerate(rows):
        cx = base_x + min(row["depth"], 6) * indent_x
        cy = cur_y + i * step_y
        cw = 616.0 - cx
        coords.append((cx, cy, cw))

    # Draw orthogonal elbow connectors first
    for row in rows:
        p_idx = row["parent_idx"]
        if p_idx is None:
            continue
        px, py, _ = coords[p_idx]
        cx, cy, _ = coords[row["idx"]]
        trunk_x = px + 10.0
        start_conn_y = py + card_h
        mid_conn_y = cy + card_h / 2.0
        path_d = f"M {trunk_x:.1f} {start_conn_y:.1f} L {trunk_x:.1f} {mid_conn_y:.1f} L {cx:.1f} {mid_conn_y:.1f}"
        ET.SubElement(
            root,
            "path",
            {"d": path_d, "stroke": "#94A3B8", "stroke-width": "1.6", "fill": "none"},
        )

    # Draw proof node cards
    for row in rows:
        cx, cy, cw = coords[row["idx"]]
        style = _TRUTH_STYLE.get(row["truth"], _TRUTH_STYLE["true"])
        dasharray = "4,3" if row["truth"] == "unlikely" else None
        _rect(
            root,
            cx,
            cy,
            cw,
            card_h,
            fill=style["fill"],
            stroke=style["border"],
            stroke_width=1.4,
            rx=6,
            stroke_dasharray=dasharray,
        )
        _rect(root, cx, cy, 5, card_h, fill=style["accent"], rx=2)

        badge = style["badge"]
        badge_w = 48.0 if len(badge) <= 4 else 56.0
        _rect(root, cx + 11, cy + 6, badge_w, 20, fill=style["accent"], rx=4)
        _text(
            root,
            cx + 11 + badge_w / 2.0,
            cy + 20,
            badge,
            size=10.5,
            weight="700",
            fill="#FFFFFF",
            anchor="middle",
        )

        max_chars = max(24, int((cw - badge_w - 28) / 6.9))
        lbl = row["label"]
        if len(lbl) > max_chars:
            lbl = lbl[: max_chars - 3] + "..."
        _text(
            root,
            cx + 11 + badge_w + 10,
            cy + 20.5,
            lbl,
            size=12.0,
            weight="600",
            fill="#0F172A",
            family=MONO_STACK,
        )

    cur_y += len(rows) * step_y + 4
    if nmr_checks > 0:
        _rect(root, 24, cur_y, 592, 26, fill="#F0FDF4", stroke="#86EFAC", stroke_width=1.0, rx=6)
        nmr_note = (
            f"[NMR] Global consistency check ($nmr): verified ({nmr_checks} sub-checks)"
            if nmr_checks > 1
            else "[NMR] Global consistency check ($nmr): satisfied without contradiction"
        )
        _text(
            root,
            36,
            cur_y + 17,
            nmr_note,
            size=11.0,
            weight="600",
            fill="#166534",
        )
        cur_y += 34

    return cur_y + 10


def build_proof_tree_svg(
    approved_answer: dict[str, Any] | None,
    rejected_answer: dict[str, Any] | None = None,
    approved_query: str = "?- permit_approved(tower_b, 18, 2)",
    rejected_query: str = "?- -permit_approved(heritage_c, 10, 1)",
) -> str:
    """Build a vertical mobile-friendly SVG of live s(CASP) proof trees."""
    app_rows, app_nmr = _flatten_proof_forest(approved_answer.get("tree", [])) if approved_answer else ([], 0)
    app_h = 54 + (len(app_rows) * 40 + (38 if app_nmr > 0 else 4) if approved_answer else 58)

    rej_h = 0
    if rejected_answer is not None:
        rej_rows, rej_nmr = _flatten_proof_forest(rejected_answer.get("tree", []))
        rej_h = 54 + len(rej_rows) * 40 + (38 if rej_nmr > 0 else 4) + 14

    total_h = int(124 + app_h + rej_h + 44)
    root = _svg_root(640, total_h)
    _rect(root, 0, 0, 640, total_h, fill="#F8FAFC")

    # Header
    _rect(root, 0, 0, 640, 74, fill="#0F172A")
    _text(root, 24, 32, "s(CASP) Live Justification Proof Trees", size=19, weight="700", fill="#FFFFFF")
    _text(
        root,
        24,
        55,
        "Goal-directed proof trees parsed from swipl sscasp --tree --json",
        size=12.5,
        fill="#CBD5E1",
    )

    # Legend strip
    _rect(root, 20, 84, 600, 30, fill="#FFFFFF", stroke="#CBD5E1", stroke_width=1.0, rx=6)
    legend_items = [
        (32, "#059669", "TRUE: Fact/Rule Proved"),
        (216, "#D97706", "NOT: Default Negation (NAF)"),
        (422, "#DC2626", "FALSE: Classical Negation (-)"),
    ]
    for lx, lcolor, ltxt in legend_items:
        _rect(root, lx, 93, 12, 12, fill=lcolor, rx=3)
        _text(root, lx + 18, 103, ltxt, size=11.0, weight="600", fill="#334155")

    next_y = _draw_proof_section(
        root,
        124.0,
        "Case A: Permit Approval Proof",
        approved_query,
        approved_answer,
        "No approval model exists for the selected parameters.",
    )

    if rejected_answer is not None:
        next_y = _draw_proof_section(
            root,
            next_y,
            "Case B: Classical Rejection Proof (-permit_approved)",
            rejected_query,
            rejected_answer,
            "No classical rejection proof triggered for this case.",
        )

    _text(
        root,
        320,
        total_h - 14,
        "Source: swipl sscasp --tree --json (non-ground top-down justification)",
        size=11.0,
        fill="#64748B",
        anchor="middle",
    )
    return svg_to_string(root)


def render_proof_tree_svg(
    approved_answer: dict[str, Any] | None,
    rejected_answer: dict[str, Any] | None,
    out_path: Path,
    approved_query: str = "?- permit_approved(tower_b, 18, 2)",
    rejected_query: str = "?- -permit_approved(heritage_c, 10, 1)",
) -> Path:
    """Write ``proof_tree_live.svg`` to ``out_path``."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        build_proof_tree_svg(
            approved_answer,
            rejected_answer,
            approved_query=approved_query,
            rejected_query=rejected_query,
        ),
        encoding="utf-8",
    )
    return out_path


# ---------------------------------------------------------------------------
# 3. Continuous CLP(Q) Feasible Region Diagram
# ---------------------------------------------------------------------------

def build_feasible_region_svg(
    answers: list[dict[str, Any]],
    x_var: str = "H",
    y_var: str = "FAR",
    test_points: list[dict[str, Any]] | None = None,
) -> str:
    """Build a 2D compliance polyhedron SVG from symbolic ``sscasp`` CLP(Q) answers."""
    root = _svg_root(640, 800)
    _rect(root, 0, 0, 640, 800, fill="#F8FAFC")

    # Header
    _rect(root, 0, 0, 640, 72, fill="#0F172A")
    _text(root, 24, 31, "Continuous CLP(Q) Compliance Space", size=19, weight="700", fill="#FFFFFF")
    _text(
        root,
        24,
        54,
        "Exact rational half-planes extracted from symbolic s(CASP) answers",
        size=12.5,
        fill="#CBD5E1",
    )

    # Plot coordinate system: H in [0, 28], FAR in [0, 3.0]
    px0, py0, pw, ph = 78.0, 92.0, 522.0, 360.0
    h_max = 28.0
    far_max = 3.0

    def sx(h: float) -> float:
        return px0 + (h / h_max) * pw

    def sy(far: float) -> float:
        return py0 + ph - (far / far_max) * ph

    # Plot background (subtle violation tint)
    _rect(root, px0, py0, pw, ph, fill="#FFF1F2", stroke="#94A3B8", stroke_width=1.5)
    _text(
        root,
        px0 + pw - 10,
        py0 + 20,
        "Out of Code / Restricted",
        size=11.0,
        weight="700",
        fill="#BE123C",
        anchor="end",
    )

    # Grid lines and ticks
    for hv in range(0, 29, 4):
        gx = sx(float(hv))
        _line(root, gx, py0, gx, py0 + ph, stroke="#E2E8F0", stroke_width=1.0)
        _text(root, gx, py0 + ph + 18, str(hv), size=11.0, fill="#475569", anchor="middle")
    for step in range(0, 7):
        fv = step * 0.5
        gy = sy(fv)
        _line(root, px0, gy, px0 + pw, gy, stroke="#E2E8F0", stroke_width=1.0)
        _text(root, px0 - 10, gy + 4, f"{fv:.1f}", size=11.0, fill="#475569", anchor="end")

    _text(
        root,
        px0 + pw / 2.0,
        py0 + ph + 40,
        "Building Height H (m)",
        size=12.5,
        weight="700",
        fill="#0F172A",
        anchor="middle",
    )
    ty_mid = py0 + ph / 2.0
    rot_txt = ET.SubElement(
        root,
        "text",
        {
            "x": "24.0",
            "y": f"{ty_mid:.1f}",
            "font-size": "12.5",
            "font-weight": "700",
            "fill": "#0F172A",
            "text-anchor": "middle",
            "transform": f"rotate(-90 24.0 {ty_mid:.1f})",
        },
    )
    rot_txt.text = "Floor Area Ratio (FAR)"

    tier_styles = [
        {"name": "Tier 1: Standard", "fill": "#10B981", "stroke": "#047857"},
        {"name": "Tier 2: High-Rise", "fill": "#3B82F6", "stroke": "#1D4ED8"},
    ]

    extracted_summaries: list[tuple[str, list[str], str]] = []
    for idx, ans in enumerate(answers[:2]):
        hps, desc = extract_halfplanes(ans, x_var, y_var)
        poly = clip_polygon_halfplanes((0.0, h_max, 0.0, far_max), hps)
        st = tier_styles[idx % len(tier_styles)]
        extracted_summaries.append((st["name"], desc, st["stroke"]))

        if len(poly) >= 3:
            pts_str = " ".join(f"{sx(px):.1f},{sy(py):.1f}" for px, py in poly)
            ET.SubElement(
                root,
                "polygon",
                {
                    "points": pts_str,
                    "fill": st["fill"],
                    "fill-opacity": "0.26",
                    "stroke": st["stroke"],
                    "stroke-width": "2.2",
                },
            )
            cx = sum(p[0] for p in poly) / len(poly)
            cy = sum(p[1] for p in poly) / len(poly)
            short_lbl = "Standard" if idx == 0 else "High-Rise"
            _text(
                root,
                sx(cx),
                sy(cy) + 4,
                short_lbl,
                size=12.5,
                weight="700",
                fill=st["stroke"],
                anchor="middle",
            )

    # Boundary lines: H + 8*FAR = 36 (from (12, 3.0) to (28, 1.0)) and Max H = 24
    _line(
        root,
        sx(12.0),
        sy(3.0),
        sx(28.0),
        sy(1.0),
        stroke="#DC2626",
        stroke_width=2.0,
        dasharray="6,4",
    )
    _line(root, sx(14.0), sy(2.75), sx(12.2), sy(2.85), stroke="#DC2626", stroke_width=1.2)
    _text(
        root,
        sx(11.9),
        sy(2.82),
        "Envelope: H + 8*FAR = 36",
        size=11.0,
        weight="700",
        fill="#B91C1C",
        anchor="end",
    )

    _line(
        root,
        sx(24.0),
        py0,
        sx(24.0),
        py0 + ph,
        stroke="#DC2626",
        stroke_width=1.8,
        dasharray="5,4",
    )
    _text(
        root,
        sx(24.3),
        sy(0.28),
        "Max H=24m",
        size=10.5,
        weight="700",
        fill="#B91C1C",
    )

    # Highlight exact rational corner vertices if High-Rise tier is present
    if len(answers) >= 2:
        corners = [
            (12.0, 1.5, "(12, 1.5)", -8.0, 14.0, "end"),
            (16.0, 2.5, "(16, 2.5)", -6.0, -8.0, "end"),
            (24.0, 1.5, "(24, 1.5)", 6.0, -6.0, "start"),
        ]
        for ch, cfar, clbl, dx, dy, anc in corners:
            ET.SubElement(
                root,
                "circle",
                {"cx": f"{sx(ch):.1f}", "cy": f"{sy(cfar):.1f}", "r": "3.5", "fill": "#1E293B"},
            )
            _text(
                root,
                sx(ch) + dx,
                sy(cfar) + dy,
                clbl,
                size=10.0,
                weight="600",
                fill="#1E293B",
                anchor=anc,
                family=MONO_STACK,
            )

    # Plot test points
    for tp in test_points or []:
        th = float(tp["h"])
        tfar = float(tp["far"])
        px = sx(max(0.0, min(h_max, th)))
        py = sy(max(0.0, min(far_max, tfar)))
        ok = bool(tp.get("approved", False))
        lbl = str(tp.get("label", ""))
        dx = float(tp.get("dx", 8.0))
        dy = float(tp.get("dy", -10.0))
        anchor = str(tp.get("anchor", "start"))

        if ok:
            ET.SubElement(
                root,
                "circle",
                {
                    "cx": f"{px:.1f}",
                    "cy": f"{py:.1f}",
                    "r": "6.0",
                    "fill": "#059669",
                    "stroke": "#FFFFFF",
                    "stroke-width": "2.0",
                },
            )
            tag_bg, tag_fg, tag_bd = "#ECFDF5", "#065F46", "#059669"
        else:
            _line(root, px - 5.5, py - 5.5, px + 5.5, py + 5.5, stroke="#DC2626", stroke_width=2.6)
            _line(root, px - 5.5, py + 5.5, px + 5.5, py - 5.5, stroke="#DC2626", stroke_width=2.6)
            tag_bg, tag_fg, tag_bd = "#FEF2F2", "#991B1B", "#DC2626"

        _text(
            root,
            px + dx,
            py + dy,
            lbl,
            size=10.5,
            weight="700",
            fill=tag_fg,
            anchor=anchor,
        )
        _ = (tag_bg, tag_bd)

    # Bottom Card: Extracted Symbolic Constraints
    _rect(root, 20, 514, 600, 268, fill="#FFFFFF", stroke="#CBD5E1", stroke_width=1.5, rx=10)
    _text(
        root,
        36,
        540,
        "Symbolic Constraints Extracted from swipl sscasp JSON",
        size=14,
        weight="700",
        fill="#0F172A",
    )

    if not extracted_summaries:
        _rect(root, 36, 558, 568, 52, fill="#FEF2F2", stroke="#FECACA", stroke_width=1.2, rx=8)
        _text(
            root,
            50,
            588,
            "No feasible region: parcel is blocked or missing required safety predicates.",
            size=12.0,
            weight="600",
            fill="#991B1B",
        )
    else:
        for idx, (t_name, desc_list, t_color) in enumerate(extracted_summaries):
            box_y = 554 + idx * 92
            _rect(root, 36, box_y, 568, 80, fill="#F8FAFC", stroke=t_color, stroke_width=1.4, rx=8)
            _rect(root, 36, box_y, 6, 80, fill=t_color, rx=2)
            _text(root, 52, box_y + 21, t_name, size=12.5, weight="700", fill=t_color)
            line1 = " ,  ".join(desc_list[:3]) if desc_list else "unconstrained"
            line2 = " ,  ".join(desc_list[3:]) if len(desc_list) > 3 else ""
            _text(root, 52, box_y + 43, line1, size=11.5, fill="#0F172A", family=MONO_STACK)
            if line2:
                _text(root, 52, box_y + 63, line2, size=11.5, fill="#0F172A", family=MONO_STACK)

    # Bottom Legend Strip
    ET.SubElement(root, "circle", {"cx": "46", "cy": "756", "r": "5.5", "fill": "#059669"})
    _text(root, 58, 760, "Approved Case", size=11.5, weight="600", fill="#065F46")
    _line(root, 185, 751, 195, 761, stroke="#DC2626", stroke_width=2.4)
    _line(root, 185, 761, 195, 751, stroke="#DC2626", stroke_width=2.4)
    _text(root, 203, 760, "Classical Rejection (-permit_approved)", size=11.5, weight="600", fill="#991B1B")

    return svg_to_string(root)


def render_feasible_region_svg(
    answers: list[dict[str, Any]],
    x_var: str,
    y_var: str,
    test_points: list[dict[str, Any]],
    out_path: Path,
) -> Path:
    """Write ``feasible_region_live.svg`` to ``out_path``."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        build_feasible_region_svg(answers, x_var=x_var, y_var=y_var, test_points=test_points),
        encoding="utf-8",
    )
    return out_path


# ---------------------------------------------------------------------------
# 4. Live CLP(B) Binary Decision Diagram (BDD)
# ---------------------------------------------------------------------------

def build_bdd_svg(bdd_data: dict[str, Any]) -> str:
    """Build a layered top-down SVG of a SWI-Prolog ``library(clpb)`` BDD."""
    root = _svg_root(640, 700)
    _rect(root, 0, 0, 640, 700, fill="#F8FAFC")

    # Header
    _rect(root, 0, 0, 640, 80, fill="#0F172A")
    _text(root, 24, 32, "CLP(B) Reduced Binary Decision Diagram", size=19, weight="700", fill="#FFFFFF")
    formula = str(bdd_data.get("formula", ""))
    _text(root, 24, 56, f"Policy: {formula}", size=12.0, fill="#CBD5E1", family=MONO_STACK)

    nodes = bdd_data.get("nodes", [])
    variables = bdd_data.get("variables", [])
    n_vars = max(1, len(variables))

    # Group nodes by var_index to compute coordinates
    by_level: dict[int, list[dict[str, Any]]] = {}
    for nd in nodes:
        by_level.setdefault(int(nd["var_index"]), []).append(nd)

    # Curated stagger for clean non-crossing 4-layer single-node layout, fallback otherwise
    curated_x = {0: 320.0, 1: 455.0, 2: 245.0, 3: 245.0}
    use_curated = n_vars == 4 and all(len(v) == 1 for v in by_level.values())

    top_y = 132.0
    term_y = 524.0
    layer_step = (term_y - top_y) / float(n_vars)

    positions: dict[int | bool, tuple[float, float]] = {}
    for lvl, lvl_nodes in by_level.items():
        ly = top_y + lvl * layer_step
        if use_curated and lvl in curated_x:
            positions[int(lvl_nodes[0]["id"])] = (curated_x[lvl], ly)
        else:
            count = len(lvl_nodes)
            span = 420.0
            for j, nd in enumerate(lvl_nodes):
                lx = 320.0 if count == 1 else (110.0 + (j / float(count - 1)) * span)
                positions[int(nd["id"])] = (lx, ly)

    positions[False] = (120.0, term_y)
    positions[True] = (490.0, term_y)

    # Draw edges before nodes
    node_half_h = 22.0
    for nd in nodes:
        src_id = int(nd["id"])
        x1, y1 = positions[src_id]
        src_lvl = int(nd["var_index"])
        for branch_key, label_txt, color, dash, marker in (
            ("high", "1", "#059669", None, "url(#arrow-green)"),
            ("low", "0", "#DC2626", "6,4", "url(#arrow-red)"),
        ):
            target = nd[branch_key]
            t_key: int | bool = target if isinstance(target, bool) else int(target)
            x2, y2 = positions[t_key]

            start_x = x1 + (18.0 if branch_key == "high" else -18.0)
            start_y = y1 + node_half_h
            end_x = x2
            end_y = y2 - node_half_h - 3.0

            # Route skipped-layer false edges cleanly around intermediate nodes
            if branch_key == "low" and t_key is False and src_lvl < n_vars - 1:
                cx1 = start_x - 95.0
                cy1 = start_y + (end_y - start_y) * 0.28
                cx2 = end_x - 25.0
                cy2 = start_y + (end_y - start_y) * 0.72
            else:
                ctrl_dx = 26.0 if branch_key == "high" else -26.0
                cx1 = start_x + ctrl_dx * 0.4
                cy1 = start_y + (end_y - start_y) * 0.35
                cx2 = end_x
                cy2 = start_y + (end_y - start_y) * 0.72
            path_d = (
                f"M {start_x:.1f} {start_y:.1f} "
                f"C {cx1:.1f} {cy1:.1f}, {cx2:.1f} {cy2:.1f}, {end_x:.1f} {end_y:.1f}"
            )
            attrs: dict[str, str] = {
                "d": path_d,
                "stroke": color,
                "stroke-width": "2.2",
                "fill": "none",
                "marker-end": marker,
            }
            if dash is not None:
                attrs["stroke-dasharray"] = dash
            ET.SubElement(root, "path", attrs)

            # Badge at t=0.45 on cubic Bezier
            t = 0.45
            mt = 1.0 - t
            bx = (
                mt**3 * start_x
                + 3 * mt**2 * t * cx1
                + 3 * mt * t**2 * cx2
                + t**3 * end_x
            )
            by = (
                mt**3 * start_y
                + 3 * mt**2 * t * cy1
                + 3 * mt * t**2 * cy2
                + t**3 * end_y
            )
            _rect(root, bx - 10, by - 10, 20, 20, fill="#FFFFFF", stroke=color, stroke_width=1.4, rx=10)
            _text(root, bx, by + 4, label_txt, size=11.0, weight="700", fill=color, anchor="middle")

    # Draw variable decision nodes
    for nd in nodes:
        nid = int(nd["id"])
        nx, ny = positions[nid]
        vname = str(nd["var_name"])
        vidx = int(nd["var_index"])
        is_root = nid == bdd_data.get("root")
        border_c = "#2563EB" if is_root else "#1E293B"
        fill_c = "#EFF6FF" if is_root else "#FFFFFF"
        _rect(root, nx - 72, ny - node_half_h, 144, 44, fill=fill_c, stroke=border_c, stroke_width=2.0, rx=10)
        _text(root, nx, ny - 2, vname, size=13.5, weight="700", fill="#0F172A", anchor="middle")
        sub_lbl = f"x{vidx} (root)" if is_root else f"x{vidx}"
        _text(root, nx, ny + 14, sub_lbl, size=10.0, fill="#64748B", anchor="middle", family=MONO_STACK)

    # Draw terminal nodes
    for term_val, title_t, bg_c, bd_c, fg_c in (
        (False, "0 (DENY)", "#FEF2F2", "#DC2626", "#991B1B"),
        (True, "1 (ALLOW)", "#ECFDF5", "#059669", "#065F46"),
    ):
        tx, ty = positions[term_val]
        _rect(root, tx - 62, ty - node_half_h, 124, 44, fill=bg_c, stroke=bd_c, stroke_width=2.2, rx=8)
        _text(root, tx, ty + 5, title_t, size=13.5, weight="700", fill=fg_c, anchor="middle")

    # Footer Summary Card
    sat_cnt = int(bdd_data.get("sat_count", 0))
    tot_cnt = int(bdd_data.get("total_assignments", 16))
    pct = (100.0 * sat_cnt / tot_cnt) if tot_cnt else 0.0

    _rect(root, 20, 588, 600, 92, fill="#FFFFFF", stroke="#CBD5E1", stroke_width=1.5, rx=10)
    _line(root, 40, 616, 76, 616, stroke="#059669", stroke_width=2.4, marker_end="url(#arrow-green)")
    _text(root, 86, 620, "Solid Green (1) = Variable True", size=12.0, weight="600", fill="#065F46")
    _line(root, 326, 616, 362, 616, stroke="#DC2626", stroke_width=2.4, dasharray="6,4", marker_end="url(#arrow-red)")
    _text(root, 372, 620, "Dashed Red (0) = Variable False", size=12.0, weight="600", fill="#991B1B")

    _rect(root, 36, 636, 568, 30, fill="#F1F5F9", rx=6)
    _text(
        root,
        320,
        655,
        f"clpb:sat_count/2 -> {sat_cnt} / {tot_cnt} truth assignments satisfy policy ({pct:.1f}%)",
        size=12.0,
        weight="700",
        fill="#0F172A",
        anchor="middle",
        family=MONO_STACK,
    )
    return svg_to_string(root)


def render_bdd_svg(bdd_data: dict[str, Any], out_path: Path) -> Path:
    """Write ``rule_bdd_live.svg`` to ``out_path``."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(build_bdd_svg(bdd_data), encoding="utf-8")
    return out_path
