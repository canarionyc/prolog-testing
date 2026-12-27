% Local CLP(B) Binary Decision Diagram (BDD) JSON exporter.
% Reproduces SWISH render_bdd locally via library(clpb) and library(http/json).

:- use_module(library(clpb)).
:- use_module(library(http/json)).
:- use_module(library(apply)).

var_names(['ZoningOK', 'Blocked', 'Waiver', 'FireSafe']).

export_default_bdd :-
    % Compute exact satisfying assignment count on fresh Boolean variables.
    sat_count(+[1, Z0, B0, W0, F0] * ((Z0 * ~B0) + (W0 * F0)), SatCount),

    % Switch residual mode to raw BDD and preserve variable order.
    set_prolog_flag(clpb_residuals, bdd),
    sat(+[1, Z, B, W, F]),
    sat((Z * ~B) + (W * F)),
    Vs = [Z, B, W, F],
    copy_term(Vs, Vs, [clpb:'$clpb_bdd'(Nodes)]),
    maplist(del_attrs, Vs),

    var_names(Names),
    Nodes = [node(RootId)-_ | _],
    maplist(bdd_node_dict(Names), Nodes, NodeDicts),
    Dict = _{
        formula: "(ZoningOK and not Blocked) or (Waiver and FireSafe)",
        variables: Names,
        root: RootId,
        sat_count: SatCount,
        total_assignments: 16,
        nodes: NodeDicts
    },
    json_write_dict(current_output, Dict),
    nl.

bdd_node_dict(Names, node(Id)-(v(_, Idx) -> High ; Low), Dict) :-
    nth0(Idx, Names, VarName),
    bdd_target(High, HighOut),
    bdd_target(Low, LowOut),
    Dict = _{
        id: Id,
        var_index: Idx,
        var_name: VarName,
        high: HighOut,
        low: LowOut
    }.

bdd_target(node(Id), Id) :- !.
bdd_target(true, true) :- !.
bdd_target(false, false) :- !.
