% Lesson 05: Continuous Time, Deadlines, and Prescription (Event Calculus style)
% Standalone s(CASP) file for `swipl sscasp`.
%
% Models a simplified 4-year statutory prescription clock over continuous time:
%   - Prescribed if > 4 years elapsed, NOT in a protected ENP, and NO inspection
%     notice interrupted the clock between completion (Tdone) and now (Tnow).
%
% Run:
%   swipl sscasp -s 0 --tree --no-nmr --human tutorial/05_deadlines_event_calculus.pl
%   swipl sscasp -s 0 --tree --no-nmr --human --query="-prescribed(lot_enp, 2026)" tutorial/05_deadlines_event_calculus.pl
%   swipl sscasp -s 0 --tree --no-nmr --human --query="-prescribed(lot_inspected, 2026)" tutorial/05_deadlines_event_calculus.pl

#pred works_completed(Lot, T) :: 'unauthorized works on @(Lot) completed at year @(T)'.
#pred happens(inspection_notice, Lot, T) :: 'inspection notice served on @(Lot) at year @(T)'.
#pred protected_enp(Lot) :: '@(Lot) lies inside a protected ENP zone (non-prescriptible)'.
#pred interrupted(Lot, T1, T2) :: 'prescription clock for @(Lot) was interrupted between @(T1) and @(T2)'.
#pred prescribed(Lot, Tnow) :: 'infraction on @(Lot) is PRESCRIBED at year @(Tnow)'.
#pred -prescribed(Lot, Tnow) :: 'infraction on @(Lot) is NOT prescribed at year @(Tnow)'.

% --- Facts ---
works_completed(lot_clean, 2020).

works_completed(lot_inspected, 2020).
happens(inspection_notice, lot_inspected, 2023).

works_completed(lot_enp, 2020).
protected_enp(lot_enp).

% --- Continuous-time interruption rule ---
interrupted(Lot, T1, T2) :-
    happens(inspection_notice, Lot, T),
    T1 #< T,
    T #=< T2.

% --- Prescription vs. Explicit Non-Prescription ---
prescribed(Lot, Tnow) :-
    works_completed(Lot, Tdone),
    Tnow - Tdone #> 4,
    not protected_enp(Lot),
    not interrupted(Lot, Tdone, Tnow).

-prescribed(Lot, Tnow) :-
    works_completed(Lot, Tdone),
    Tnow #>= Tdone,
    protected_enp(Lot).

-prescribed(Lot, Tnow) :-
    works_completed(Lot, Tdone),
    Tnow #>= Tdone,
    interrupted(Lot, Tdone, Tnow).

% Symbolic query: for what years Tnow is lot_clean prescribed?
% Expected: Tnow > 2024.
?- prescribed(lot_clean, Tnow).
