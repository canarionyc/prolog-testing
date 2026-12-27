# Automatic Rule Verification & Visualization Tutorial (Prolog, CLP, s(CASP), and Local Web UIs)

## 1. Local Infrastructure Audit: What You Actually Have

Before running anything, here is the exact status of the local setup in `c:\dev\prolog-testing`:

- **SWI-Prolog `11.0.3`** (`C:\Program Files\swipl\bin\swipl.exe`) is installed with two packs in `C:\ProgramData\swi-prolog\pack`:
  - `lsp_server`
  - `scasp` (`1.1.4`), which provides **both** `swipl scasp` (classic) and `swipl sscasp` (modern 2026 compiler with `--tree`, `--human`, `--json`, and `--html`).
- **Full SWISH IDE is NOT installed locally**: [playground/swish-examples](file:///c:/dev/prolog-testing/playground/swish-examples) holds reference `.swinb` notebooks and [playground/swish_compat.pl](file:///c:/dev/prolog-testing/playground/swish_compat.pl) strips SWISH `use_rendering/1,2` directives for CLI `swipl`.
- **Built-in SWISH-style local servers ARE included**:
  - [playground/scasp/examples/dyncall/http.pl](file:///c:/dev/prolog-testing/playground/scasp/examples/dyncall/http.pl) launches an interactive web editor + collapsible proof-tree viewer + JSON API right on `http://localhost:8080/scasp/`.
  - [playground/scasp/examples/dyncall/pas/PAS_server.pl](file:///c:/dev/prolog-testing/playground/scasp/examples/dyncall/pas/PAS_server.pl) runs an interactive medical-guideline advisor UI on `http://localhost:8080/`.
- **Python `3.12`** (`C:\Python312\python.exe`) with **Marimo `0.23.14`** and **pytest `9.1.1`** powers reactive visualizers locally without needing a full SWISH install.

---

## 2. Where This Workspace Fits Next to Lean 4

Lean 4 and Prolog/s(CASP) solve complementary verification problems:

| Dimension | Lean 4 (Theorem Prover) | SWI-Prolog + CLP(B) / CLP(Q) | s(CASP) / ssCASP (This Repo) |
| :--- | :--- | :--- | :--- |
| **Core Logic** | Dependent type theory | SLD resolution + SAT/BDD + simplex | Goal-directed ASP (duals + NMR) |
| **Best At** | Universal mathematical theorems (`forall x`) | Combinatorial search, Boolean equivalence, exact rational intervals | Policy & legal rules with defaults, exceptions, and continuous thresholds |
| **Negation** | Constructive / classical proof | Negation as failure (`\+`) | **Two negations**: default `not` vs classical `-` |
| **Key Visuals** | InfoView goal/tactic state | Reduced BDD DAGs, linear polyhedra | Human-language collapsible proof trees, SVG traces, JSON audit logs |

![Automatic Rule Verification Stack](file:///c:/dev/prolog-testing/img/verification_landscape.svg)

---

## 3. Walkthrough of the Four Live Visualizers

All diagrams below were generated live from SWI-Prolog outputs via [examples/generate_tutorial_visuals.py](file:///c:/dev/prolog-testing/examples/generate_tutorial_visuals.py) and the package [src/rule_viz/](file:///c:/dev/prolog-testing/src/rule_viz/runner.py).

### 3.1 Justification Proof Trees (SVG + Collapsible HTML)

Source rules: [examples/permit_rules.pl](file:///c:/dev/prolog-testing/examples/permit_rules.pl)

Unlike standard Prolog, **s(CASP)** exposes *why* a rule passed (`TRUE`), *why* an exception did not fire via negation-as-failure (`NOT`), and *why* a parcel was explicitly refuted via classical negation (`-permit_approved`, shown as `FALSE`):

```powershell
# Human-readable justification tree in terminal
swipl sscasp -s 0 --tree --human examples/permit_rules.pl

# Interactive SWISH-style collapsible HTML audit report
swipl sscasp -s 1 --tree --human --html=output/permit_proof.html examples/permit_rules.pl

# Prove explicit classical rejection for a heritage parcel without waiver
swipl sscasp -s 1 --tree --human --query="-permit_approved(heritage_c, 10, 1)" examples/permit_rules.pl
```

![s(CASP) Live Justification Proof Trees](file:///c:/dev/prolog-testing/img/proof_tree_live.svg)

Open the full interactive collapsible tree (including the `$nmr` global consistency checks) in a browser: [output/permit_proof.html](file:///c:/dev/prolog-testing/output/permit_proof.html).

---

### 3.2 Symbolic Continuous CLP(Q) Regions

Because **s(CASP)** integrates `library(clpq)` without finite grounding, you can query with **unbound continuous variables** `H` (height in meters) and `FAR` (floor area ratio):

```powershell
swipl sscasp -s 0 --tree --no-nmr --query="permit_approved(tower_b, H, FAR)" --json=- examples/permit_rules.pl
```

Instead of returning a single point, `swipl sscasp` returns **two exact rational polyhedra** (`standard_tier` and `high_rise_tier` clipped by `H + 8*FAR =< 36`). Our parser in [src/rule_viz/runner.py](file:///c:/dev/prolog-testing/src/rule_viz/runner.py) evaluates the normalized JSON affine expressions and clips the exact polygons in [src/rule_viz/diagrams.py](file:///c:/dev/prolog-testing/src/rule_viz/diagrams.py):

![Continuous CLP(Q) Compliance Space](file:///c:/dev/prolog-testing/img/feasible_region_live.svg)

---

### 3.3 Local CLP(B) Binary Decision Diagrams (Mirroring SWISH `render_bdd`)

In SWISH, `:- use_rendering(bdd).` (see [playground/swish-examples/render_bdd.swinb](file:///c:/dev/prolog-testing/playground/swish-examples/render_bdd.swinb)) turns `library(clpb)` residual goals into a reduced BDD. Locally, [examples/clpb_bdd_export.pl](file:///c:/dev/prolog-testing/examples/clpb_bdd_export.pl) enables `set_prolog_flag(clpb_residuals, bdd)`, computes exact model count with `sat_count/2`, and exports the raw `$clpb_bdd` DAG as JSON:

```powershell
swipl -q -l examples/clpb_bdd_export.pl -g export_default_bdd -t halt
```

For `(ZoningOK and not Blocked) or (Waiver and FireSafe)`, SWI-Prolog reduces the 16-row truth table to **4 decision nodes** and counts **7 / 16** satisfying assignments:

![CLP(B) Reduced Binary Decision Diagram](file:///c:/dev/prolog-testing/img/rule_bdd_live.svg)

---

### 3.4 Interactive Local Web UIs (No Full SWISH Required)

You have **two** live interactive web servers ready to launch locally:

1. **Built-in s(CASP) SWISH-style Web Server (`http.pl`)**:
   ```powershell
   swipl -Dsscasp playground/scasp/examples/dyncall/http.pl --port=8080 --examples=examples:playground/scasp/examples
   ```
   Open `http://localhost:8080/scasp/` to pick examples from a dropdown, edit rules live, toggle HTML vs JSON output, and inspect collapsible justification trees.

2. **Reactive Marimo Verification Dashboard ([nb/rule_verification_viz.py](file:///c:/dev/prolog-testing/nb/rule_verification_viz.py))**:
   ```powershell
   C:\Python312\python.exe -m marimo run nb/rule_verification_viz.py
   ```
   Drag the `Height H` and `FAR` sliders or toggle `sprinkler_system`, `fire_access`, `heritage_zone`, `heritage_waiver`, and `structural_defect` to see the live approval/rejection proof tree, feasible compliance polyhedra, CLP(B) BDD, and raw s(CASP) JSON update automatically.

---

## 4. Existing Workspace Examples to Explore Next

- **Classic Tweety defaults & exceptions**: [playground/scasp/examples/birds.pl](file:///c:/dev/prolog-testing/playground/scasp/examples/birds.pl)
- **SWISH s(CASP) Opera & cycle examples**: [playground/scasp/swish_scasp_tutorial.pl](file:///c:/dev/prolog-testing/playground/scasp/swish_scasp_tutorial.pl)
- **Physician Advisory System interactive server**: [playground/scasp/examples/dyncall/pas/PAS_server.pl](file:///c:/dev/prolog-testing/playground/scasp/examples/dyncall/pas/PAS_server.pl)
- **SWISH renderer reference notebooks**: [playground/swish-examples/rendering.swinb](file:///c:/dev/prolog-testing/playground/swish-examples/rendering.swinb) and [playground/swish-examples/render_svgtree.swinb](file:///c:/dev/prolog-testing/playground/swish-examples/render_svgtree.swinb)
- **Automated verification tests**: [tests/test_rule_viz.py](file:///c:/dev/prolog-testing/tests/test_rule_viz.py)
