% Lesson 04: Continuous CLP(Q) Thresholds (Building Height H and FAR)
% Standalone s(CASP) file for `swipl sscasp`.
%
% Self-contained tutorial version of examples/permit_rules.pl.
% Here the default query leaves H and FAR unbound so s(CASP) returns BOTH
% exact continuous feasible regions (standard tier + high-rise tier).
%
% Run:
%   swipl sscasp -s 0 --tree --no-nmr tutorial/04_permit_clpq.pl
%   swipl sscasp -s 0 --tree --no-nmr --json=- tutorial/04_permit_clpq.pl
%   swipl sscasp -s 1 --tree --human --no-nmr --query="-permit_approved(heritage_c, 10, 1)" tutorial/04_permit_clpq.pl

#pred parcel(P) :: '@(P) is a registered parcel'.
#pred sprinkler_system(P) :: '@(P) has an approved sprinkler system'.
#pred fire_access(P) :: '@(P) has compliant fire-truck access'.
#pred heritage_zone(P) :: '@(P) lies inside a protected heritage zone'.
#pred heritage_waiver(P) :: '@(P) holds a heritage board waiver'.
#pred structural_defect(P) :: '@(P) has an unresolved structural defect'.
#pred blocked(P) :: '@(P) is administratively blocked'.
#pred envelope_ok(H, FAR) :: 'height @(H) m and FAR @(FAR) satisfy the massing envelope'.
#pred standard_tier(H, FAR) :: 'height @(H) m and FAR @(FAR) fit the standard tier'.
#pred high_rise_tier(P, H, FAR) :: '@(P) at height @(H) m and FAR @(FAR) fits the high-rise tier'.
#pred zoning_ok(P, H, FAR) :: '@(P) satisfies zoning rules at @(H) m and FAR @(FAR)'.
#pred permit_approved(P, H, FAR) :: 'permit for @(P) at @(H) m and FAR @(FAR) is APPROVED'.
#pred -permit_approved(P, H, FAR) :: 'permit for @(P) at @(H) m and FAR @(FAR) is REJECTED'.

% --- Parcel facts ---
parcel(lot_a).

parcel(tower_b).
sprinkler_system(tower_b).
fire_access(tower_b).

parcel(heritage_c).
heritage_zone(heritage_c).

parcel(heritage_d).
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

% Symbolic default query: returns 2 continuous CLP(Q) compliance tiers.
?- permit_approved(tower_b, H, FAR).
