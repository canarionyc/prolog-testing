% Lesson 01 (Rules only): Defaults, Exceptions, Two Negations, and Counter-Exceptions
% Pure assertions and rules -- no queries in this file.
% Run via: tutorial/drivers/01_birds_defaults_runner.pl

:- use_module(library(sscasp)).

:- if(current_predicate(swish_render:use_rendering/1)).
:- use_rendering(graphviz).
:- use_rendering(table,
                 [ header(verdict('Entity', 'Bird', 'Penguin', 'Wounded',
                                  'Overcomes', 'Abnormal', 'Verdict', 'Basis'))
                 ]).
:- endif.

#pred penguin(_X) :: '@(X) is a penguin'.
#pred wounded_bird(_X) :: '@(X) is a wounded bird'.
#pred can_overcome_wound(_X) :: '@(X) can overcome its wound'.
#pred bird(_X) :: '@(X) is a bird'.
#pred ab(_X) :: '@(X) is an abnormal exception'.
#pred flies(_X) :: '@(X) can fly'.
#pred -flies(_X) :: '@(X) cannot fly'.

% --- Facts ---
penguin(sam).
wounded_bird(john).
wounded_bird(hero).
can_overcome_wound(hero).
bird(tweety).

% --- Subtypes ---
bird(X) :- penguin(X).
bird(X) :- wounded_bird(X).

% --- Exceptions (Rule -> Exception -> Counter-Exception) ---
% Why NOT just add `flies(hero).`?
% Adding `flies(hero).` directly causes a classical contradiction with
% `-flies(hero)` derived from `ab(hero)` via `wounded_bird(hero)`, so the
% global NMR consistency check fails and returns NO MODELS at all.
% Instead, make the wounded_bird exception defeasible with `not`:
ab(X) :- penguin(X).
ab(X) :- wounded_bird(X), not can_overcome_wound(X).

% --- Default rule (NAF `not`) and explicit prohibition (classical `-`) ---
flies(X) :- bird(X), not ab(X).

-flies(X) :- ab(X).
-flies(X) :- -bird(X).

% --- Explicit closed-world assumptions ---
-wounded_bird(X) :- not wounded_bird(X).
-bird(X) :- not bird(X).
-penguin(X) :- not penguin(X).
-ab(X) :- not ab(X).

% =====================================================================
% Live SWISH Visualizations: Verdict Matrix & Argumentation Graphs
% =====================================================================

% Probe s(CASP) truth via double negation so b_setval(scasp_answer, ...)
% is undone on backtrack and never leaks a stray proof block in SWISH.
scasp_holds(Goal) :-
    \+ \+ scasp(Goal, []).

known_entities(Entities) :-
    findall(E,
            ( penguin(E)
            ; wounded_bird(E)
            ; can_overcome_wound(E)
            ; bird(E)
            ),
            Raw),
    sort(Raw, Entities).

yes_no(Goal, yes) :-
    scasp_holds(Goal),
    !.
yes_no(_, no).

flight_verdict(E, 'CAN FLY') :-
    scasp_holds(flies(E)),
    !.
flight_verdict(E, 'CANNOT FLY') :-
    scasp_holds(-flies(E)),
    !.
flight_verdict(_, unknown).

decision_basis(yes, _, _, _, 'penguin exception') :- !.
decision_basis(no, yes, yes, _, 'counter-exception (overcomes wound)') :- !.
decision_basis(no, yes, no, _, 'wounded exception') :- !.
decision_basis(no, no, _, yes, 'default bird rule') :- !.
decision_basis(no, no, _, no, 'not a bird') :- !.
decision_basis(_, _, _, _, 'derived').

verdict_row(E, verdict(E, Bird, Penguin, Wounded, Overcomes, Abnormal, Verdict, Basis)) :-
    yes_no(bird(E), Bird),
    yes_no(penguin(E), Penguin),
    yes_no(wounded_bird(E), Wounded),
    yes_no(can_overcome_wound(E), Overcomes),
    yes_no(ab(E), Abnormal),
    flight_verdict(E, Verdict),
    decision_basis(Penguin, Wounded, Overcomes, Bird, Basis).

verdict_rows([], []).
verdict_rows([E|Es], [Row|Rows]) :-
    verdict_row(E, Row),
    verdict_rows(Es, Rows).

verdict_table(Rows) :-
    known_entities(Entities),
    verdict_rows(Entities, Rows).

% --- Graphviz helpers ---

add_trait(yes, Name, [Name|Rest], Rest) :- !.
add_trait(no, _, Rest, Rest).

entity_traits_text(E, Text) :-
    yes_no(penguin(E), Penguin),
    yes_no(wounded_bird(E), Wounded),
    yes_no(can_overcome_wound(E), Overcomes),
    yes_no(bird(E), Bird),
    add_trait(Penguin, penguin, T0, T1),
    add_trait(Wounded, wounded, T1, T2),
    add_trait(Overcomes, overcomes, T2, T3),
    (   Penguin == no, Wounded == no, Bird == yes
    ->  T3 = [bird]
    ;   T3 = []
    ),
    (   T0 == []
    ->  Text = 'none'
    ;   atomic_list_concat(T0, ', ', Text)
    ).

case_statements([], []).
case_statements([E|Es], [NodeStmt, EdgeStmt|Rest]) :-
    flight_verdict(E, Verdict),
    entity_traits_text(E, Traits),
    atom_concat(case_, E, CaseId),
    format(atom(Label), '~w\n[~w]\n~w', [E, Traits, Verdict]),
    (   Verdict == 'CAN FLY'
    ->  NodeStmt = node(CaseId, [label=Label, shape=note, fillcolor='#dcfce7', color='#15803d', fontcolor='#14532d', penwidth=2]),
        EdgeStmt = edge(flies -> CaseId, [color='#15803d', penwidth=2])
    ;   NodeStmt = node(CaseId, [label=Label, shape=note, fillcolor='#fee2e2', color='#dc2626', fontcolor='#7f1d1d', penwidth=2]),
        EdgeStmt = edge(not_flies -> CaseId, [color='#dc2626', penwidth=2])
    ),
    case_statements(Es, Rest).

% Full defeasible argumentation graph + live case outcomes
argumentation_graph(digraph(Stmts)) :-
    known_entities(Entities),
    case_statements(Entities, CaseStmts),
    Stmts = [
        graph([rankdir='TB', fontname='Helvetica', nodesep=0.45, ranksep=0.55]),
        node([shape=box, style='rounded,filled', fontname='Helvetica', fontsize=11]),
        edge([fontname='Helvetica', fontsize=10]),
        subgraph(cluster_rules, [
            label='Defeasible Rule Graph (Support = green, Attack/Undercut = red dashed)',
            style=rounded,
            color='#94a3b8',
            node(penguin, [label='penguin(X)', fillcolor='#fee2e2', color='#dc2626', fontcolor='#7f1d1d']),
            node(wounded_bird, [label='wounded_bird(X)', fillcolor='#fef3c7', color='#b45309', fontcolor='#78350f']),
            node(can_overcome_wound, [label='can_overcome_wound(X)', fillcolor='#fef3c7', color='#b45309', fontcolor='#78350f']),
            node(bird, [label='bird(X)', fillcolor='#dbeafe', color='#1d4ed8', fontcolor='#1e3a8a']),
            node(ab, [label='ab(X)\n(abnormal exception)', fillcolor='#fee2e2', color='#dc2626', fontcolor='#7f1d1d']),
            node(flies, [label='flies(X)\n(default)', fillcolor='#dcfce7', color='#15803d', fontcolor='#14532d', penwidth=2]),
            node(not_flies, [label='-flies(X)\n(prohibited)', fillcolor='#fee2e2', color='#dc2626', fontcolor='#7f1d1d', penwidth=2]),
            edge(penguin -> bird, [label='subtype', color='#15803d', fontcolor='#15803d']),
            edge(wounded_bird -> bird, [label='subtype', color='#15803d', fontcolor='#15803d']),
            edge(bird -> flies, [label='supports', color='#15803d', fontcolor='#15803d', penwidth=2]),
            edge(penguin -> ab, [label='triggers', color='#15803d', fontcolor='#15803d']),
            edge(wounded_bird -> ab, [label='triggers', color='#15803d', fontcolor='#15803d']),
            edge(ab -> not_flies, [label='proves', color='#15803d', fontcolor='#15803d', penwidth=2]),
            edge(ab -> flies, [label='blocks (not ab)', color='#dc2626', fontcolor='#dc2626', style=dashed, arrowhead=tee, penwidth=2]),
            edge(can_overcome_wound -> ab, [label='undercuts wounded', color='#dc2626', fontcolor='#dc2626', style=dashed, arrowhead=tee, penwidth=2])
        ]),
        subgraph(cluster_cases, [
            label='Live Case Outcomes (evaluated via s(CASP))',
            style=rounded,
            color='#94a3b8'
            | CaseStmts
        ])
    ].

% Per-entity highlighted argumentation graph
role_node_attrs(yes, support, [fillcolor='#dcfce7', color='#15803d', fontcolor='#14532d', penwidth=2]) :- !.
role_node_attrs(yes, attack,  [fillcolor='#fee2e2', color='#dc2626', fontcolor='#7f1d1d', penwidth=2]) :- !.
role_node_attrs(yes, counter, [fillcolor='#fef3c7', color='#b45309', fontcolor='#78350f', penwidth=2]) :- !.
role_node_attrs(no,  _,       [fillcolor='#f1f5f9', color='#94a3b8', fontcolor='#64748b', penwidth=1]).

support_edge_attrs(yes, yes, Label, [label=Label, color='#15803d', fontcolor='#15803d', style=solid, penwidth=2]) :- !.
support_edge_attrs(_,   _,   Label, [label=Label, color='#cbd5e1', fontcolor='#94a3b8', style=dotted, penwidth=1]).

attack_edge_attrs(yes, Label, [label=Label, color='#dc2626', fontcolor='#dc2626', style=dashed, arrowhead=tee, penwidth=2]) :- !.
attack_edge_attrs(no,  Label, [label=Label, color='#cbd5e1', fontcolor='#94a3b8', style=dotted, arrowhead=tee, penwidth=1]).

and_yn(yes, yes, yes) :- !.
and_yn(_,   _,   no).

argumentation_graph(Entity, digraph(Stmts)) :-
    yes_no(penguin(Entity), Penguin),
    yes_no(wounded_bird(Entity), Wounded),
    yes_no(can_overcome_wound(Entity), Overcomes),
    yes_no(bird(Entity), Bird),
    yes_no(ab(Entity), Ab),
    yes_no(flies(Entity), Flies),
    yes_no(-flies(Entity), NotFlies),
    flight_verdict(Entity, Verdict),
    format(atom(Title), '~w: ~w', [Entity, Verdict]),
    role_node_attrs(Penguin, attack, AttrPenguin),
    role_node_attrs(Wounded, counter, AttrWounded),
    role_node_attrs(Overcomes, counter, AttrOvercomes),
    role_node_attrs(Bird, support, AttrBird),
    role_node_attrs(Ab, attack, AttrAb),
    role_node_attrs(Flies, support, AttrFlies),
    role_node_attrs(NotFlies, attack, AttrNotFlies),
    support_edge_attrs(Penguin, Bird, 'subtype', E_PB),
    support_edge_attrs(Wounded, Bird, 'subtype', E_WB),
    support_edge_attrs(Bird, Flies, 'supports', E_BF),
    support_edge_attrs(Penguin, Ab, 'triggers', E_PA),
    support_edge_attrs(Wounded, Ab, 'triggers', E_WA),
    support_edge_attrs(Ab, NotFlies, 'proves', E_ANF),
    attack_edge_attrs(Ab, 'blocks (not ab)', E_AF),
    and_yn(Wounded, Overcomes, UndercutActive),
    attack_edge_attrs(UndercutActive, 'undercuts wounded', E_OA),
    Stmts = [
        graph([rankdir='TB', fontname='Helvetica', nodesep=0.45, ranksep=0.55,
               label=Title, labelloc=t, fontsize=14]),
        node([shape=box, style='rounded,filled', fontname='Helvetica', fontsize=11]),
        edge([fontname='Helvetica', fontsize=10]),
        node(penguin, [label='penguin'|AttrPenguin]),
        node(wounded_bird, [label='wounded_bird'|AttrWounded]),
        node(can_overcome_wound, [label='can_overcome_wound'|AttrOvercomes]),
        node(bird, [label='bird'|AttrBird]),
        node(ab, [label='ab\n(abnormal exception)'|AttrAb]),
        node(flies, [label='flies'|AttrFlies]),
        node(not_flies, [label='-flies'|AttrNotFlies]),
        edge(penguin -> bird, E_PB),
        edge(wounded_bird -> bird, E_WB),
        edge(bird -> flies, E_BF),
        edge(penguin -> ab, E_PA),
        edge(wounded_bird -> ab, E_WA),
        edge(ab -> not_flies, E_ANF),
        edge(ab -> flies, E_AF),
        edge(can_overcome_wound -> ab, E_OA)
    ].

/** <examples>
?- argumentation_graph(G).
?- argumentation_graph(hero, G).
?- verdict_table(Table).
?- ? flies(X).
?- ??++ flies(X).
?- ? -flies(X).
?- ??++ -flies(X).
*/
