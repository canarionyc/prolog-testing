# Logical Reasoning & Automatic Rule Verification Workspace

Workspace for learning **Prolog**, **Constraint Logic Programming (CLP)**, and **Goal-Directed Answer Set Programming (`s(CASP)` / `ssCASP`)** -- focused on explainable rule auditing and legal/regulatory code navigation (including Canary Islands Ley 4/2017 del Suelo y ENP).

> This repository started from a Python + Marimo template. The original template documentation is preserved in [README_marimo.md](file:///c:/dev/prolog-testing/README_marimo.md) and [AGENTS_marimo.md](file:///c:/dev/prolog-testing/AGENTS_marimo.md).

---

## 1. Verified Local Environment (Audit: 2026-12-27)

### Installed & Working

| Component | Version / Detail | Location |
| :--- | :--- | :--- |
| **SWI-Prolog (CLI + GUI)** | `11.0.3` (`x64-win64`) | `C:\Program Files\swipl\bin\swipl.exe`, `swipl-win.exe` |
| **Pack: `scasp`** | `v2.0.2` (includes both `scasp` and `sscasp`) | `C:\ProgramData\swi-prolog\pack\scasp` |
| **Pack: `lsp_server`** | `v3.18.2` (SWI-Prolog Language Server) | `C:\ProgramData\swi-prolog\pack\lsp_server` |
| **SWI-Prolog Libraries** | `clpb`, `clpq`, `clpr`, `clpfd`, `scasp`, `sscasp`, `tabling`, `plunit`, `http/http_server`, `pengines`, `janus`, `pce` | Built-in / pack |
| **Python + Marimo** | Python `3.12.10`, `marimo 0.23.14`, `pytest 9.1.1` | `C:\Python312\python.exe` |
| **Python Scientific/Viz** | `graphviz 0.21`, `sympy 1.14.0`, `scipy 1.16.3` | Python `3.12` site-packages |
| **System Graphviz** | `14.1.5` (`dot.exe`) | `c:\Graphviz-14.1.5-win64\bin\dot.exe` |
| **WSL** | `wsl.exe` present (no distros installed) | `C:\WINDOWS\system32\wsl.exe` |

### Local SWISH Status

- **Full SWISH web IDE IS installed locally** at `C:\repos\swish-master` (unmodified third-party repo).
- **Zero-modification launcher**: Start from this workspace with `swipl scripts/start_swish.pl` (or task **`SWISH: Start Local IDE (http://localhost:3050/)`**). It stores session `data/` inside `c:\dev\prolog-testing\data` (gitignored), enables `ssCASP` collapsible proof trees, enables IDE read/write mode, and merges `tutorial/rules`, `tutorial/drivers`, and `examples` into the Examples menu **alongside** SWISH's built-in examples (including `kb.pl`).
- **Local SWISH reference examples**: `58` files in [playground/swish-examples/](file:///c:/dev/prolog-testing/playground/swish-examples) (+ [swish_compat.pl](file:///c:/dev/prolog-testing/playground/swish_compat.pl) CLI shim).
- **Lightweight `s(CASP)` web demos**: [http.pl](file:///c:/dev/prolog-testing/playground/scasp/examples/dyncall/http.pl) and [PAS_server.pl](file:///c:/dev/prolog-testing/playground/scasp/examples/dyncall/pas/PAS_server.pl).

### Not Installed Locally (Optional Future Additions)

- `clingo` (grounded ASP), `z3` (SMT), `lean` / `elan` / `lake` (theorem prover), `docker`.
- No VS Code / Antigravity Prolog extension is currently installed (even though `lsp_server v3.18.2` is ready in SWI-Prolog).

---

## 2. Workspace Directory Layout

- [tutorial/](file:///c:/dev/prolog-testing/tutorial/README.md) -- *Numerical Recipes*-style tutorial: pure rule files in `tutorial/rules/` and query drivers in `tutorial/drivers/*_runner.pl` (all pass `prolog-lsp` with 0 errors/warnings).
- [books/simply-logical-master/](file:///c:/dev/prolog-testing/books/simply-logical-master/README.md) -- Peter Flach's *Simply Logical* book, markdown chapters, and Prolog source code (`src/code/`).
- [playground/swish-examples/](file:///c:/dev/prolog-testing/playground/swish-examples) -- `58` local SWISH `.pl` and `.swinb` examples (including `kb.pl`).
- [playground/scasp/](file:///c:/dev/prolog-testing/playground/scasp) -- `105` `s(CASP)` examples (including `birds.pl`, Event Calculus benchmarks, `PAS_server.pl`) and documentation (`doc/`).
- [examples/](file:///c:/dev/prolog-testing/examples) -- Custom workspace examples:
  - [permit_rules.pl](file:///c:/dev/prolog-testing/examples/permit_rules.pl) (building permit rules with `H`, `FAR`, `CLP(Q)`, `not`, and `-`)
  - [clpb_bdd_export.pl](file:///c:/dev/prolog-testing/examples/clpb_bdd_export.pl) (local `CLP(B)` BDD JSON exporter)
  - [generate_tutorial_visuals.py](file:///c:/dev/prolog-testing/examples/generate_tutorial_visuals.py)
- [md/](file:///c:/dev/prolog-testing/md) -- Tutorials, glossary, and architecture notes.
- [img/](file:///c:/dev/prolog-testing/img) -- Generated mobile-first SVG diagrams (proof trees, feasible regions, BDDs, landscape).
- [output/](file:///c:/dev/prolog-testing/output) -- Exported collapsible HTML proof reports (`permit_proof.html`).
- [src/rule_viz/](file:///c:/dev/prolog-testing/src/rule_viz) -- Python helpers calling `swipl sscasp` and `library(clpb)` to generate SVGs and HTML proofs.
- [nb/](file:///c:/dev/prolog-testing/nb) -- Optional reactive Marimo notebooks (`rule_verification_viz.py`).
- [tests/](file:///c:/dev/prolog-testing/tests) -- Automated pytest verification suite (`test_rule_viz.py`, `test_setup.py`).
- Archived template files: [README_marimo.md](file:///c:/dev/prolog-testing/README_marimo.md), [AGENTS_marimo.md](file:///c:/dev/prolog-testing/AGENTS_marimo.md).

---

## 3. Quick-Start Workflows (PowerShell)

### A. Run `kb.pl` (and SWISH examples) locally

```powershell
# Interactive REPL
swipl -l playground/swish-examples/kb.pl
# At ?- prompt:
# ?- loves(X, mia).
# ?- jealous(X, Y).   % press ; for next solution

# One-shot check
swipl -q -l playground/swish-examples/kb.pl -g "findall(X, loves(X, mia), L), writeln(L)" -t halt

# For SWISH .pl files containing :- use_rendering(...)
swipl -l playground/swish_compat.pl -l playground/swish-examples/houses_puzzle.pl
```

### B. Visual step-by-step Prolog debugging (`swipl-win` + `gtrace.`)

```powershell
swipl-win -l playground/swish-examples/kb.pl
# In the GUI console:
# ?- gtrace, jealous(X, Y).
```

`gtrace` opens SWI-Prolog's built-in XPCE graphical tracer (`library(pce)` is installed) to watch unification, backtracking, and SLD resolution step by step.

### C. Run *Simply Logical* code

```powershell
swipl -l books/simply-logical-master/src/code/<file>.pl
```

### D. Run `s(CASP)` / `ssCASP` with explanations & HTML/JSON output

```powershell
# Human-readable justification tree in terminal
swipl sscasp -s 0 --tree --human playground/scasp/examples/birds.pl
swipl sscasp -s 0 --tree --human examples/permit_rules.pl

# Export collapsible SWISH-style HTML proof report
swipl sscasp -s 1 --tree --human --html=output/permit_proof.html examples/permit_rules.pl

# Export structured JSON (used by src/rule_viz)
swipl sscasp -s 0 --tree --no-nmr --query="permit_approved(tower_b, H, FAR)" --json=- examples/permit_rules.pl
```

### E. Launch the local SWISH-style `s(CASP)` web server

```powershell
swipl -Dsscasp playground/scasp/examples/dyncall/http.pl --port=8080 --examples=examples:playground/scasp/examples
```

Open `http://localhost:8080/scasp/` in a browser to pick examples, edit rules live, switch between HTML and JSON, and expand/collapse proof trees.

### F. Optional: Reactive Marimo dashboard

```powershell
C:\Python312\python.exe -m marimo run nb/rule_verification_viz.py
```

**Is Marimo useful here?**
- **Not needed for learning core Prolog** (`kb.pl`, unification, recursion, backtracking, *Simply Logical*). Plain `swipl` / `swipl-win` (`gtrace.`) is faster and teaches Prolog directly.
- **Useful for interactive visualization** once you work with `CLP(Q)` continuous intervals, `s(CASP)` proof trees, and `CLP(B)` BDDs -- sliders and checkboxes let you watch rules flip between proved, default-negated, and classically rejected in real time.

### G. Run automated tests

```powershell
$env:PYTHONPATH="src"; C:\Python312\python.exe -m pytest -v
```

---

## 4. Learning Guides & References

- [md/tutorial_rule_verification_viz.md](file:///c:/dev/prolog-testing/md/tutorial_rule_verification_viz.md) -- Hands-on tutorial covering Lean 4 vs. Prolog/CLP vs. `s(CASP)`, proof trees, feasible regions, BDDs, and local web UIs.
- [md/glossary.md](file:///c:/dev/prolog-testing/md/glossary.md) -- Glossary of 35+ logic programming, `s(CASP)`, CLP, and zoning terms.
- [md/rule_engines_comparison.md](file:///c:/dev/prolog-testing/md/rule_engines_comparison.md) -- High-level merits & trade-offs of RETE/OPA, Prolog+CLP, Clingo, `s(CASP)`, SMT (Z3), and Lean 4.
- [books/simply-logical-master/README.md](file:///c:/dev/prolog-testing/books/simply-logical-master/README.md) -- Peter Flach's *Simply Logical* interactive book repository.
- [playground/swish-examples/rendering.swinb](file:///c:/dev/prolog-testing/playground/swish-examples/rendering.swinb) -- Reference documentation for SWISH render plugins.
- [README_marimo.md](file:///c:/dev/prolog-testing/README_marimo.md) -- Archived Python + Marimo template documentation.
