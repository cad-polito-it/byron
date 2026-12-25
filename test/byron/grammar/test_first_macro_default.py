# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests of the default of `first_macro`, which depends on the kind of
target, and of the macros cast from strings as targets."""

import networkx as nx

import byron
from byron.classes import NodeReference
from byron.classes.individual import Individual
from byron.classes.parameter import ParameterStructuralABC
from byron.global_symbols import LINK
from byron.operators.initializers import generate_individual
from byron.operators.mutations import parameter_mutation_any
from byron.tools.graph import get_predecessor, get_successors


def link_targets(individuals: list[Individual], source: type) -> list[tuple[nx.MultiDiGraph, int]]:
    """Returns the genome and the target node of every link from `source`."""
    return [
        (i.genome, v)
        for i in individuals
        for u, v, d in i.genome.edges(data='_type')
        if d == LINK and type(i.genome.nodes[u]['_selement']) is source
    ]


def evolve(top_frame: type) -> list[Individual]:
    """Returns random individuals and the mutants of their references."""
    byron.rrandom.seed(42)
    individuals = [generate_individual(top_frame=top_frame) for _ in range(10)]
    for _ in range(50):
        # mutating the references makes them pick, and create, other targets
        individuals += parameter_mutation_any(individuals[-1], strength=1.0)
    return individuals


def is_first(G: nx.MultiDiGraph, node: int) -> bool:
    """Tells whether `node` is the first child of its parent."""
    return get_successors(NodeReference(G, get_predecessor(NodeReference(G, node))))[0] == node


def test_strings_can_be_targets() -> None:
    """The grammar of `examples/tutorials/basic.ipynb` used to fail: all the
    macros of `sub` come from strings, which were never targets."""
    sub = byron.g.sequence(['proc_fm1 {_node}:', byron.g.bunch(['A', 'B', 'C'], size=(1, 5)), 'end'])
    call = byron.g.macro('CALL {p}', p=byron.g.global_reference(sub, creative_zeal=1))
    assert call.PARAMETERS['p'].FIRST_MACRO is None
    individuals = evolve(byron.g.bunch([call], size=4))
    targets = link_targets(individuals, call)
    assert targets, "no call was generated"
    for G, v in targets:
        assert 'Auto#' in G.nodes[v]['_selement'].BYRON_CLASS_NAME
        assert G.nodes[v]['_selement'].TEXT == 'proc_fm1 {_node}:'
        assert isinstance(G.nodes[get_predecessor(NodeReference(G, v))]['_selement'], sub)


def test_a_frame_defaults_to_the_first_macro() -> None:
    line = byron.g.macro('nop_fm2')
    function = byron.g.sequence(['func_fm2 {_node}:', byron.g.bunch([line], size=(1, 10)), 'ret_fm2'])
    call = byron.g.macro('call {f}', f=byron.g.global_reference(function, creative_zeal=1))
    # keep the individuals: deleting one clears its genome
    individuals = evolve(byron.g.sequence([byron.g.bunch([call, line], size=(5, 10))]))
    targets = link_targets(individuals, call)
    assert targets, "no call was generated"
    assert all(G.nodes[v]['_selement'].TEXT == 'func_fm2 {_node}:' for G, v in targets)


def test_first_macro_false_targets_any_macro() -> None:
    line = byron.g.macro('nop_fm3')
    function = byron.g.sequence(['func_fm3 {_node}:', byron.g.bunch([line], size=(1, 10)), 'ret_fm3'])
    call = byron.g.macro('call {f}', f=byron.g.global_reference(function, creative_zeal=1, first_macro=False))
    # keep the individuals: deleting one clears its genome
    individuals = evolve(byron.g.sequence([byron.g.bunch([call, line], size=(5, 10))]))
    targets = link_targets(individuals, call)
    assert targets, "no call was generated"
    texts = {G.nodes[v]['_selement'].TEXT for G, v in targets}
    assert texts - {'func_fm3 {_node}:'}, "only first macros were targeted"


def test_a_macro_targets_every_instance() -> None:
    variable = byron.g.macro('decl_fm4 {_node}', _label='')
    use = byron.g.macro('use_fm4 {v}', v=byron.g.global_reference(variable, creative_zeal=0))
    assert use.PARAMETERS['v'].FIRST_MACRO is None
    top_frame = byron.g.sequence([byron.g.bunch([variable], size=(3, 6)), byron.g.bunch([use], size=(4, 8))])
    individuals = evolve(top_frame)
    reference = next(p for p in individuals[0].parameters if isinstance(p, ParameterStructuralABC))
    assert not reference._first_macro()
    targets = link_targets(individuals, use)
    assert targets, "no use was generated"
    assert all(type(G.nodes[v]['_selement']) is variable for G, v in targets)
    # not only the first variable of the bunch
    assert not all(is_first(G, v) for G, v in targets)


def test_a_forced_creation_targets_the_new_frame() -> None:
    """With a zeal of 1.0, every reference gets a new instance of the frame.

    The targets that existed before the creation were taken from the list of
    candidates, which a forced creation had replaced with the creation slot:
    an old target could be chosen, and the new instance was then removed.
    """
    sub = byron.g.sequence(['proc_fm5 {_node}:', byron.g.bunch(['A', 'B'], size=(1, 3)), 'end'])
    call = byron.g.macro('CALL {p}', p=byron.g.global_reference(sub, creative_zeal=1.0))
    byron.rrandom.seed(42)
    for _ in range(10):
        individual = generate_individual(top_frame=byron.g.bunch([call], size=4))
        targets = [v for _, v in link_targets([individual], call)]
        assert len(targets) == 4
        assert len(set(targets)) == 4, "two calls share a target"
