% Lesson 01 Runner: Queries for tutorial/rules/01_birds_defaults.pl
%
% Run from command line:
%   swipl -q -l tutorial/drivers/01_birds_defaults_runner.pl -g run -t halt
%
% Or open in REPL (Ctrl+Shift+P -> Open Active File in REPL):
%   ?- run.
%   ?- ??++ flies(X).
%   ?- ? -flies(X).

:- use_module(library(sscasp)).
:- ensure_loaded('../rules/01_birds_defaults.pl').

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
    show_answers('Query 1: Who can fly? (tweety and hero)', flies(_X)),
    show_answers('Query 2: Who cannot fly? (sam, john, and everyone else)', -flies(_Y)).
