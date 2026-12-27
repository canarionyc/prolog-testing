"""Automated tests for s(CASP) queries, CLP(B) BDD export, SVG visuals, and HTML output."""

from __future__ import annotations

import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from rule_viz.runner import (  # noqa: E402
    clip_polygon_halfplanes,
    extract_halfplanes,
    run_clpb_bdd_json,
    run_sscasp_json,
)

PERMIT_PL = ROOT / "examples" / "permit_rules.pl"
BDD_PL = ROOT / "examples" / "clpb_bdd_export.pl"
IMG_DIR = ROOT / "img"
OUTPUT_DIR = ROOT / "output"


def _collect_tree_entries(nodes: list[dict]) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for item in nodes:
        node = item.get("node", {})
        val = node.get("value", {})
        functor = val.get("functor") or val.get("value") or ""
        found.append((str(node.get("truth", "")), str(functor)))
        found.extend(_collect_tree_entries(item.get("children", [])))
    return found


def test_permit_approved_tower_b_with_and_without_nmr() -> None:
    """Concrete high-rise approval succeeds under both --no-nmr and full NMR check."""
    for no_nmr in (True, False):
        res = run_sscasp_json(
            PERMIT_PL,
            query="permit_approved(tower_b, 18, 2)",
            limit=1,
            no_nmr=no_nmr,
        )
        assert len(res["answers"]) == 1
        entries = _collect_tree_entries(res["answers"][0]["tree"])
        assert ("true", "high_rise_tier") in entries
        assert ("unlikely", "blocked") in entries


def test_permit_classical_negation_heritage_c() -> None:
    """Classical rejection -permit_approved succeeds when heritage zone lacks waiver."""
    res = run_sscasp_json(
        PERMIT_PL,
        query="-permit_approved(heritage_c, 10, 1)",
        limit=1,
        no_nmr=True,
    )
    assert len(res["answers"]) == 1
    entries = _collect_tree_entries(res["answers"][0]["tree"])
    assert ("false", "permit_approved") in entries
    assert ("true", "heritage_zone") in entries
    assert ("unlikely", "heritage_waiver") in entries


def test_symbolic_clpq_polygons_exact_vertices() -> None:
    """Symbolic query returns 2 compliance tiers with expected clipped corner vertices."""
    res = run_sscasp_json(
        PERMIT_PL,
        query="permit_approved(tower_b, H, FAR)",
        limit=0,
        no_nmr=True,
    )
    assert len(res["answers"]) == 2

    bbox = (0.0, 28.0, 0.0, 3.0)
    hps0, _ = extract_halfplanes(res["answers"][0], "H", "FAR")
    poly0 = clip_polygon_halfplanes(bbox, hps0)
    assert any(abs(x - 12.0) < 1e-6 and abs(y - 1.5) < 1e-6 for x, y in poly0)

    hps1, _ = extract_halfplanes(res["answers"][1], "H", "FAR")
    poly1 = clip_polygon_halfplanes(bbox, hps1)
    assert any(abs(x - 16.0) < 1e-6 and abs(y - 2.5) < 1e-6 for x, y in poly1)
    assert any(abs(x - 24.0) < 1e-6 and abs(y - 1.5) < 1e-6 for x, y in poly1)


def test_clpb_bdd_json_export() -> None:
    """Local CLP(B) BDD export returns exact sat_count=7 and 4 reduced DAG nodes."""
    data = run_clpb_bdd_json(BDD_PL)
    assert data["sat_count"] == 7
    assert data["total_assignments"] == 16
    assert len(data["nodes"]) == 4
    assert data["variables"] == ["ZoningOK", "Blocked", "Waiver", "FireSafe"]


def test_generated_svgs_valid_ascii_and_no_pngs() -> None:
    """All 4 generated SVGs parse cleanly, use width 640, are pure ASCII, and emit no PNGs."""
    expected_svgs = [
        "verification_landscape.svg",
        "proof_tree_live.svg",
        "feasible_region_live.svg",
        "rule_bdd_live.svg",
    ]
    for name in expected_svgs:
        svg_path = IMG_DIR / name
        assert svg_path.exists(), f"Missing {svg_path}"
        content = svg_path.read_text(encoding="utf-8")
        assert content.isascii(), f"Non-ASCII content found in {name}"
        root = ET.fromstring(content)
        assert root.tag.endswith("svg")
        viewbox = root.attrib.get("viewBox", "")
        assert viewbox.startswith("0 0 640 "), f"Unexpected viewBox in {name}: {viewbox}"
        assert len(list(root)) > 5

    assert not list(IMG_DIR.glob("*.png"))
    assert not list(OUTPUT_DIR.glob("*.png"))


def test_interactive_html_proof_exists() -> None:
    """Native swipl sscasp HTML output exists with collapsible proof tree markup."""
    html_path = OUTPUT_DIR / "permit_proof.html"
    assert html_path.exists()
    html_text = html_path.read_text(encoding="utf-8")
    assert "scasp-justification" in html_text
    assert "collapse-toggler" in html_text
