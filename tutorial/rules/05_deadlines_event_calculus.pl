% Lesson 05 (Rules only): Continuous Time, Deadlines, and Prescription
% Pure assertions and rules -- no queries in this file.
% Run via: tutorial/drivers/05_deadlines_event_calculus_runner.pl

:- use_module(library(sscasp)).

#pred works_completed(_Lot, _T) :: 'unauthorized works on @(Lot) completed at year @(T)'.
#pred happens(inspection_notice, _Lot, _T) :: 'inspection notice served on @(Lot) at year @(T)'.
#pred protected_enp(_Lot) :: '@(Lot) lies inside a protected ENP zone (non-prescriptible)'.
#pred interrupted(_Lot, _T1, _T2) :: 'prescription clock for @(Lot) was interrupted between @(T1) and @(T2)'.
#pred prescribed(_Lot, _Tnow) :: 'infraction on @(Lot) is PRESCRIBED at year @(Tnow)'.
#pred -prescribed(_Lot, _Tnow) :: 'infraction on @(Lot) is NOT prescribed at year @(Tnow)'.

% --- Facts (grouped by predicate) ---
works_completed(lot_clean, 2020).
works_completed(lot_inspected, 2020).
works_completed(lot_enp, 2020).

happens(inspection_notice, lot_inspected, 2023).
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

/** <examples>
?- ? prescribed(lot_clean, Tnow).
?- ??++ prescribed(lot_clean, Tnow).
?- ??++ -prescribed(lot_enp, 2026).
?- ??++ -prescribed(lot_inspected, 2026).
*/
