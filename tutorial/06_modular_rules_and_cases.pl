% Lesson 06: Embedded SWI-Prolog + library(scasp) (Static Rules vs Case Data)
%
% Unlike Lessons 01-05 (standalone CLI files for `swipl sscasp`), this file
% uses EMBEDDED mode -- the same pattern used by SWISH, http.pl, and PAS_server.pl.
%
% Key syntax differences in embedded mode:
%   1. Load `:- use_module(library(scasp)).`
%   2. Write global constraints as `false :- Body.` (NOT bare `:- Body.`).
%   3. Call `scasp(Goal)` or `scasp(Goal, Options)` from normal Prolog code.
%
% Run:
%   swipl -Dsscasp -q -l tutorial/06_modular_rules_and_cases.pl -g demo -t halt

:- use_module(library(scasp)).

% =====================================================================
% Layer 1: Static regulatory rules (reusable across all parcels)
% =====================================================================

can_grant_license(Parcel) :-
    land_class(Parcel, urban),
    project_filed(Parcel),
    not pending_sanction(Parcel).

-can_grant_license(Parcel) :-
    land_class(Parcel, rustico_protegido).

% Global constraint (embedded syntax: `false :- Body.`).
false :-
    can_grant_license(Parcel),
    pending_sanction(Parcel).

% =====================================================================
% Layer 2: Dynamic / per-case parcel facts (grouped by predicate)
% =====================================================================

land_class(parcel_101, urban).
land_class(parcel_202, urban).
land_class(parcel_303, rustico_protegido).

project_filed(parcel_101).
project_filed(parcel_202).
project_filed(parcel_303).

pending_sanction(parcel_202).

% =====================================================================
% Layer 3: Prolog driver predicate
% =====================================================================

demo :-
    findall(P, scasp(can_grant_license(P)), Granted),
    findall(P, scasp(-can_grant_license(P)), Refused),
    format('Granted licenses: ~w~n', [Granted]),
    format('Explicitly refused: ~w~n', [Refused]).
