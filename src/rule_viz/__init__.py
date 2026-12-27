"""Visualization and execution helpers for s(CASP) and CLP(B) verification."""

from .diagrams import (
    render_bdd_svg,
    render_feasible_region_svg,
    render_landscape_svg,
    render_proof_tree_svg,
)
from .runner import (
    clip_polygon_halfplanes,
    eval_affine_expr,
    export_sscasp_html,
    extract_halfplanes,
    format_term,
    run_clpb_bdd_json,
    run_sscasp_inline,
    run_sscasp_json,
)

__all__ = [
    "clip_polygon_halfplanes",
    "eval_affine_expr",
    "export_sscasp_html",
    "extract_halfplanes",
    "format_term",
    "render_bdd_svg",
    "render_feasible_region_svg",
    "render_landscape_svg",
    "render_proof_tree_svg",
    "run_clpb_bdd_json",
    "run_sscasp_inline",
    "run_sscasp_json",
]
