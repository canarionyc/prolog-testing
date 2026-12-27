import marimo

__generated_with = "0.23.14"
app = marimo.App(width="medium")


@app.cell
def _():
    import sys
    from pathlib import Path
    import marimo as mo

    repo_root = Path(__file__).resolve().parent.parent
    src_dir = repo_root / "src"
    if str(src_dir) not in sys.path:
        sys.path.insert(0, str(src_dir))

    from rule_viz.diagrams import (
        build_bdd_svg,
        build_feasible_region_svg,
        build_proof_tree_svg,
    )
    from rule_viz.runner import run_clpb_bdd_json, run_sscasp_inline

    return (
        Path,
        build_bdd_svg,
        build_feasible_region_svg,
        build_proof_tree_svg,
        mo,
        repo_root,
        run_clpb_bdd_json,
        run_sscasp_inline,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
        # Automatic Rule Verification Visualizer (s(CASP) + CLP)

        Explore how **SWI-Prolog s(CASP) / ssCASP** and **CLP(B)** verify compliance rules
        in real time: adjust geometry and parcel exceptions below to inspect live proof
        trees, continuous CLP(Q) compliance polyhedra, and Boolean BDD policy graphs.
        """
    )
    return


@app.cell
def _(mo):
    height_slider = mo.ui.slider(
        start=1.0, stop=28.0, step=0.5, value=18.0, label="Height H (m)"
    )
    far_slider = mo.ui.slider(
        start=0.2, stop=3.0, step=0.1, value=2.0, label="Floor Area Ratio (FAR)"
    )
    chk_sprinkler = mo.ui.checkbox(value=True, label="sprinkler_system")
    chk_fire = mo.ui.checkbox(value=True, label="fire_access")
    chk_heritage = mo.ui.checkbox(value=False, label="heritage_zone")
    chk_waiver = mo.ui.checkbox(value=False, label="heritage_waiver")
    chk_defect = mo.ui.checkbox(value=False, label="structural_defect")

    controls_panel = mo.vstack(
        [
            mo.hstack([height_slider, far_slider], justify="start", gap=2),
            mo.hstack(
                [chk_sprinkler, chk_fire, chk_heritage, chk_waiver, chk_defect],
                justify="start",
                gap=1,
            ),
        ]
    )
    controls_panel
    return (
        chk_defect,
        chk_fire,
        chk_heritage,
        chk_sprinkler,
        chk_waiver,
        far_slider,
        height_slider,
    )


@app.cell
def _(
    chk_defect,
    chk_fire,
    chk_heritage,
    chk_sprinkler,
    chk_waiver,
    far_slider,
    height_slider,
    repo_root,
    run_clpb_bdd_json,
    run_sscasp_inline,
):
    facts = ["parcel(custom_lot)."]
    if chk_sprinkler.value:
        facts.append("sprinkler_system(custom_lot).")
    if chk_fire.value:
        facts.append("fire_access(custom_lot).")
    if chk_heritage.value:
        facts.append("heritage_zone(custom_lot).")
    if chk_waiver.value:
        facts.append("heritage_waiver(custom_lot).")
    if chk_defect.value:
        facts.append("structural_defect(custom_lot).")

    rules_body = """
envelope_ok(H, FAR) :-
    H #> 0,
    FAR #> 0,
    H + 8*FAR #=< 36.

standard_tier(H, FAR) :-
    H #> 0,
    H #=< 12,
    FAR #> 0,
    FAR #=< 3/2.

high_rise_tier(P, H, FAR) :-
    H #> 12,
    H #=< 24,
    FAR #> 0,
    FAR #=< 5/2,
    sprinkler_system(P),
    fire_access(P).

zoning_ok(P, H, FAR) :-
    parcel(P),
    standard_tier(H, FAR),
    envelope_ok(H, FAR).

zoning_ok(P, H, FAR) :-
    parcel(P),
    high_rise_tier(P, H, FAR),
    envelope_ok(H, FAR).

blocked(P) :-
    heritage_zone(P),
    not heritage_waiver(P).

blocked(P) :-
    structural_defect(P).

permit_approved(P, H, FAR) :-
    zoning_ok(P, H, FAR),
    not blocked(P).

-permit_approved(P, H, FAR) :-
    parcel(P),
    blocked(P),
    H #> 0,
    FAR #> 0.

-permit_approved(P, H, FAR) :-
    parcel(P),
    H #> 24,
    FAR #> 0.

-permit_approved(P, H, FAR) :-
    parcel(P),
    H #> 0,
    FAR #> 0,
    H + 8*FAR #> 36.
"""
    program_text = "\n".join(facts) + "\n" + rules_body
    h_val = float(height_slider.value)
    far_val = float(far_slider.value)

    point_app_q = f"permit_approved(custom_lot, {h_val:.1f}, {far_val:.1f})"
    point_rej_q = f"-permit_approved(custom_lot, {h_val:.1f}, {far_val:.1f})"

    app_json = run_sscasp_inline(program_text, query=point_app_q, limit=1, no_nmr=True)
    rej_json = run_sscasp_inline(program_text, query=point_rej_q, limit=1, no_nmr=True)
    sym_json = run_sscasp_inline(
        program_text, query="permit_approved(custom_lot, H, FAR)", limit=0, no_nmr=True
    )
    bdd_json = run_clpb_bdd_json(repo_root / "examples" / "clpb_bdd_export.pl")

    return (
        app_json,
        bdd_json,
        far_val,
        h_val,
        point_app_q,
        point_rej_q,
        rej_json,
        sym_json,
    )


@app.cell
def _(
    app_json,
    bdd_json,
    build_bdd_svg,
    build_feasible_region_svg,
    build_proof_tree_svg,
    far_val,
    h_val,
    mo,
    point_app_q,
    point_rej_q,
    rej_json,
    sym_json,
):
    app_ans = app_json["answers"][0] if app_json["answers"] else None
    rej_ans = rej_json["answers"][0] if rej_json["answers"] else None

    if app_ans is not None:
        status_banner = mo.callout(
            mo.md(f"**APPROVED**: `{point_app_q}` proved."),
            kind="success",
        )
    elif rej_ans is not None:
        status_banner = mo.callout(
            mo.md(f"**REJECTED (Classical Negation)**: `{point_rej_q}` proved."),
            kind="danger",
        )
    else:
        status_banner = mo.callout(
            mo.md(
                f"**NOT APPROVED**: `{point_app_q}` has no model "
                "(e.g., high-rise tier missing sprinklers or fire access)."
            ),
            kind="warn",
        )

    proof_svg = build_proof_tree_svg(
        app_ans,
        rej_ans,
        approved_query=f"?- {point_app_q}",
        rejected_query=f"?- {point_rej_q}",
    )

    live_points = [
        {
            "h": h_val,
            "far": far_val,
            "approved": app_ans is not None,
            "label": f"custom_lot ({h_val:.1f}, {far_val:.1f})",
            "dx": 0.0,
            "dy": -12.0 if far_val < 2.6 else 18.0,
            "anchor": "middle",
        }
    ]
    region_svg = build_feasible_region_svg(
        sym_json["answers"],
        x_var="H",
        y_var="FAR",
        test_points=live_points,
    )
    bdd_svg = build_bdd_svg(bdd_json)

    tabs = mo.ui.tabs(
        {
            "Proof Tree": mo.Html(proof_svg),
            "Feasible Region": mo.Html(region_svg),
            "CLP(B) BDD": mo.Html(bdd_svg),
            "Raw s(CASP) JSON": mo.json(
                {
                    "approval_query": app_json,
                    "rejection_query": rej_json,
                    "symbolic_regions": sym_json,
                }
            ),
        }
    )

    mo.vstack([status_banner, tabs])
    return


if __name__ == "__main__":
    app.run()
