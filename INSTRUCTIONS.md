# Instructions & Catch-Up Guide

Self-contained handoff summary for `c:\dev\prolog-testing`. Use this file to resume in a new conversation without needing the old thread.

---

## 1. Project Overview & Current State

This workspace focuses on **Logical Reasoning, Automatic Rule Verification, and Regulatory Code Navigation** for Canary Islands urban planning law using:

- **SWI-Prolog `11.0.3`** (`C:\Program Files\swipl\bin\swipl.exe`)
- **`s(CASP)` / `ssCASP v2.0.2`** and **`CLP(Q)` / `CLP(B)` / `CLP(FD)`**
- **Local SWISH IDE** (zero modifications to `C:\repos\swish-master`)
- **Obsidian vault for Ley 4/2017 de Canarias** (`BOE-A-2017-10295`, ELI: https://www.boe.es/eli/es-cn/l/2017/07/13/4/con)
- **GitHub repo:** `https://github.com/canarionyc/prolog-testing`

Everything is working and verified:
- 6 progressive tutorial lessons with embedded SWISH `/** <examples> ... */` queries.
- Live Graphviz argumentation graphs and Verdict Matrix table in Lesson 01.
- Full consolidated **Ley 4/2017** split into `Titulo_*/Capitulo_*.md` inside Obsidian with color coding, Dataview dashboards, and Canvas map.

---

## 2. Start Local SWISH IDE

Run from `c:\dev\prolog-testing`:

```powershell
swipl scripts/start_swish.pl
```

Open `http://localhost:3050/` (press `Ctrl+F5` after CSS changes; restart SWISH only when changing `scripts/start_swish.pl`).

What [start_swish.pl](file:///c:/dev/prolog-testing/scripts/start_swish.pl) configures without touching `C:\repos\swish-master`:
- Stores runtime `data/` inside `c:\dev\prolog-testing\data` (gitignored).
- Merges `tutorial/rules` and `examples` into the SWISH **Examples** menu alongside SWISH built-ins (`tutorial/queries` and `tutorial/drivers` are removed from the menu but kept on disk for CLI runs).
- Adds `C:/Graphviz-14.1.5-win64/bin` to SWI-Prolog `path` so SWISH's `graphviz` renderer runs `dot.exe`.
- Loads the `ssCASP` web plugin and [swish_sscasp_theme.css](file:///c:/dev/prolog-testing/scripts/swish_sscasp_theme.css) for dark mode:
  - Positive atoms (`.atom.pos`): light green (`#86efac` dark / `#15803d` light)
  - Classical negation (`.atom.neg`, plus custom `#pred -p(...)` templates via `:has(> .machine .atom.neg...)` and `title^="-"`): light red (`#fca5a5` dark / `#dc2626` light)
  - Default negation (`not`): amber (`#fbbf24` dark / `#b45309` light)
  - Double negation (`not -`): teal (`#5eead4` dark / `#0f766e` light)
  - CodeMirror Prolog comments: muted dark olive (`#7a8b4f` dark / `#556b2f` light)

---

## 3. Interactive Tutorial (`tutorial/rules/`) & Live Visuals

Each rule module has a `/** <examples> ... */` block so SWISH's **Examples** dropdown works directly on the active rule tab:

- [01_birds_defaults.pl](file:///c:/dev/prolog-testing/tutorial/rules/01_birds_defaults.pl) -- defaults, exceptions, counter-exceptions, two negations (`flies/1`, `-flies/1`)
- [02_opera_worlds.pl](file:///c:/dev/prolog-testing/tutorial/rules/02_opera_worlds.pl) -- even negation loops, competing worlds, `false :- Body.` constraints
- [03_abduction_subsanacion.pl](file:///c:/dev/prolog-testing/tutorial/rules/03_abduction_subsanacion.pl) -- `#abducible` actions for infraction remediation (*subsanacion*)
- [04_permit_clpq.pl](file:///c:/dev/prolog-testing/tutorial/rules/04_permit_clpq.pl) -- continuous `CLP(Q)` thresholds (`H` and `FAR`)
- [05_deadlines_event_calculus.pl](file:///c:/dev/prolog-testing/tutorial/rules/05_deadlines_event_calculus.pl) -- continuous time, interruptions, prescription
- [06_modular_rules_and_cases.pl](file:///c:/dev/prolog-testing/tutorial/rules/06_modular_rules_and_cases.pl) -- separating static regulatory rules from case facts

### Live visual queries built into Lesson 01 (`01_birds_defaults.pl`)

Open `01_birds_defaults.pl` in SWISH and run from the **Examples** dropdown:
- `?- argumentation_graph(G).` -- full defeasible rule graph (green solid support, red dashed tee-head attack/undercut) plus live case outcome nodes.
- `?- argumentation_graph(hero, G).` -- per-entity trace highlighting active nodes and firing edges (works for `hero`, `john`, `sam`, `tweety`).
- `?- verdict_table(Table).` -- live 8-column entity verdict matrix computed via `s(CASP)`.

### CLI verification commands

```powershell
powershell -ExecutionPolicy Bypass -File tutorial/run_tutorial.ps1
$env:PYTHONPATH="src"; C:\Python312\python.exe -m pytest -v
```

---

## 4. Ley 4/2017 Obsidian Vault

- **Vault path:** `H:\My Drive\Architecture & University\Normativa & Urbanismo\BOE_4_2017`
- **Refresh from BOE consolidated XML:**

```powershell
C:\Python312\python.exe scripts\fetch_ley_4_2017.py
```

- **Contents:**
  - `11` `Titulo_*` folders, **`44` `Capitulo_*.md` notes** (`408` articles total)
  - `00_Preambulo.md` and `4` notes in `Disposiciones/` (`adicionales`, `transitorias`, `derogatorias_y_finales`, `Anexo`)
  - [INDEX.md](file:///H:/My%20Drive/Architecture%20&%20University/Normativa%20&%20Urbanismo/BOE_4_2017/INDEX.md) -- color legend, Dataview dashboards, and full clickable Table of Contents
  - [RECLASSIFICATION_GUIDE.md](file:///H:/My%20Drive/Architecture%20&%20University/Normativa%20&%20Urbanismo/BOE_4_2017/RECLASSIFICATION_GUIDE.md) -- 3-layer non-destructive tagging method (`chapter YAML` -> `inline #art/... tags` -> `Dataview virtual views`)
  - [BOE_4_2017_Map.canvas](file:///H:/My%20Drive/Architecture%20&%20University/Normativa%20&%20Urbanismo/BOE_4_2017/BOE_4_2017_Map.canvas) -- 64-node color-coded visual map of all Titulos and Capitulos

### Color-coding taxonomy

Applied consistently across YAML frontmatter (`rule_type`, `tags`, `cssclasses`), `.obsidian/snippets/boe-color-coding.css`, `.obsidian/graph.json`, and `BOE_4_2017_Map.canvas`:

| `rule_type` | Hex | Prolog / `s(CASP)` role |
| --- | --- | --- |
| `definitions` | `#3aa1cf` | Base predicates & ontology |
| `rules-exceptions` | `#3bb26a` | Defeasible rules & exceptions |
| `deadlines-caps` | `#f0a838` | `CLP(Q)` limits & prescription clocks |
| `sanctions-remediation` | `#e9564d` | Infractions, *subsanacion*, restitution |
| `planning-instruments` | `#a883f7` | Plan hierarchy & zoning instruments |
| `procedural` | `#94a3aa` | Administrative bodies & steps |

Note: existing `.obsidian/` user settings (`Minimal` theme, `thebrain-thoughts` snippet, plugins) were preserved untouched.

---

## 5. Next Steps When You Resume

1. Open the Obsidian vault (`INDEX.md` and `BOE_4_2017_Map.canvas`).
2. Pick the first high-priority chapter to triage with inline `#art/...` tags and encode into `ley_4_2017/rules/`:
   - **T8 C2** ([Capitulo_02_Intervencion_a_traves_de_actos_autorizatorios_y.md](file:///H:/My%20Drive/Architecture%20&%20University/Normativa%20&%20Urbanismo/BOE_4_2017/Titulo_08_Intervencion_administrativa/Capitulo_02_Intervencion_a_traves_de_actos_autorizatorios_y.md), Art. 329-350): licensing vs. *comunicacion previa* vs. exempt works.
   - **T9 C2** ([Capitulo_02_Restablecimiento_de_la_legalidad_urbanistica_infringida.md](file:///H:/My%20Drive/Architecture%20&%20University/Normativa%20&%20Urbanismo/BOE_4_2017/Titulo_09_Proteccion_de_la_legalidad/Capitulo_02_Restablecimiento_de_la_legalidad_urbanistica_infringida.md), Art. 352-368): *restablecimiento de la legalidad*, *subsanacion* abduction, 4-year vs. non-prescriptible ENP rules.
3. Add `user:file_search_path(example, 'C:/dev/prolog-testing/ley_4_2017/rules').` to [start_swish.pl](file:///c:/dev/prolog-testing/scripts/start_swish.pl) so encoded statutory modules open in SWISH with live `verdict_table/1` and `argumentation_graph/1` views.

### Copy-paste prompt for a new conversation

```text
Read c:\dev\prolog-testing\INSTRUCTIONS.md and c:\dev\prolog-testing\AGENTS.md.
Let's triage and encode Ley 4/2017 Titulo VIII, Capitulo II (Art. 329-350, licensing vs. comunicacion previa) -- or switch to Titulo IX, Capitulo II (Art. 352-368, restablecimiento y subsanacion) -- into a new s(CASP) module with live SWISH argumentation_graph/1 and verdict_table/1.
```

---

## 6. Key Reference Files & Workspace Rules

- Workspace guidelines: [AGENTS.md](file:///c:/dev/prolog-testing/AGENTS.md)
- Glossary: [glossary.md](file:///c:/dev/prolog-testing/md/glossary.md)
- Rule engines overview: [rule_engines_comparison.md](file:///c:/dev/prolog-testing/md/rule_engines_comparison.md)
- Visualization notes: [tutorial_rule_verification_viz.md](file:///c:/dev/prolog-testing/md/tutorial_rule_verification_viz.md) and [visualization.md](file:///c:/dev/prolog-testing/md/visualization.md)
- BOE downloader script: [fetch_ley_4_2017.py](file:///c:/dev/prolog-testing/scripts/fetch_ley_4_2017.py)

Reminders:
- Never modify `C:\repos\swish-master` or `C:\ProgramData\swi-prolog\pack\scasp`.
- Use `C:\Python312\python.exe` (bare `python` is not on default PATH).
- Keep all code, CSS, and SVG files pure ASCII.
