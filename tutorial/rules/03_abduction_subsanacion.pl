% Lesson 03 (Rules only): Abduction for Urban Infraction Remediation (Subsanacion)
% Pure assertions and rules -- no queries in this file.
% Run via: tutorial/drivers/03_abduction_subsanacion_runner.pl

:- use_module(library(sscasp)).

#pred infraction(_C, _K) :: '@(C) has infraction: @(K)'.
#pred urban_land(_C) :: '@(C) is on urban land'.
#pred protected_enp(_C) :: '@(C) lies inside a protected natural area (ENP)'.
#pred technical_project(_C) :: 'submit legalization technical project for @(C)'.
#pred municipal_fee_paid(_C) :: 'pay legalization fee for @(C)'.
#pred physical_demolition(_C) :: 'execute physical demolition/restitution for @(C)'.
#pred legality_restored(_C, _Path) :: 'legality restored for @(C) via @(Path)'.

% --- Case facts ---
infraction(case_urban, unlicensed_shed).
infraction(case_enp, unlicensed_shed).

urban_land(case_urban).
protected_enp(case_enp).

% --- Missing actions the solver is allowed to assume ---
#abducible technical_project(_C).
#abducible municipal_fee_paid(_C).
#abducible physical_demolition(_C).

% --- Two mutually exclusive remediation paths ---
% Path 1: Administrative legalization (blocked inside protected ENP).
legality_restored(C, legalization) :-
    infraction(C, _),
    not protected_enp(C),
    technical_project(C),
    municipal_fee_paid(C),
    not physical_demolition(C).

% Path 2: Physical restitution / demolition (always restores legality).
legality_restored(C, restitution) :-
    infraction(C, _),
    physical_demolition(C),
    not technical_project(C).

/** <examples>
?- ? legality_restored(case_urban, Path).
?- ??++ legality_restored(case_urban, Path).
?- ??++ legality_restored(case_enp, Path).
*/
