% Lesson 03: Abduction for Urban Infraction Remediation (Subsanacion)
% Standalone s(CASP) file for `swipl sscasp`.
%
% Uses `#abducible` predicates to let the solver hypothesize missing
% documents, fees, or physical actions required to restore legality.
%
% Run:
%   swipl sscasp -s 0 --tree --human tutorial/03_abduction_subsanacion.pl
%   swipl sscasp -s 0 --tree --human --query="legality_restored(case_enp, Path)" tutorial/03_abduction_subsanacion.pl

#pred infraction(C, K) :: '@(C) has infraction: @(K)'.
#pred urban_land(C) :: '@(C) is on urban land'.
#pred protected_enp(C) :: '@(C) lies inside a protected natural area (ENP)'.
#pred technical_project(C) :: 'submit legalization technical project for @(C)'.
#pred municipal_fee_paid(C) :: 'pay legalization fee for @(C)'.
#pred physical_demolition(C) :: 'execute physical demolition/restitution for @(C)'.
#pred legality_restored(C, Path) :: 'legality restored for @(C) via @(Path)'.

% --- Case facts ---
infraction(case_urban, unlicensed_shed).
urban_land(case_urban).

infraction(case_enp, unlicensed_shed).
protected_enp(case_enp).

% --- Missing actions the solver is allowed to assume ---
#abducible technical_project(C).
#abducible municipal_fee_paid(C).
#abducible physical_demolition(C).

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

% Default query: what remediation paths restore legality for case_urban?
% Expected:
%   Answer 1: Path = legalization (assumes technical_project + municipal_fee_paid)
%   Answer 2: Path = restitution  (assumes physical_demolition)
% For case_enp, only Path = restitution is permitted.
?- legality_restored(case_urban, Path).
