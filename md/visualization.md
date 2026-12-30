Analyzed start_swish.pl:L1-68
Ran inspect SWISH renderers and example folders
Used tool: exit_plan_mode
Edited start_swish.pl
Ran verify start_swish.pl syntax and ASCII

### 1. SWISH Examples menu cleaned up
Removed `tutorial/queries` and `tutorial/drivers` from [start_swish.pl](file:///c:/dev/prolog-testing/scripts/start_swish.pl#L25-L26) so only `tutorial/rules` and `examples` are merged alongside SWISH's built-in examples.
- The files inside `tutorial/queries/` and `tutorial/drivers/` remain untouched on disk so `tutorial/run_tutorial.ps1` and VS Code tasks keep working.
- Verified `start_swish.pl` parses cleanly (`SYNTAX_OK`, `nonAscii=0`) with only those two `example` search paths.
- Restart SWISH (`Ctrl+C`, then `swipl scripts/start_swish.pl`) to pick up the updated menu.

---

### 2. Visualizing rule bases beyond proof trees and Venn diagrams

**Quick way to cut `s(CASP)` output noise right now**  
Most of the bulk in [01_birds_defaults.pl](file:///c:/dev/prolog-testing/tutorial/rules/01_birds_defaults.pl) comes from its 4 explicit closed-world rules (`-pred(X) :- not pred(X).`), which generate negated literals and NMR checks for every entity in the model. You can trim the model output with `#show flies/1, -flies/1.` and choose `?` (minimal answer) vs. `??++` (expanded justification).

**Why Venn / Euler diagrams hit a wall**  
They show static set inclusion well (`penguin` inside `bird`), but break down on:
- **Defeasible overrides & counter-exceptions** (e.g., `wounded_bird` blocks `flies`, then `can_overcome_wound` restores it for `hero`),
- **Relational or numeric constraints** (e.g., `H + 8*FAR <= 36` or continuous time), and
- **More than 3–4 overlapping predicates** (circles become unreadable).

**State of the art today**
1. **Defeasible Argumentation / Attack-Support Graphs** (Dung/BAF, *Carneades*, *ArgVu*, *OVA+*)  
   Green *support* edges and red *attack/undercut* edges collapse the entire birds rule base into ~5 nodes (`bird -> flies`, `penguin -> ab -| flies`, `wounded_bird -> ab`, `can_overcome_wound -| ab`). This is the dominant visual model in Computational Law / Rules as Code.
2. **DMN (Decision Model and Notation: DRD + Decision Tables) & Reduced Ordered BDDs**  
   The OMG industry standard for regulatory/business rules: a high-level Decision Requirements Diagram paired with compact priority/first-hit tables. Reduced Ordered BDDs compress boolean logic into minimal DAGs without duplicated branches.
3. **UpSet Plots & Case-Outcome Matrices / Concept Lattices (FCA)**  
   The modern replacement for Venn diagrams beyond 3–4 sets: a dot-matrix showing which combinations of properties are active for each case, aligned with the resulting verdict column.
4. **Deduplicated Proof DAGs & Geometric Feasible-Region Plots** (*xASP2*, *Clingraph*, `CLP(Q)` polytopes)  
   Collapse repeated proof subtrees into shared DAG nodes, and plot continuous numeric/time constraints directly as shaded regions rather than long constraint lists.

**Available natively in local SWISH today**  
`C:\repos\swish-master\lib\render` already includes `graphviz` (attack/support & dependency DAGs), `table` (entity x verdict matrices), `bdd` (binary decision diagrams), and `vega` / `c3` (charts and regions). If you'd like, I can add a live `graphviz` argumentation graph or `table` verdict matrix directly to [01_birds_defaults.pl](file:///c:/dev/prolog-testing/tutorial/rules/01_birds_defaults.pl).