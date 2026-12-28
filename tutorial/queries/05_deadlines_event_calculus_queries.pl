% Lesson 05 Queries (SWISH IDE): loads pure rules from tutorial/rules/05_deadlines_event_calculus.pl
% Open in SWISH and click the "Examples" dropdown next to the Run! button.

:- include(example('05_deadlines_event_calculus.pl')).

/** <examples>
?- ? prescribed(lot_clean, Tnow).
?- ??++ prescribed(lot_clean, Tnow).
?- ??++ -prescribed(lot_enp, 2026).
?- ??++ -prescribed(lot_inspected, 2026).
*/
