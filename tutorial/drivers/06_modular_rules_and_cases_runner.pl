% Lesson 06 Runner: Queries for tutorial/rules/06_modular_rules_and_cases.pl
%
% Run from command line:
%   swipl -q -l tutorial/drivers/06_modular_rules_and_cases_runner.pl -g run -t halt
%
% Or open in REPL:
%   ?- run.
%   ?- ??++ can_grant_license(P).
%   ?- ??++ -can_grant_license(P).

:- use_module(library(sscasp)).
:- ensure_loaded('../rules/06_modular_rules_and_cases.pl').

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
    show_answers('Query 1: Parcels eligible for a license', can_grant_license(_P1)),
    show_answers('Query 2: Parcels explicitly refused a license', -can_grant_license(_P2)).
