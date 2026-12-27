% Lesson 02: Even Negation Cycles, Competing Worlds, and Global Constraints
% Standalone s(CASP) file for `swipl sscasp`.
%
% Adapted from the Opera example in playground/swish-examples/scasp.swinb
% and playground/scasp/swish_scasp_tutorial.pl.
%
% Notice standalone syntax: global integrity constraints are headless `:- Body.`
% (In embedded/SWISH files, write `false :- Body.` instead.)
%
% Run:
%   swipl sscasp -s 0 --tree --human tutorial/02_opera_worlds.pl
%   swipl sscasp -s 0 --tree --human --query="home(D)" tutorial/02_opera_worlds.pl

#pred opera(D) :: 'goes to the opera on @(D)'.
#pred home(D) :: 'stays home on @(D)'.
#pred baby(D) :: 'has to babysit on @(D)'.

% --- Even loop over negation: two competing consistent worlds ---
% Without extra constraints, each day D can consistently be either opera OR home.
opera(D) :- not home(D).
home(D) :- not opera(D).

% --- Facts ---
home(monday).
baby(tuesday).

% --- Global integrity constraint (hard ban) ---
% You may NEVER go to the opera on a day you have to babysit.
:- baby(D), opera(D).

% Expected: D not in [monday, tuesday] (symbolic disequality, no grounding).
?- opera(D).
