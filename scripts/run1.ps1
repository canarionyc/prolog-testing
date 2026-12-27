# CLI smoke test -> outputs [vincent,marcellus]
swipl -q -l playground/swish-examples/kb.pl -g "findall(X, loves(X, mia), L), writeln(L)" -t halt

# Visual step-by-step debugger (great for learning SLD resolution)
swipl-win -l playground/swish-examples/kb.pl
# Then type:  ?- gtrace, jealous(X, Y).