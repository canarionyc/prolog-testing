"""Subprocess wrappers and CLP(Q) constraint parsers for SWI-Prolog s(CASP) and CLP(B)."""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any


def _run_cmd(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    """Execute a subprocess and capture UTF-8 text output."""
    return subprocess.run(
        args,
        cwd=str(cwd) if cwd is not None else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def run_sscasp_json(
    pl_path: Path,
    query: str | None = None,
    limit: int = 0,
    no_nmr: bool = True,
) -> dict[str, Any]:
    """Run ``swipl sscasp`` on a file and return the parsed JSON dictionary."""
    cmd: list[str] = ["swipl", "sscasp", "-s", str(limit), "--tree"]
    if no_nmr:
        cmd.append("--no-nmr")
    if query is not None:
        cmd.append(f"--query={query}")
    cmd.extend(["--json=-", str(pl_path)])

    proc = _run_cmd(cmd)
    stdout = proc.stdout.strip()
    if stdout:
        try:
            data = json.loads(stdout)
            if isinstance(data, dict) and "answers" in data:
                return data
        except json.JSONDecodeError:
            pass

    raise RuntimeError(
        f"swipl sscasp failed (exit={proc.returncode}): {proc.stderr.strip() or stdout}"
    )


def run_sscasp_inline(
    program_text: str,
    query: str,
    limit: int = 0,
    no_nmr: bool = True,
) -> dict[str, Any]:
    """Write inline s(CASP) rules to a temporary file and solve via ``swipl sscasp``."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir) / "inline_rules.pl"
        tmp_path.write_text(program_text, encoding="utf-8")
        return run_sscasp_json(tmp_path, query=query, limit=limit, no_nmr=no_nmr)


def export_sscasp_html(
    pl_path: Path,
    out_html: Path,
    query: str | None = None,
    limit: int = 0,
    no_nmr: bool = False,
) -> Path:
    """Export an interactive collapsible HTML justification file from ``swipl sscasp``."""
    out_html.parent.mkdir(parents=True, exist_ok=True)
    cmd: list[str] = ["swipl", "sscasp", "-s", str(limit), "--tree", "--human"]
    if no_nmr:
        cmd.append("--no-nmr")
    if query is not None:
        cmd.append(f"--query={query}")
    cmd.extend([f"--html={out_html}", str(pl_path)])

    proc = _run_cmd(cmd)
    if proc.returncode not in (0, 1) or not out_html.exists():
        raise RuntimeError(
            f"swipl sscasp HTML export failed (exit={proc.returncode}): {proc.stderr.strip()}"
        )
    return out_html


def run_clpb_bdd_json(pl_path: Path) -> dict[str, Any]:
    """Run ``export_default_bdd`` in SWI-Prolog and parse the returned BDD JSON."""
    cmd = ["swipl", "-q", "-l", str(pl_path), "-g", "export_default_bdd", "-t", "halt"]
    proc = _run_cmd(cmd)
    if proc.returncode != 0:
        raise RuntimeError(
            f"swipl clpb BDD export failed (exit={proc.returncode}): {proc.stderr.strip()}"
        )
    return json.loads(proc.stdout)


def format_term(term: Any, var_map: dict[str, str] | None = None) -> str:
    """Format an ``sscasp`` JSON term into a concise pure-ASCII string."""
    if isinstance(term, list):
        return "[" + ", ".join(format_term(item, var_map) for item in term) + "]"
    if not isinstance(term, dict):
        return str(term)

    t_type = term.get("type")
    if t_type == "atom":
        return str(term.get("value", ""))
    if t_type == "number":
        return str(term.get("value", ""))
    if t_type == "rational":
        return f"{term.get('numerator')}/{term.get('denominator')}"
    if t_type == "var":
        name = str(term.get("name", "_"))
        return var_map.get(name, name) if var_map else name
    if t_type == "string":
        return f'"{term.get("value", "")}"'
    if t_type == "compound":
        functor = str(term.get("functor", ""))
        args = term.get("args", [])
        if functor in {"+", "-", "*", "/", "=<", ">=", "<", ">", "=", "\\="} and len(args) == 2:
            left = format_term(args[0], var_map)
            right = format_term(args[1], var_map)
            if functor == "*":
                return f"{left}*{right}"
            return f"{left} {functor} {right}"
        if functor == "-" and len(args) == 1:
            return f"-{format_term(args[0], var_map)}"
        arg_str = ", ".join(format_term(a, var_map) for a in args)
        return f"{functor}({arg_str})"

    return str(term)


def eval_affine_expr(
    term: dict[str, Any],
    x_sym: str,
    y_sym: str,
) -> tuple[float, float, float]:
    """Evaluate a CLP(Q) JSON expression into ``(cx, cy, c0)`` for ``cx*x + cy*y + c0``."""
    t_type = term.get("type")
    if t_type == "number":
        return (0.0, 0.0, float(term["value"]))
    if t_type == "rational":
        return (0.0, 0.0, float(term["numerator"]) / float(term["denominator"]))
    if t_type == "var":
        name = str(term.get("name", ""))
        if name == x_sym:
            return (1.0, 0.0, 0.0)
        if name == y_sym:
            return (0.0, 1.0, 0.0)
        raise ValueError(f"Unexpected variable {name!r} in affine expression")
    if t_type == "compound":
        functor = str(term.get("functor", ""))
        args = term.get("args", [])
        if functor == "-" and len(args) == 1:
            ax, ay, a0 = eval_affine_expr(args[0], x_sym, y_sym)
            return (-ax, -ay, -a0)
        if len(args) != 2:
            raise ValueError(f"Unsupported compound arity for {functor!r}")

        ax, ay, a0 = eval_affine_expr(args[0], x_sym, y_sym)
        bx, by, b0 = eval_affine_expr(args[1], x_sym, y_sym)

        if functor == "+":
            return (ax + bx, ay + by, a0 + b0)
        if functor == "-":
            return (ax - bx, ay - by, a0 - b0)
        if functor == "*":
            if abs(ax) < 1e-12 and abs(ay) < 1e-12:
                return (a0 * bx, a0 * by, a0 * b0)
            if abs(bx) < 1e-12 and abs(by) < 1e-12:
                return (b0 * ax, b0 * ay, b0 * a0)
            raise ValueError("Non-linear multiplication in CLP(Q) constraint")
        if functor == "/":
            if abs(bx) < 1e-12 and abs(by) < 1e-12 and abs(b0) > 1e-12:
                return (ax / b0, ay / b0, a0 / b0)
            raise ValueError("Non-constant divisor in CLP(Q) constraint")
        raise ValueError(f"Unsupported operator {functor!r} in affine expression")

    raise ValueError(f"Unsupported term type {t_type!r} in affine expression")


def _comparison_to_halfplanes(
    op: str,
    lhs: tuple[float, float, float],
    rhs: tuple[float, float, float],
) -> list[tuple[float, float, float]]:
    """Convert ``lhs OP rhs`` into normalized ``a*x + b*y <= c`` tuples."""
    lx, ly, l0 = lhs
    rx, ry, r0 = rhs
    if op in {"<", "=<"}:
        return [(lx - rx, ly - ry, r0 - l0)]
    if op in {">", ">="}:
        return [(rx - lx, ry - ly, l0 - r0)]
    if op == "=":
        return [
            (lx - rx, ly - ry, r0 - l0),
            (rx - lx, ry - ly, l0 - r0),
        ]
    return []


def extract_halfplanes(
    answer: dict[str, Any],
    x_var: str,
    y_var: str,
) -> tuple[list[tuple[float, float, float]], list[str]]:
    """Extract normalized ``a*x + b*y <= c`` half-planes and readable strings from an answer."""
    bindings = answer.get("bindings", {})
    x_sym = x_var
    y_sym = y_var
    var_map: dict[str, str] = {}

    if x_var in bindings and bindings[x_var].get("type") == "var":
        x_sym = str(bindings[x_var]["name"])
        var_map[x_sym] = x_var
    if y_var in bindings and bindings[y_var].get("type") == "var":
        y_sym = str(bindings[y_var]["name"])
        var_map[y_sym] = y_var

    halfplanes: list[tuple[float, float, float]] = []
    descriptions: list[str] = []

    constraints = answer.get("constraints", {})
    for sym_name, c_list in constraints.items():
        if sym_name not in {x_sym, y_sym}:
            continue
        for item in c_list:
            c_type = item.get("type", "")
            if c_type in {"<", "=<", ">", ">=", "="}:
                val_term = item["value"]
                lhs = eval_affine_expr({"type": "var", "name": sym_name}, x_sym, y_sym)
                rhs = eval_affine_expr(val_term, x_sym, y_sym)
                halfplanes.extend(_comparison_to_halfplanes(c_type, lhs, rhs))
                disp_op = "<=" if c_type == "=<" else c_type
                descriptions.append(
                    f"{var_map.get(sym_name, sym_name)} {disp_op} {format_term(val_term, var_map)}"
                )
            elif c_type == "other":
                comp = item.get("value", {})
                if comp.get("type") == "compound" and len(comp.get("args", [])) == 2:
                    op = str(comp.get("functor", ""))
                    if op in {"<", "=<", ">", ">=", "="}:
                        lhs = eval_affine_expr(comp["args"][0], x_sym, y_sym)
                        rhs = eval_affine_expr(comp["args"][1], x_sym, y_sym)
                        halfplanes.extend(_comparison_to_halfplanes(op, lhs, rhs))
                        disp_op = "<=" if op == "=<" else op
                        lhs_s = format_term(comp["args"][0], var_map)
                        rhs_s = format_term(comp["args"][1], var_map)
                        descriptions.append(f"{lhs_s} {disp_op} {rhs_s}")

    return halfplanes, descriptions


def clip_polygon_halfplanes(
    bbox: tuple[float, float, float, float],
    halfplanes: list[tuple[float, float, float]],
) -> list[tuple[float, float]]:
    """Clip a bounding rectangle against ``a*x + b*y <= c`` via Sutherland-Hodgman."""
    xmin, xmax, ymin, ymax = bbox
    poly: list[tuple[float, float]] = [
        (float(xmin), float(ymin)),
        (float(xmax), float(ymin)),
        (float(xmax), float(ymax)),
        (float(xmin), float(ymax)),
    ]
    eps = 1e-9

    for a, b, c in halfplanes:
        if not poly:
            break
        output: list[tuple[float, float]] = []
        n = len(poly)
        for i in range(n):
            p1 = poly[i]
            p2 = poly[(i + 1) % n]
            d1 = a * p1[0] + b * p1[1] - c
            d2 = a * p2[0] + b * p2[1] - c
            in1 = d1 <= eps
            in2 = d2 <= eps

            if in1 and in2:
                output.append(p2)
            elif in1 and not in2:
                denom = d1 - d2
                if abs(denom) > 1e-12:
                    t = d1 / denom
                    output.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
            elif not in1 and in2:
                denom = d1 - d2
                if abs(denom) > 1e-12:
                    t = d1 / denom
                    output.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
                output.append(p2)

        deduped: list[tuple[float, float]] = []
        for pt in output:
            if not deduped or (
                abs(pt[0] - deduped[-1][0]) > 1e-8 or abs(pt[1] - deduped[-1][1]) > 1e-8
            ):
                deduped.append(pt)
        if (
            len(deduped) > 1
            and abs(deduped[0][0] - deduped[-1][0]) <= 1e-8
            and abs(deduped[0][1] - deduped[-1][1]) <= 1e-8
        ):
            deduped.pop()
        poly = deduped

    return poly
