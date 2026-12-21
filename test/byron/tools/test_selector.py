# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for `select_nodes`, `Individual.select` and `NodeView.typepath`."""

import networkx as nx
import pytest

import byron
from byron.classes.frame import FrameABC, MacroBunch
from byron.classes.individual import Individual
from byron.classes.macro import Macro
from byron.classes.node import NODE_ZERO
from byron.classes.node_reference import NodeReference
from byron.classes.node_view import NodeView
from byron.classes.parameter import ParameterStructuralABC
from byron.classes.readymade_macros import MacroZero
from byron.global_symbols import FRAME, FRAMEWORK, LINK, MACRO
from byron.tools.selector import select_nodes


@pytest.fixture(scope='module')
def grammar() -> type[FrameABC]:
    """A program of two functions, each a label and a body with jumps."""
    nop = byron.f.macro('nop')
    jmp = byron.f.macro('jmp {t}', t=byron.f.local_reference(backward=True, loop=False, forward=True))
    body = byron.f.bunch([nop, jmp], size=(2, 6), name='SelBody')
    function = byron.f.sequence([byron.f.macro('fn:'), body], name='SelFunction')
    return byron.f.sequence([function, function], name='SelProgram')


@pytest.fixture
def individuals(grammar: type[FrameABC]) -> list[Individual]:
    """Some random individuals; the list keeps their genomes alive."""
    byron.rrandom.seed(42)
    return [byron.op.random_individual(grammar)[0] for _ in range(8)]


def _path_classes(G: nx.MultiDiGraph, node: int) -> list[type]:
    """The classes along the path of a node, computed without the selector."""
    return [type(nv.selement) for nv in NodeView(NodeReference(G, node)).path]


def test_no_filter(individuals: list[Individual]) -> None:
    for individual in individuals:
        G = individual.genome
        assert tuple(select_nodes(G, include_zero=True)) == individual.nodes
        assert list(select_nodes(G)) == [n for n in individual.nodes if n != NODE_ZERO]


def test_kind_and_element(individuals: list[Individual]) -> None:
    for individual in individuals:
        G = individual.genome
        macros = [n for n in G if n != NODE_ZERO and G.nodes[n]['_type'] == MACRO]
        assert list(select_nodes(G, kind=MACRO, order='genome')) == macros
        assert list(select_nodes(G, element=Macro, order='genome')) == macros
        frames = [n for n in G if G.nodes[n]['_type'] == FRAME]
        assert list(select_nodes(G, kind=FRAME, order='genome')) == frames
        bunches = [n for n in G if isinstance(G.nodes[n]['_selement'], MacroBunch)]
        assert list(select_nodes(G, element='SelBody', order='genome')) == bunches
        assert list(select_nodes(G, element=MacroBunch, order='genome')) == bunches
        assert (
            list(select_nodes(G, element=(MacroBunch, MacroZero), include_zero=True, order='genome'))
            == [NODE_ZERO] + bunches
        )


def test_kind_on_a_plain_genome() -> None:
    # a genome with no elements, as the command line rebuilds it
    G = nx.MultiDiGraph()
    G.add_node(NODE_ZERO, _type=MACRO)
    G.add_node(1, _type=FRAME)
    G.add_node(2, _type=MACRO)
    G.add_node(3, _type=MACRO)
    G.add_edge(NODE_ZERO, 1, _type=FRAMEWORK)
    G.add_edge(1, 3, _type=FRAMEWORK)
    G.add_edge(1, 2, _type=FRAMEWORK)
    assert list(select_nodes(G, kind=MACRO)) == [3, 2]
    assert list(select_nodes(G, kind=MACRO, order='id')) == [2, 3]
    assert list(select_nodes(G, kind=FRAME, within=1)) == [1]


def test_typepath(individuals: list[Individual]) -> None:
    for individual in individuals:
        G = individual.genome
        in_body = [n for n in individual.nodes if 'SelBody' in _path_classes(G, n)[:-1]]
        assert in_body
        assert list(select_nodes(G, typepath=('SelBody',))) == in_body
        assert list(select_nodes(G, typepath=('SelFunction', 'SelBody'))) == in_body
        # the elements must be consecutive
        assert list(select_nodes(G, typepath=('SelProgram', 'SelBody'))) == []
        # an absolute TypePath starts from node zero
        assert list(select_nodes(G, typepath=(MacroZero, 'SelFunction'))) == []
        absolute = list(select_nodes(G, typepath=(MacroZero, 'SelProgram', 'SelFunction')))
        assert absolute == [n for n in individual.nodes if len(_path_classes(G, n)) > 3]
        assert list(select_nodes(G, typepath=())) == list(select_nodes(G))


def test_within(individuals: list[Individual]) -> None:
    for individual in individuals:
        G = individual.genome
        function = next(select_nodes(G, element='SelFunction'))
        subtree = list(nx.dfs_preorder_nodes(individual.structure_tree, function))
        assert list(select_nodes(G, within=function)) == subtree
        assert list(select_nodes(G, within=G.nodes[function]['_selement'])) == subtree
        # a class selects the nodes of its instances, and their subtrees
        both = [n for n in individual.nodes if 'SelFunction' in _path_classes(G, n)]
        assert list(select_nodes(G, within='SelFunction')) == both
        assert list(select_nodes(G, within=NODE_ZERO, include_zero=True)) == list(individual.nodes)


def test_parameter_and_referenced(individuals: list[Individual]) -> None:
    for individual in individuals:
        G = individual.genome
        jumps = [n for n in G if any(isinstance(p, ParameterStructuralABC) for p in G.nodes[n].values())]
        assert list(select_nodes(G, parameter=ParameterStructuralABC, order='genome')) == jumps
        targets = {v for _, v, t in G.edges(data='_type') if t == LINK}
        assert set(select_nodes(G, referenced=True)) == targets
        assert set(select_nodes(G, referenced=False)) == set(G) - targets - {NODE_ZERO}


def test_structure(individuals: list[Individual]) -> None:
    for individual in individuals:
        G = individual.genome
        children = {n: len(individual.structure_tree[n]) for n in G}
        for n in select_nodes(G, element=MacroBunch, growable=True):
            assert children[n] + 1 < G.nodes[n]['_selement'].SIZE[1]
        for n in select_nodes(G, element=MacroBunch, growable=False):
            assert children[n] + 1 == G.nodes[n]['_selement'].SIZE[1]
        for n in select_nodes(G, element=MacroBunch, shrinkable=True):
            assert children[n] > G.nodes[n]['_selement'].SIZE[0]
        # nodes that are not bunches can neither grow nor shrink
        assert not set(select_nodes(G, element=Macro, growable=True))
        assert not set(select_nodes(G, element=Macro, shrinkable=True))
        assert set(select_nodes(G, min_children=2)) == {n for n in G if n != NODE_ZERO and children[n] >= 2}
        assert set(select_nodes(G, max_children=0)) == {n for n in G if n != NODE_ZERO and children[n] == 0}
        assert list(select_nodes(G, depth=1)) == list(individual.structure_tree.successors(NODE_ZERO))
        assert list(select_nodes(G, depth=0, include_zero=True)) == [NODE_ZERO]


def test_orders_and_where(individuals: list[Individual]) -> None:
    for individual in individuals:
        G = individual.genome
        preorder = list(select_nodes(G, element=Macro))
        assert sorted(preorder) == list(select_nodes(G, element=Macro, order='id'))
        assert [n for n in G if n in set(preorder)] == list(select_nodes(G, element=Macro, order='genome'))
        # the same with a filter that visits the tree
        under = list(select_nodes(G, typepath=('SelBody',), order='id'))
        assert under == sorted(select_nodes(G, typepath=('SelBody',)))
        jumps = list(select_nodes(G, where=lambda v: 'jmp' in v.safe_dump))
        assert jumps == list(select_nodes(G, parameter=ParameterStructuralABC))


def test_individual_select_and_typepath(individuals: list[Individual]) -> None:
    for individual in individuals:
        G = individual.genome
        views = list(individual.select(element=Macro))
        assert all(isinstance(v, NodeView) for v in views)
        assert [v.node for v in views] == list(select_nodes(G, element=Macro))
        assert [v.selement for v in views] == [G.nodes[n]['_selement'] for n in select_nodes(G, element=Macro)]
        for v in views:
            assert list(v.typepath) == _path_classes(G, v.node)
            assert v.typepath[0] is MacroZero


def test_invalid_arguments(individuals: list[Individual]) -> None:
    if not byron.global_symbols.paranoia_mode:
        pytest.skip("the arguments are checked by asserts")
    G = individuals[0].genome
    with pytest.raises(AssertionError, match="invalid order"):
        list(select_nodes(G, order='random'))  # ty: ignore[invalid-argument-type]
    with pytest.raises(AssertionError, match="invalid kind"):
        list(select_nodes(G, kind='node'))
