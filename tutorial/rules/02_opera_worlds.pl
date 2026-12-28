% Lesson 02 (Rules only): Even Negation Cycles, Competing Worlds, and Global Constraints
% Pure assertions and rules -- no queries in this file.
% Run via: tutorial/drivers/02_opera_worlds_runner.pl

:- use_module(library(sscasp)).

#pred opera(_D) :: 'goes to the opera on @(D)'.
#pred home(_D) :: 'stays home on @(D)'.
#pred baby(_D) :: 'has to babysit on @(D)'.

% --- Even loop over negation: two competing consistent worlds ---
% Without extra constraints, each day D can consistently be either opera OR home.
opera(D) :- not home(D).
home(D) :- not opera(D).

% --- Facts ---
home(monday).
baby(tuesday).

% --- Global integrity constraint (hard ban, embedded syntax: `false :- Body.`) ---
% You may NEVER go to the opera on a day you have to babysit.
false :- baby(D), opera(D).

/** <examples>
?- ? opera(D).
?- ??++ opera(D).
?- ? home(D).
*/
