# Agent Guidelines: Logical Reasoning & Rule Verification

This workspace is dedicated to **Logical Reasoning, Automatic Rule Verification, and Regulatory Code Navigation** using **SWI-Prolog (`11.0.3`)**, **Constraint Logic Programming (`CLP(B)`, `CLP(Q)`, `CLP(FD)`)**, and **Goal-Directed ASP (`s(CASP)` / `ssCASP`)**.

> This workspace originated from a Python + Marimo template. Original Marimo template instructions are archived in [AGENTS_marimo.md](file:///c:/dev/prolog-testing/AGENTS_marimo.md) and still apply when editing notebooks in `nb/`.

---

## 1. Primary Stack & Verified Tools

- **SWI-Prolog**: `11.0.3` (`C:\Program Files\swipl\bin\swipl.exe`, GUI `swipl-win.exe`).
- **Installed Packs**: `scasp v2.0.2` (`scasp` and `sscasp` engines) and `lsp_server v3.18.2`.
- **Available Libraries**: `clpb`, `clpq`, `clpr`, `clpfd`, `scasp`, `sscasp`, `tabling`, `plunit`, `http/http_server`, `pengines`, `janus`, `pce`.
- **Python Layer (visualization & tests)**: `C:\Python312\python.exe` (`3.12.10`) with `marimo 0.23.14`, `pytest 9.1.1`, `graphviz 0.21`, `sympy 1.14.0`, `scipy 1.16.3`.
- **Graphviz Binary**: `c:\Graphviz-14.1.5-win64\bin\dot.exe`.
- **Not Installed**: Full local SWISH server, `clingo`, `z3`, `lean`/`elan`, `docker`, WSL distros, or VS Code Prolog extension. Do not assume these are available without checking first.

---

## 2. Workspace Layout

- `books/simply-logical-master/` -- Peter Flach's *Simply Logical* chapters and Prolog code.
- `playground/swish-examples/` -- `58` local SWISH `.pl`/`.swinb` examples (including `kb.pl`).
- `playground/swish_compat.pl` -- Compatibility shim stripping SWISH `use_rendering/1,2` directives for CLI `swipl`.
- `playground/scasp/` -- `105` `s(CASP)` examples (`birds.pl`, Event Calculus, `dyncall/http.pl`, `dyncall/pas/PAS_server.pl`) and docs.
- `examples/` -- Workspace-authored Prolog/s(CASP) programs (`permit_rules.pl`, `clpb_bdd_export.pl`) and visual generator script.
- `md/` -- Tutorials, glossary, and architectural notes.
- `img/` -- Vector SVG diagrams only (never PNG duplicates of SVGs).
- `output/` -- Generated collapsible HTML proof reports (`permit_proof.html`).
- `src/rule_viz/` -- Python package wrapping `swipl sscasp` / `library(clpb)` JSON output into SVG and HTML visuals.
- `nb/` -- Optional reactive Marimo visualization notebooks (`rule_verification_viz.py`).
- `tests/` -- Pytest suite (`test_rule_viz.py`, `test_setup.py`).

---

## 3. Prolog & `s(CASP)` Operational Conventions

- **Prefer `swipl sscasp -s <N>` for non-interactive runs**: Classic `swipl scasp` without `-s` can block waiting for more solutions.
- **Handle empty answer sets properly**: `swipl sscasp --json=-` prints `{"answers": []}` on stdout and exits with status `1` when a query has no models. Treat valid JSON with `"answers": []` as a valid empty result, not a crash.
- **Respect the two `s(CASP)` syntax modes**:
  - *Standalone CLI files* (`swipl sscasp file.pl`): Use `#pred`, `#abducible`, `#show`, global constraints `:- Body.`, and a trailing `?- Query.`.
  - *Embedded / SWISH / `http.pl` modules*: Load `:- use_module(library(scasp)).` and write global constraints as `false :- Body.`.
- **SWISH examples in CLI**: Load `-l playground/swish_compat.pl` before any SWISH `.pl` file that uses `:- use_rendering(...)`.
- **Inline `swipl -g` operators**: When running inline queries using custom operators (`~`, `#>`, `#=<`, `not`), put `use_module(...)` in a separate preceding `-g` flag so operators are defined before parsing the goal.
- **Windows shell & Python path**:
  - Default shell is Windows PowerShell 5.1: use `;` and check `$LASTEXITCODE` instead of `&&` or `||`.
  - Bare `python` is not on default PATH; invoke `C:\Python312\python.exe` explicitly.
  - Set `$env:PYTHONPATH="src"` when running scripts or `pytest` against `src/rule_viz/`.

---

## 4. Testing & Verification

- **Prolog unit tests**: Use `library(plunit)` (`:- begin_tests(...).` / `swipl -g run_tests -t halt`).
- **Python & solver integration tests**:
  ```powershell
  $env:PYTHONPATH="src"; C:\Python312\python.exe -m pytest -v
  ```
- **Smoke-check rules**: Verify both positive proofs (`permit_approved(...)`) and classical refutations (`-permit_approved(...)`) when modeling regulatory exceptions.

---

## 5. Code Integrity & Visualization Standards

- **Pure ASCII in code and SVGs**: Avoid Unicode glyphs or emojis in `.pl`, `.py`, and `.svg` files (use `<=`, `>=`, `->`, `!=`, `not`).
- **Preserve comments & formatting**: Never remove comments or reformat unchanged code.
- **SVG always wins**: Generate `.svg` vector diagrams (never emit `.png` copies when an `.svg` exists). Use responsive `viewBox` layouts legible on mobile screens.
- **No ASCII or Mermaid charts**: Use SVG diagrams or Obsidian `.canvas` for visual workflows.
- **Documentation & links**: Save extended tutorials and reference notes inside `md/` and always cite workspace files using clickable `file:///` links with forward slashes.
