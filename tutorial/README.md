# Progressive `s(CASP)` Tutorial (*Numerical Recipes* Layout)

Self-contained, runnable tutorial organized in the *Numerical Recipes* style:

- **`tutorial/rules/`** -- Pure assertions, `#pred` annotations, `#abducible` declarations, and rules (**no queries**).
- **`tutorial/queries/`** -- Separate SWISH IDE query files (`*_queries.pl`) that import the pure rule file via `:- include(example('<lesson>.pl')).` and populate SWISH's **Examples** dropdown next to **Run!** via `/** <examples> ... */`.
- **`tutorial/drivers/`** -- CLI query runners ending in `*_runner.pl` that load their matching rule file via `:- ensure_loaded('../rules/<lesson>.pl').` and expose `run/0`.

Every file uses embedded `:- use_module(library(sscasp)).` with `_Var` template heads and `false :- Body.` global constraints, so **all 12 files** pass `prolog-lsp` (`prolog_xref`) with **0 errors and 0 warnings** and run directly in plain `swipl`, `swipl-win`, and Antigravity **`Ctrl+Shift+B`**.

Run all 6 drivers + `prolog_xref` lint check at once:

```powershell
powershell -ExecutionPolicy Bypass -File tutorial/run_tutorial.ps1
```

---

## Lesson Map

| # | Rules File (assertions only) | Driver File (queries + `run/0`) | Concept | Ley 4/2017 Parallel |
| :--- | :--- | :--- | :--- | :--- |
| 01 | [01_birds_defaults.pl](file:///c:/dev/prolog-testing/tutorial/rules/01_birds_defaults.pl) | [01_birds_defaults_runner.pl](file:///c:/dev/prolog-testing/tutorial/drivers/01_birds_defaults_runner.pl) | Defaults (`not`), classical `-`, `hero` counter-exception | Rule -> Exception -> Counter-exception |
| 02 | [02_opera_worlds.pl](file:///c:/dev/prolog-testing/tutorial/rules/02_opera_worlds.pl) | [02_opera_worlds_runner.pl](file:///c:/dev/prolog-testing/tutorial/drivers/02_opera_worlds_runner.pl) | Even negation cycles + hard ban (`false :- Body.`) | Competing legal paths with statutory bans |
| 03 | [03_abduction_subsanacion.pl](file:///c:/dev/prolog-testing/tutorial/rules/03_abduction_subsanacion.pl) | [03_abduction_subsanacion_runner.pl](file:///c:/dev/prolog-testing/tutorial/drivers/03_abduction_subsanacion_runner.pl) | Abduction (`#abducible`) for missing prerequisites | *Subsanacion* (legalization vs. restitution) |
| 04 | [04_permit_clpq.pl](file:///c:/dev/prolog-testing/tutorial/rules/04_permit_clpq.pl) | [04_permit_clpq_runner.pl](file:///c:/dev/prolog-testing/tutorial/drivers/04_permit_clpq_runner.pl) | Continuous `CLP(Q)` thresholds (`H`, `FAR`) | Symbolic urbanistic envelopes |
| 05 | [05_deadlines_event_calculus.pl](file:///c:/dev/prolog-testing/tutorial/rules/05_deadlines_event_calculus.pl) | [05_deadlines_event_calculus_runner.pl](file:///c:/dev/prolog-testing/tutorial/drivers/05_deadlines_event_calculus_runner.pl) | Continuous time & interruption events | 4-year *prescripcion* & ENP exception |
| 06 | [06_modular_rules_and_cases.pl](file:///c:/dev/prolog-testing/tutorial/rules/06_modular_rules_and_cases.pl) | [06_modular_rules_and_cases_runner.pl](file:///c:/dev/prolog-testing/tutorial/drivers/06_modular_rules_and_cases_runner.pl) | Static rules separated from case facts | Reusable law module + parcel records |

---

## Using the Drivers

### Option A: One-key run in Antigravity IDE
Open any `*_runner.pl` file and press **`Ctrl+Shift+B`** (`Prolog / s(CASP): Run Active Driver (*_runner.pl)`).

### Option B: Command line
```powershell
swipl -q -l tutorial/drivers/01_birds_defaults_runner.pl -g run -t halt
swipl -q -l tutorial/drivers/03_abduction_subsanacion_runner.pl -g run -t halt
swipl -q -l tutorial/drivers/04_permit_clpq_runner.pl -g run -t halt
```

### Option C: Interactive SWI-Prolog REPL (ask your own queries)
```powershell
swipl -l tutorial/drivers/01_birds_defaults_runner.pl
# At ?- prompt:
# ?- run.               % run all prepared driver queries
# ?- ? flies(X).        % bindings + model (; for next answer)
# ?- ??++ flies(X).     % human-language justification + model
```

For standalone CLI files (like [examples/permit_rules.pl](file:///c:/dev/prolog-testing/examples/permit_rules.pl)), use the **`s(CASP): Run Active Standalone File (swipl sscasp)`** task.

See also [md/tutorial_rule_verification_viz.md](file:///c:/dev/prolog-testing/md/tutorial_rule_verification_viz.md) and [md/glossary.md](file:///c:/dev/prolog-testing/md/glossary.md).
