# High-Level Merits & Trade-Offs of Rule and Verification Engines

Why does the world need **both** Lean 4 and s(CASP) / Prolog / SMT / Business Rule Engines? Because "rule verification" splits into **two fundamentally different engineering problems**:

1. **Verifying a concrete case against a rulebook** (*"Does parcel `tower_b` at `H=18 m, FAR=2.0` comply, or if not, which clause blocks it?"*)
2. **Verifying the rulebook itself** (*"Can two clauses ever contradict each other for ANY possible building?"* or *"Does this mathematical theorem hold for all real numbers `x`?"*)

---

## 1. Landscape of Six Engine Families

### A. Business Rule Engines (Drools / RETE, Open Policy Agent / Rego)
- **What they are**: Forward-chaining production rules (`when ... then ...`) or JSON-policy evaluators designed for high-throughput microservices and enterprise workflows.
- **Merits**: Fast incremental evaluation over thousands of streaming business events; familiar DevOps/JSON integration (Kubernetes admission control, pricing, fraud flags).
- **Blind spots**: Weak handling of mutual recursion, negation cycles, and continuous symbolic constraints (`H + 8*FAR <= 36` solved *without* concrete numbers); conflict resolution depends heavily on rule priority/salience rather than declarative semantics.

### B. Standard Prolog + CLP(B) / CLP(Q)
- **What it is**: Backward-chaining logic programming (SLD resolution) coupled with Boolean BDDs and exact rational linear constraints.
- **Merits**: Expressive recursive queries, exact rational arithmetic without floating-point errors, symbolic search over unbound variables (`H`, `FAR`), and compact Boolean BDD analysis (`sat_count/2`).
- **Blind spots**: Negation is strictly *failure-to-prove* (`\+`), meaning you cannot easily separate *"unknown/unproven"* from *"explicitly prohibited"* (`-permit_approved`), and naive cyclic rules can loop unless carefully structured or tabled.

### C. Grounded Answer Set Programming (Clingo / DLV)
- **What it is**: Declarative logic under *stable model semantics* compiled down to propositional SAT/ASP solving via full grounding.
- **Merits**: Exceptional combinatorial power for scheduling, configuration, graph coloring, routing, and multi-objective discrete optimization (`#minimize` / `#maximize`).
- **Blind spots**: Must *ground* every variable into finite constants upfront. Continuous real/rational formulas (`H + 8*FAR <= 36`) cannot be grounded cleanly without discretizing, and explanations are usually flat answer sets rather than top-down proof trees.

### D. Goal-Directed Constraint ASP (s(CASP) / ssCASP)
- **What it is**: Top-down ASP without grounding, combining non-monotonic stable-model semantics (`not` + `-`) with CLP(Q) constraints and dual-rule constructive negation.
- **Merits**:
  - **Built for regulations & legal/building codes**: Rules naturally read as *"X is allowed if zoning holds, UNLESS blocked, where blocked unless waived."*
  - **Two distinct negations**: Distinguishes lack of evidence (`not`) from explicit code violation (`-`).
  - **Continuous + symbolic**: Solves real/rational inequalities directly for unbound variables (`H`, `FAR`) without discretization.
  - **Auditability by construction**: Produces human-readable, collapsible proof trees explaining both approvals and rejections.
- **Blind spots**: Slower than Clingo on massive NP-hard discrete search/optimization problems; heavy continuous NMR checks can grow large if not scoped carefully with `--no-nmr`, `--dcc`, or domain bounds.

### E. SMT Solvers (Z3, CVC5)
- **What they are**: Fully automatic SAT + theory engines (linear/non-linear arithmetic, bit-vectors, arrays, quantifiers).
- **Merits**: Unmatched at finding *edge-case counterexamples* across millions of combinations or checking rule-table consistency automatically (*"Does there exist any `(H, FAR)` where BOTH `permit_approved` and `-permit_approved` hold?"*).
- **Blind spots**: Great at producing a counterexample witness or `unsat` core, but weak at human-readable regulatory justification trees or intuitive non-monotonic defaults (`not`).

### F. Interactive Theorem Provers (Lean 4, Coq, Isabelle)
- **What they are**: Proof assistants built on dependent type theory with a tiny, mathematically trusted proof kernel.
- **Merits**: Highest possible assurance. Proves universal properties (`forall H FAR, ...`) over infinite domains, induction, and real analysis (why Lean 4 is dominating mathematical formalization and safety-critical verification).
- **Blind spots**: High modeling cost and proof engineering effort; overkill for day-to-day municipal/enterprise rulebooks that change every legislative cycle.

---

## 2. Strategic Summary Matrix

| Engine Family | Best Question It Answers | Continuous Numbers | Native Proof Tree | Handles Exceptions (`not` vs `-`) |
| :--- | :--- | :--- | :--- | :--- |
| **RETE / OPA** | *"Does this JSON payload pass today's policy?"* | Point evaluation only | Trace logs | Manual priorities |
| **Prolog + CLP** | *"What symbolic constraints satisfy my rules?"* | Yes (`CLP(Q)` / `CLP(R)`) | Call trace | `not` only (CWA) |
| **Clingo (ASP)** | *"What is the optimal discrete configuration?"* | Discretized only | Minimal (flat models) | `not` + `-` |
| **s(CASP) / ssCASP** | *"Why is this case approved/rejected, and over what continuous region?"* | Yes (`CLP(Q)` native) | **Yes (HTML / JSON / NL)** | **Yes (native)** |
| **SMT (Z3)** | *"Can these two rules ever contradict or leave a gap?"* | Yes (mixed theories) | Counterexample / UNSAT core | Manual encoding |
| **Lean 4** | *"Is this universal postulate mathematically true forever?"* | Yes (formal reals) | Kernel proof term | Constructive / classical |

---

## 3. How They Combine in Practice (3-Layer Verification Stack)

For real-world engineering codes (building permits, urban planning, structural norms like Eurocode/CTE, or medical guidelines):

1. **Layer 1 -- Meta-Verification (SMT / Lean 4 at rulebook authoring time)**:
   Prove meta-properties *about* the regulation itself: zero dead rules, zero contradictory approvals/rejections, and mathematical soundness of core formulas.
2. **Layer 2 -- Operational Audit & Compliance (s(CASP) / ssCASP at runtime)**:
   Evaluate concrete parcels or symbolic parameter envelopes, producing auditable human-language justification trees (`--html`, `--json`) and visual compliance polyhedra for architects, engineers, and regulators.
3. **Layer 3 -- Generative Design & Optimization (Clingo / CLP / Grasshopper)**:
   Search across thousands of candidate floorplans or structural layouts to pick the *best* compliant design inside Layer 2's feasible space.

See [glossary.md](file:///c:/dev/prolog-testing/md/glossary.md) for terminology and [tutorial_rule_verification_viz.md](file:///c:/dev/prolog-testing/md/tutorial_rule_verification_viz.md) for the hands-on pipeline.
