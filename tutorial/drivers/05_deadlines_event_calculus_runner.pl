% Lesson 05 Runner: Queries for tutorial/rules/05_deadlines_event_calculus.pl
%
% Run from command line:
%   swipl -q -l tutorial/drivers/05_deadlines_event_calculus_runner.pl -g run -t halt
%
% Or open in REPL:
%   ?- run.
%   ?- ??++ prescribed(lot_clean, Tnow).
%   ?- ??++ -prescribed(lot_enp, 2026).

:- use_module(library(sscasp)).
:- ensure_loaded('../rules/05_deadlines_event_calculus.pl').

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
    show_answers('Query 1: When is lot_clean prescribed? (Tnow > 2024)', prescribed(lot_clean, _T1)),
    show_answers('Query 2: Is lot_enp non-prescriptible in 2026?', -prescribed(lot_enp, 2026)),
    show_answers('Query 3: Was lot_inspected interrupted in 2023?', -prescribed(lot_inspected, 2026)).
