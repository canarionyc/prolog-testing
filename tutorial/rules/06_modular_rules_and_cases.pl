% Lesson 06 (Rules only): Modular Static Rules vs. Case Facts
% Pure assertions and rules -- no queries in this file.
% Run via: tutorial/drivers/06_modular_rules_and_cases_runner.pl

:- use_module(library(sscasp)).

#pred land_class(_Parcel, _Class) :: '@(Parcel) is classified as @(Class)'.
#pred project_filed(_Parcel) :: 'technical project has been filed for @(Parcel)'.
#pred pending_sanction(_Parcel) :: '@(Parcel) has a pending sanction procedure'.
#pred can_grant_license(_Parcel) :: 'license CAN be granted for @(Parcel)'.
#pred -can_grant_license(_Parcel) :: 'license is REFUSED for @(Parcel)'.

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

/** <examples>
?- ? can_grant_license(P).
?- ??++ can_grant_license(P).
?- ??++ -can_grant_license(P).
*/
