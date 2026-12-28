% Lesson 04 (Rules only): Continuous CLP(Q) Thresholds (Building Height H and FAR)
% Pure assertions and rules -- no queries in this file.
% Run via: tutorial/drivers/04_permit_clpq_runner.pl

:- use_module(library(sscasp)).

#pred parcel(_P) :: '@(P) is a registered parcel'.
#pred sprinkler_system(_P) :: '@(P) has an approved sprinkler system'.
#pred fire_access(_P) :: '@(P) has compliant fire-truck access'.
#pred heritage_zone(_P) :: '@(P) lies inside a protected heritage zone'.
#pred heritage_waiver(_P) :: '@(P) holds a heritage board waiver'.
#pred structural_defect(_P) :: '@(P) has an unresolved structural defect'.
#pred blocked(_P) :: '@(P) is administratively blocked'.
#pred envelope_ok(_H, _FAR) :: 'height @(H) m and FAR @(FAR) satisfy the massing envelope'.
#pred standard_tier(_H, _FAR) :: 'height @(H) m and FAR @(FAR) fit the standard tier'.
#pred high_rise_tier(_P, _H, _FAR) :: '@(P) at height @(H) m and FAR @(FAR) fits the high-rise tier'.
#pred zoning_ok(_P, _H, _FAR) :: '@(P) satisfies zoning rules at @(H) m and FAR @(FAR)'.
#pred permit_approved(_P, _H, _FAR) :: 'permit for @(P) at @(H) m and FAR @(FAR) is APPROVED'.
#pred -permit_approved(_P, _H, _FAR) :: 'permit for @(P) at @(H) m and FAR @(FAR) is REJECTED'.

% --- Parcel facts (grouped by predicate) ---
parcel(lot_a).
parcel(tower_b).
parcel(heritage_c).
parcel(heritage_d).

sprinkler_system(tower_b).
fire_access(tower_b).

heritage_zone(heritage_c).
heritage_zone(heritage_d).
heritage_waiver(heritage_d).

% --- Continuous CLP(Q) compliance rules ---
envelope_ok(H, FAR) :-
    H #> 0,
    FAR #> 0,
    H + 8*FAR #=< 36.

standard_tier(H, FAR) :-
    H #> 0,
    H #=< 12,
    FAR #> 0,
    FAR #=< 3/2.

high_rise_tier(P, H, FAR) :-
    H #> 12,
    H #=< 24,
    FAR #> 0,
    FAR #=< 5/2,
    sprinkler_system(P),
    fire_access(P).

zoning_ok(P, H, FAR) :-
    parcel(P),
    standard_tier(H, FAR),
    envelope_ok(H, FAR).

zoning_ok(P, H, FAR) :-
    parcel(P),
    high_rise_tier(P, H, FAR),
    envelope_ok(H, FAR).

% --- Non-monotonic exceptions ---
blocked(P) :-
    heritage_zone(P),
    not heritage_waiver(P).

blocked(P) :-
    structural_defect(P).

% --- Approval and Classical Negation ---
permit_approved(P, H, FAR) :-
    zoning_ok(P, H, FAR),
    not blocked(P).

-permit_approved(P, H, FAR) :-
    parcel(P),
    blocked(P),
    H #> 0,
    FAR #> 0.

-permit_approved(P, H, FAR) :-
    parcel(P),
    H #> 24,
    FAR #> 0.

-permit_approved(P, H, FAR) :-
    parcel(P),
    H #> 0,
    FAR #> 0,
    H + 8*FAR #> 36.

/** <examples>
?- ? permit_approved(tower_b, 18, 2).
?- ? permit_approved(tower_b, H, FAR).
?- ??++ -permit_approved(heritage_c, 10, 1).
?- ? permit_approved(heritage_d, H, FAR).
*/
