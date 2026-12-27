"""Generate all live SVG diagrams and HTML proof trees for the rule verification tutorial."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from rule_viz import (  # noqa: E402
    export_sscasp_html,
    render_bdd_svg,
    render_feasible_region_svg,
    render_landscape_svg,
    render_proof_tree_svg,
    run_clpb_bdd_json,
    run_sscasp_json,
)


def main() -> None:
    """Execute live Prolog/s(CASP) queries and generate tutorial visuals."""
    permit_pl = ROOT / "examples" / "permit_rules.pl"
    bdd_pl = ROOT / "examples" / "clpb_bdd_export.pl"
    img_dir = ROOT / "img"
    out_dir = ROOT / "output"

    # 1. Architecture / Landscape diagram
    landscape_svg = render_landscape_svg(img_dir / "verification_landscape.svg")
    print(f"Generated: {landscape_svg}")

    # 2. Live s(CASP) justification trees (Approval + Classical Negation)
    approved_res = run_sscasp_json(
        permit_pl, query="permit_approved(tower_b, 18, 2)", limit=1, no_nmr=False
    )
    rejected_res = run_sscasp_json(
        permit_pl, query="-permit_approved(heritage_c, 10, 1)", limit=1, no_nmr=True
    )
    approved_ans = approved_res["answers"][0] if approved_res["answers"] else None
    rejected_ans = rejected_res["answers"][0] if rejected_res["answers"] else None
    proof_svg = render_proof_tree_svg(
        approved_ans,
        rejected_ans,
        img_dir / "proof_tree_live.svg",
    )
    print(f"Generated: {proof_svg}")

    # 3. Continuous CLP(Q) compliance polyhedra
    symbolic_res = run_sscasp_json(
        permit_pl, query="permit_approved(tower_b, H, FAR)", limit=0, no_nmr=True
    )
    test_points = [
        {
            "h": 10.0,
            "far": 1.2,
            "approved": True,
            "label": "lot_a (10, 1.2)",
            "dx": -8.0,
            "dy": 18.0,
            "anchor": "middle",
        },
        {
            "h": 18.0,
            "far": 2.0,
            "approved": True,
            "label": "tower_b (18, 2.0)",
            "dx": 0.0,
            "dy": 18.0,
            "anchor": "middle",
        },
        {
            "h": 22.0,
            "far": 2.2,
            "approved": False,
            "label": "over_env (22, 2.2)",
            "dx": 0.0,
            "dy": -12.0,
            "anchor": "middle",
        },
    ]
    region_svg = render_feasible_region_svg(
        symbolic_res["answers"],
        x_var="H",
        y_var="FAR",
        test_points=test_points,
        out_path=img_dir / "feasible_region_live.svg",
    )
    print(f"Generated: {region_svg}")

    # 4. Local CLP(B) Binary Decision Diagram
    bdd_data = run_clpb_bdd_json(bdd_pl)
    bdd_svg = render_bdd_svg(bdd_data, img_dir / "rule_bdd_live.svg")
    print(f"Generated: {bdd_svg}")

    # 5. Native SWISH-style collapsible HTML proof tree
    html_out = export_sscasp_html(
        permit_pl,
        out_dir / "permit_proof.html",
        query="permit_approved(tower_b, 18, 2)",
        limit=1,
        no_nmr=False,
    )
    print(f"Generated: {html_out}")


if __name__ == "__main__":
    main()
