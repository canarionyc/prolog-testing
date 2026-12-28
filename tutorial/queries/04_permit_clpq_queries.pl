% Lesson 04 Queries (SWISH IDE): loads pure rules from tutorial/rules/04_permit_clpq.pl
% Open in SWISH and click the "Examples" dropdown next to the Run! button.

:- include(example('04_permit_clpq.pl')).

/** <examples>
?- ? permit_approved(tower_b, 18, 2).
?- ? permit_approved(tower_b, H, FAR).
?- ??++ -permit_approved(heritage_c, 10, 1).
?- ? permit_approved(heritage_d, H, FAR).
*/
