# Progressive `s(CASP)` Tutorial (Ley 4/2017 Learning Track)

Self-contained, runnable tutorial directory building step by step from the classic `birds.pl` defaults example to modular regulatory reasoning for **Ley 4/2017 del Suelo y ENP**.

Run all 6 lessons at once from the repo root:

```powershell
powershell -ExecutionPolicy Bypass -File tutorial/run_tutorial.ps1
```

Or launch them inside the local SWISH-style web UI:

```powershell
swipl -Dsscasp playground/scasp/examples/dyncall/http.pl --port=8080 --examples=tutorial:examples:playground/scasp/examples
```

*(Note: `http.pl` runs embedded mode, where global constraints use `false :- Body.` as shown in Lesson 06; Lessons 01-05 are standalone CLI files for `swipl sscasp`.)*

---

## Lesson Map

| # | File | Concept | Ley 4/2017 Parallel |
| :--- | :--- | :--- | :--- |
| 01 | [01_birds_defaults.pl](file:///c:/dev/prolog-testing/tutorial/01_birds_defaults.pl) | Defaults (`not`), classical negation (`-`), and the `hero` counter-exception | Rule -> Exception -> Counter-exception |
| 02 | [02_opera_worlds.pl](file:///c:/dev/prolog-testing/tutorial/02_opera_worlds.pl) | Even negation cycles + global integrity bans (`:- Body.`) | Competing legal paths with hard statutory bans |
| 03 | [03_abduction_subsanacion.pl](file:///c:/dev/prolog-testing/tutorial/03_abduction_subsanacion.pl) | Abduction (`#abducible`) for missing prerequisites | *Subsanacion* (legalization vs. restitution) |
| 04 | [04_permit_clpq.pl](file:///c:/dev/prolog-testing/tutorial/04_permit_clpq.pl) | Continuous `CLP(Q)` thresholds (`H`, `FAR`, `H + 8*FAR #=< 36`) | Symbolic urbanistic envelopes without grounding |
| 05 | [05_deadlines_event_calculus.pl](file:///c:/dev/prolog-testing/tutorial/05_deadlines_event_calculus.pl) | Continuous time & interruption events | 4-year *prescripcion* & ENP non-prescriptibility |
| 06 | [06_modular_rules_and_cases.pl](file:///c:/dev/prolog-testing/tutorial/06_modular_rules_and_cases.pl) | Embedded `library(scasp)` + `false :- Body.` | Static law module separated from parcel records |

---

## Individual Commands

```powershell
# Lesson 01: tweety & hero fly; sam, john, and others do not
swipl sscasp -s 0 --tree --human tutorial/01_birds_defaults.pl
swipl sscasp -s 0 --tree --human --no-nmr --query="-flies(X)" tutorial/01_birds_defaults.pl

# Lesson 02: opera days excluding monday and tuesday
swipl sscasp -s 0 --tree --human tutorial/02_opera_worlds.pl

# Lesson 03: abduction / subsanacion paths
swipl sscasp -s 0 --tree --human tutorial/03_abduction_subsanacion.pl
swipl sscasp -s 0 --tree --human --query="legality_restored(case_enp, Path)" tutorial/03_abduction_subsanacion.pl

# Lesson 04: symbolic continuous CLP(Q) compliance regions
swipl sscasp -s 0 --tree --no-nmr tutorial/04_permit_clpq.pl
swipl sscasp -s 0 --tree --no-nmr --json=- tutorial/04_permit_clpq.pl

# Lesson 05: continuous-time prescription clock
swipl sscasp -s 0 --tree --no-nmr --human tutorial/05_deadlines_event_calculus.pl
swipl sscasp -s 0 --tree --no-nmr --human --query="-prescribed(lot_enp, 2026)" tutorial/05_deadlines_event_calculus.pl
swipl sscasp -s 0 --tree --no-nmr --human --query="-prescribed(lot_inspected, 2026)" tutorial/05_deadlines_event_calculus.pl

# Lesson 06: embedded SWI-Prolog + library(scasp)
swipl -Dsscasp -q -l tutorial/06_modular_rules_and_cases.pl -g demo -t halt
```

## Export Any Lesson as a Collapsible HTML Proof Tree

```powershell
swipl sscasp -s 0 --tree --human --html=output/01_birds.html tutorial/01_birds_defaults.pl
```

For full conceptual notes and diagrams, see [md/tutorial_rule_verification_viz.md](file:///c:/dev/prolog-testing/md/tutorial_rule_verification_viz.md) and [md/glossary.md](file:///c:/dev/prolog-testing/md/glossary.md).
