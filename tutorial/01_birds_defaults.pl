% Lesson 01: Defaults, Exceptions, Two Negations, and Counter-Exceptions
% Standalone s(CASP) file for `swipl sscasp` (do NOT mix with use_module(library(scasp))).
%
% Adapted from playground/scasp/examples/birds.pl plus the `hero` counter-exception.
%
% Run:
%   swipl sscasp -s 0 --tree --human tutorial/01_birds_defaults.pl
%   swipl sscasp -s 0 --tree --human --no-nmr --query="-flies(X)" tutorial/01_birds_defaults.pl
%   swipl sscasp -s 0 --tree --human --html=output/01_birds.html tutorial/01_birds_defaults.pl

#pred penguin(X) :: '@(X) is a penguin'.
#pred wounded_bird(X) :: '@(X) is a wounded bird'.
#pred can_overcome_wound(X) :: '@(X) can overcome its wound'.
#pred bird(X) :: '@(X) is a bird'.
#pred ab(X) :: '@(X) is an abnormal exception'.
#pred flies(X) :: '@(X) can fly'.
#pred -flies(X) :: '@(X) cannot fly'.

% --- Facts ---
penguin(sam).
wounded_bird(john).
wounded_bird(hero).
can_overcome_wound(hero).
bird(tweety).

% --- Subtypes ---
bird(X) :- penguin(X).
bird(X) :- wounded_bird(X).

% --- Exceptions (Rule -> Exception -> Counter-Exception) ---
% Why NOT just add `flies(hero).`?
% Adding `flies(hero).` directly causes a classical contradiction with
% `-flies(hero)` derived from `ab(hero)` via `wounded_bird(hero)`, so the
% global NMR consistency check fails and returns NO MODELS at all.
% Instead, make the wounded_bird exception defeasible with `not`:
ab(X) :- penguin(X).
ab(X) :- wounded_bird(X), not can_overcome_wound(X).

% --- Default rule (NAF `not`) and explicit prohibition (classical `-`) ---
flies(X) :- bird(X), not ab(X).

-flies(X) :- ab(X).
-flies(X) :- -bird(X).

% --- Explicit closed-world assumptions ---
-wounded_bird(X) :- not wounded_bird(X).
-bird(X) :- not bird(X).
-penguin(X) :- not penguin(X).
-ab(X) :- not ab(X).

% Expected: X = tweety ; X = hero.
?- flies(X).
