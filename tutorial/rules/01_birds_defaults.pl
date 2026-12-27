% Lesson 01 (Rules only): Defaults, Exceptions, Two Negations, and Counter-Exceptions
% Pure assertions and rules -- no queries in this file.
% Run via: tutorial/drivers/01_birds_defaults_runner.pl

:- use_module(library(sscasp)).

#pred penguin(_X) :: '@(X) is a penguin'.
#pred wounded_bird(_X) :: '@(X) is a wounded bird'.
#pred can_overcome_wound(_X) :: '@(X) can overcome its wound'.
#pred bird(_X) :: '@(X) is a bird'.
#pred ab(_X) :: '@(X) is an abnormal exception'.
#pred flies(_X) :: '@(X) can fly'.
#pred -flies(_X) :: '@(X) cannot fly'.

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
