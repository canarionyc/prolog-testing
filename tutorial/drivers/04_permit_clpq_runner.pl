% Lesson 04 Runner: Queries for tutorial/rules/04_permit_clpq.pl
%
% Run from command line:
%   swipl -q -l tutorial/drivers/04_permit_clpq_runner.pl -g run -t halt
%
% Or open in REPL:
%   ?- run.
%   ?- ? permit_approved(tower_b, H, FAR).
%   ?- ??++ -permit_approved(heritage_c, 10, 1).

:- use_module(library(sscasp)).
:- ensure_loaded('../rules/04_permit_clpq.pl').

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
    show_answers('Query 1: Symbolic CLP(Q) approval regions for tower_b', permit_approved(tower_b, _H, _FAR)),
    show_answers('Query 2: Classical rejection for heritage_c (10 m, FAR 1)', -permit_approved(heritage_c, 10, 1)).
