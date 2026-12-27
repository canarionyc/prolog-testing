% Lesson 03 Runner: Queries for tutorial/rules/03_abduction_subsanacion.pl
%
% Run from command line:
%   swipl -q -l tutorial/drivers/03_abduction_subsanacion_runner.pl -g run -t halt
%
% Or open in REPL:
%   ?- run.
%   ?- ??++ legality_restored(case_urban, Path).
%   ?- ??++ legality_restored(case_enp, Path).

:- use_module(library(sscasp)).
:- ensure_loaded('../rules/03_abduction_subsanacion.pl').

show_answers(Title, Goal) :-
    format('~n--- ~w ---~n', [Title]),
    forall(
        scasp(Goal, [model(M), tree(T), annotations(A)]),
        (   scasp_readable(answer(Goal, M, T), answer(RQ, _, RT)),
            portray_justification(RT, [readable(true), human(true), annotations(A), nmr(false)]),
            nl,
            format('=> ~w~n~n', [RQ])
        )
    ).

run :-
    show_answers('Query 1: Remediation paths for case_urban (2 paths)', legality_restored(case_urban, _P1)),
    show_answers('Query 2: Remediation paths for case_enp (restitution only)', legality_restored(case_enp, _P2)).
