# Glossary: Automatic Rule Verification, Prolog, CLP, and s(CASP)

Quick reference for terms, acronyms, and concepts used across [tutorial_rule_verification_viz.md](file:///c:/dev/prolog-testing/md/tutorial_rule_verification_viz.md) and [permit_rules.pl](file:///c:/dev/prolog-testing/examples/permit_rules.pl).

---

## 1. Core Verification & Logic Paradigms

- **ASP (Answer Set Programming)**: A declarative logic programming paradigm based on *stable model semantics*. Instead of executing step-by-step instructions, you state rules, defaults, and integrity constraints, and the solver finds all self-consistent worlds (*answer sets* / models).
- **Curry-Howard Correspondence**: The mathematical equivalence between *types and logical propositions*, and between *computer programs and formal proofs*. Systems like Lean 4 verify proofs by type-checking programs.
- **Formal Verification**: Using mathematical logic rather than just sample tests to prove that a system, rulebook, or theorem holds (or to locate an exact counterexample) across all permitted inputs.
- **Grounding**: The preprocessing step used by traditional ASP solvers (such as Clingo) that substitutes every variable with every possible constant in the domain before solving. Grounding explodes or fails on continuous numbers (like `H` and `FAR`) or recursive data structures.
- **Logic Programming**: Programming by stating facts and logical implication rules (`Head :- Body`), letting an inference engine deduce answers from a query.
- **SAT (Boolean Satisfiability)**: The problem of determining whether there exists an assignment of `true`/`false` values to Boolean variables that satisfies a propositional formula.
- **SLD Resolution (Selective Linear Definite clause resolution)**: Standard Prolog's top-down backward-chaining proof procedure. It is fast and deterministic-friendly, but treats negation purely as finite failure (`\+`) and loops on cycles unless tabled.
- **SMT (Satisfiability Modulo Theories)**: An extension of SAT that solves formulas mixing Boolean logic with background theories such as linear real/rational arithmetic, integers, bit-vectors, or arrays (for example, Z3 or CVC5).
- **Stable Model Semantics**: The mathematical semantics underlying ASP and s(CASP). Roughly, a model is *stable* if every true fact in it is justified by a non-circular derivation from the rules given the assumed negative literals.
- **Theorem Prover (Interactive Proof Assistant, e.g., Lean 4, Coq, Isabelle)**: A formal system built on dependent type theory or higher-order logic where a human (or AI) writes proof *tactics* and a small trusted kernel verifies every deduction step universally (`forall x`).

---

## 2. s(CASP) & SWI-Prolog Concepts

- **Abducible (`#abducible`)**: A predicate declared as an *assumption candidate* (`#abducible p(X).`). When proving a goal, s(CASP) may hypothesize that an abducible is either true or false as long as global constraints remain satisfied.
- **CHS (Coinductive Hypothesis Set)**: The runtime stack of ancestor goals currently being proved in s(CASP). It lets s(CASP) detect positive cycles and *even loops over negation* (like `available(X) :- not discarded(X)` / `discarded(X) :- not available(X)`) without infinite recursion.
- **Classical Negation (`-`)**: Explicit proof that something is *false* (`-permit_approved(P, H, FAR)`), written with a leading minus sign. Unlike default negation, `-p` requires an active rule proving it, and `p` and `-p` can never both hold in a valid model.
- **CWA (Closed World Assumption) vs. OWA (Open World Assumption)**: Under CWA, anything not provable is assumed false. Under OWA, unproved facts are *unknown* unless explicitly negated. s(CASP) lets you mix both: `not p` expresses default CWA, while `-p` expresses explicit OWA falsity.
- **DCC (Dynamic Consistency Checking)**: An optimization (`--dcc` in `swipl sscasp`) that evaluates integrity constraints eagerly as soon as constrained literals are proved, pruning inconsistent search branches early instead of waiting until the end.
- **Dual Rules**: Automatically synthesized complementary rules that state how `not p(X)` can hold whenever `p(X)` is defined by multiple clauses or existential variables. Essential for *constructive negation* without grounding.
- **Goal-Directed Execution**: Top-down evaluation driven only by the query (`?- permit_approved(...)`). Unlike bottom-up ASP grounders, irrelevant parts of the knowledge base are never expanded.
- **Justification Tree (Proof Tree)**: A hierarchical trace exported by s(CASP) (`--tree`, `--human`, `--html`, `--json`) showing every rule, fact, default negation (`NOT`), classical negation (`FALSE`), and constraint that justified an answer.
- **NAF (Negation as Failure, `not`)**: Default negation (`not heritage_waiver(P)`). It succeeds when the solver establishes there is no proof of the inner literal, enabling clean "unless proved otherwise" exception rules.
- **NMR (`$nmr`, Non-Monotonic Rules / Global Integrity Check)**: Automatically appended sub-checks derived from global constraints (`:- Body.` / `false :- Body.`) and odd loops over negation (OLON). Every answer must pass `$nmr` to guarantee global consistency even for predicates outside the main query tree.
- **Non-Monotonic Reasoning**: Reasoning where adding a new fact can *invalidate* a previous conclusion. Example: `lot` is approved by default, until adding `heritage_zone(lot)` triggers `blocked(lot)` unless `heritage_waiver(lot)` is also added.
- **OLON (Odd Loop Over Negation)**: A rule cycle passing through an odd number of default negations (e.g., `p :- not p.`), which has no stable model unless broken by another clause. s(CASP) detects OLONs and compiles them into NMR integrity checks.
- **s(CASP)**: Goal-directed *Constraint Answer Set Programming* (Arias et al., 2018): top-down ASP without grounding, coupled with constraint solvers (like CLP(Q) and disequality `\=`) and automated human-readable justification trees.
- **ssCASP**: The modern 2026 SWI-Prolog re-implementation bundled inside the `scasp` pack (`swipl sscasp` and `library(sscasp/*)`), adding cleaner JSON/HTML output, `--no-nmr`, `--dcc`, and domain declarations.

---

## 3. Constraints & Decision Diagrams

- **BDD (Binary Decision Diagram)**: A compressed Directed Acyclic Graph representing a Boolean function. Identical sub-problems are merged and redundant variable tests are removed, producing a canonical representation useful for policy auditing.
- **CLP (Constraint Logic Programming)**: Logic programming augmented with specialized constraint stores (domains, intervals, linear equations) instead of passive pattern-matching alone.
- **CLP(B) (Boolean Constraints)**: SWI-Prolog's `library(clpb)` solver over `{0, 1}` Boolean variables, backed internally by reduced ordered BDDs.
- **CLP(FD) (Finite Domain Constraints)**: Constraint solving over finite sets of integers (scheduling, timetables, N-queens).
- **CLP(Q) (Rational Linear Constraints)**: SWI-Prolog's `library(clpq)` solver over exact rational numbers (`18`, `3/2`, `5/2`) using linear inequalities (`#>`, `#<`, `#>=`, `#=<`, `#=`, `#<>`), avoiding floating-point rounding drift.
- **Half-Plane / Feasible Polyhedron**: A linear inequality `a*x + b*y <= c` splits a 2D plane into two half-planes; the intersection of all half-planes in a symbolic CLP(Q) answer forms a convex *feasible polygon* (or *polyhedron* in higher dimensions).
- **`sat_count/2`**: A `library(clpb)` predicate that counts the exact number of variable truth assignments satisfying a Boolean constraint without enumerating every row of the truth table.
- **Sutherland-Hodgman Clipping**: A geometric polygon-clipping algorithm (used in [runner.py](file:///c:/dev/prolog-testing/src/rule_viz/runner.py)) that intersects a bounding box sequentially against each half-plane `a*x + b*y <= c` to recover exact feasible corner vertices like `(16, 2.5)` and `(24, 1.5)`.

---

## 4. Domain & Workspace Tooling

- **DAG (Directed Acyclic Graph)**: A graph of nodes and one-way edges containing no directed cycles (such as a reduced BDD).
- **FAR (Floor Area Ratio)**: Urban zoning ratio of total building floor area divided by parcel land area (`Total Floor Area / Lot Area`).
- **H (Building Height)**: Vertical building height in meters, bounded in [permit_rules.pl](file:///c:/dev/prolog-testing/examples/permit_rules.pl) by tier caps (`12 m`, `24 m`) and the massing envelope.
- **Marimo**: A reactive Python notebook environment ([rule_verification_viz.py](file:///c:/dev/prolog-testing/nb/rule_verification_viz.py)) where cells execute automatically in DAG order whenever UI sliders or checkboxes change.
- **Massing Envelope**: A coupled geometric zoning cap (here `H + 8*FAR <= 36`) preventing tall towers from simultaneously claiming maximum footprint density.
- **SVG (`viewBox`)**: Scalable Vector Graphics, a resolution-independent XML vector format. Setting `viewBox="0 0 640 ..."` ensures crisp rendering across high-DPI mobile screens and desktop browsers.
- **SWI-Prolog (`swipl`)**: Open-source Prolog implementation installed locally (`11.0.3`), hosting `scasp`, `sscasp`, `clpb`, `clpq`, and HTTP server libraries.
- **SWISH (SWI-Prolog for SHaring)**: Web-based collaborative Prolog notebook/IDE (`.swinb` files) featuring declarative answer renderers via `:- use_rendering(...)` (`table`, `svgtree`, `graphviz`, `bdd`, `vega`, `c3`).
