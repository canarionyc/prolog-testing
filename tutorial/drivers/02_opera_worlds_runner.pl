% Lesson 02 Runner: Queries for tutorial/rules/02_opera_worlds.pl
%
% Run from command line:
%   swipl -q -l tutorial/drivers/02_opera_worlds_runner.pl -g run -t halt
%
% Or open in REPL:
%   ?- run.
%   ?- ? opera(D).
%   ?- ??++ home(D).

:- use_module(library(sscasp)).
:- ensure_loaded('../rules/02_opera_worlds.pl').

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
    show_answers('Query 1: Which days can we go to the opera?', opera(_D)),
    show_answers('Query 2: Which days must we stay home?', home(_H)).
