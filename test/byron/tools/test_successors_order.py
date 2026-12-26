# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests that the order of the successors is honored everywhere (H5)."""

import json

import networkx as nx
import pytest

import byron
from byron.classes import MacroBunch, NodeReference
from byron.classes.individual import Individual
from byron.classes.node import NODE_ZERO, Node
from byron.global_symbols import LINK, SYNTAX
from byron.operators.frame_xovers import swap_frame_exact
from byron.operators.initializers import generate_individual
from byron.operators.mutations import add_macro_to_bunch, shuffle_macrobunch
from byron.tools.graph import get_successors, get_syntactic_tree, set_successors_order


@pytest.fixture
def program() -> tuple[Individual, object]:
    """A sequence of three distinct macros, and its individual."""
    macros = [byron.g.macro(text) for text in ('first', 'second', 'third')]
    prog = byron.g.sequence(macros)
    byron.rrandom.seed(1)
    individual = generate_individual(top_frame=prog)
    sequence = next(
        n
        for n in individual.genome
        if n != 0 and individual.genome.in_degree(n) == 1 and individual.genome.out_degree(n) == 3
    )
    return individual, sequence


def body(text: str) -> list[str]:
    """Returns the lines of the dump that are not the header."""
    return [line for line in text.splitlines() if line and not line.startswith(';')]


def test_default_order_is_the_insertion_order(program: tuple[Individual, object]) -> None:
    individual, sequence = program
    assert body(individual.create_phenotype()) == ['first', 'second', 'third']


def test_set_successors_order_changes_the_successors(program: tuple[Individual, object]) -> None:
    individual, sequence = program
    children = get_successors(NodeReference(individual.genome, sequence))
    reverse = tuple(reversed(children))
    set_successors_order(NodeReference(individual.genome, sequence), reverse)
    assert get_successors(NodeReference(individual.genome, sequence)) == reverse


def test_structure_follows_the_successors_order(program: tuple[Individual, object]) -> None:
    individual, sequence = program
    children = get_successors(NodeReference(individual.genome, sequence))
    reverse = tuple(reversed(children))
    set_successors_order(NodeReference(individual.genome, sequence), reverse)
    tree = get_syntactic_tree(individual.genome)
    assert tuple(tree.successors(sequence)) == reverse


def test_dump_follows_the_successors_order(program: tuple[Individual, object]) -> None:
    individual, sequence = program
    children = get_successors(NodeReference(individual.genome, sequence))
    set_successors_order(NodeReference(individual.genome, sequence), tuple(reversed(children)))
    assert body(individual.create_phenotype()) == ['third', 'second', 'first']


def test_clone_keeps_the_successors_order(program: tuple[Individual, object]) -> None:
    individual, sequence = program
    children = get_successors(NodeReference(individual.genome, sequence))
    set_successors_order(NodeReference(individual.genome, sequence), tuple(reversed(children)))
    clone = individual.clone
    assert body(clone.create_phenotype()) == ['third', 'second', 'first']


def test_canonic_representation_keeps_the_successors_order(program: tuple[Individual, object]) -> None:
    individual, sequence = program
    children = get_successors(NodeReference(individual.genome, sequence))
    set_successors_order(NodeReference(individual.genome, sequence), tuple(reversed(children)))
    canonic = individual.canonic_representation
    assert body(canonic.create_phenotype()) == ['third', 'second', 'first']
    # the labels follow the order of the phenotype
    assert list(nx.dfs_preorder_nodes(canonic.syntactic_tree, NODE_ZERO)) == list(range(len(canonic.genome)))


def test_json_round_trip_keeps_the_successors_order(program: tuple[Individual, object]) -> None:
    individual, sequence = program
    children = get_successors(NodeReference(individual.genome, sequence))
    set_successors_order(NodeReference(individual.genome, sequence), tuple(reversed(children)))
    copy = Individual(individual.top_frame)
    copy.from_json(json.loads(json.dumps(individual.to_json())))
    assert body(copy.create_phenotype()) == ['third', 'second', 'first']


def test_set_successors_order_with_a_reference_to_a_child() -> None:
    # a LINK edge to a child keeps the child in the adjacency of the parent
    # while its SYNTAX edge is removed and added back
    G = nx.MultiDiGraph()
    G.add_nodes_from([NODE_ZERO, Node(1), Node(2), Node(3)])
    G.add_edge(NODE_ZERO, Node(1), _type=SYNTAX)
    G.add_edge(Node(1), Node(2), _type=SYNTAX)
    G.add_edge(Node(1), Node(3), _type=SYNTAX)
    G.add_edge(Node(1), Node(2), key='ref', _type=LINK)
    set_successors_order(NodeReference(G, Node(1)), [Node(3), Node(2)])
    assert get_successors(NodeReference(G, Node(1))) == (Node(3), Node(2))
    assert G.edges[Node(1), Node(2), 'ref'] == {'_type': LINK}


def test_reset_labels_keeps_the_successors_order() -> None:
    G = nx.MultiDiGraph()
    G.add_nodes_from([NODE_ZERO, Node(1), Node(2), Node(3), Node(4)])
    G.add_edge(NODE_ZERO, Node(1), _type=SYNTAX)
    for child in (Node(4), Node(2), Node(3)):
        G.add_edge(Node(1), child, _type=SYNTAX)
    Node.reset_labels(G)
    root = next(G.successors(NODE_ZERO))
    assert [G.nodes[n]['%old_label'] for n in get_successors(NodeReference(G, root))] == [4, 2, 3]


@pytest.fixture
def numbers() -> list[Individual]:
    """A bunch of numbered macros, and some individuals."""
    top_frame = byron.g.bunch([byron.g.macro('n{v}', v=byron.g.integer_parameter(0, 10**6))], size=(4, 9))
    byron.rrandom.seed(42)
    return [generate_individual(top_frame=top_frame) for _ in range(10)]


def test_shuffle_macrobunch_changes_the_phenotype(numbers: list[Individual]) -> None:
    for parent in numbers:
        (offspring,) = shuffle_macrobunch(parent)
        assert body(offspring.create_phenotype()) != body(parent.create_phenotype())
        assert sorted(body(offspring.create_phenotype())) == sorted(body(parent.create_phenotype()))


def test_add_macro_to_bunch_inserts_anywhere(numbers: list[Individual]) -> None:
    positions = set()
    for _ in range(5):
        for parent in numbers:
            offspring = add_macro_to_bunch(parent)
            if not offspring:
                continue  # the bunch is full
            old, new = body(parent.create_phenotype()), body(offspring[0].create_phenotype())
            (i,) = [i for i in range(len(new)) if new[:i] + new[i + 1 :] == old]
            positions.add(i == len(old))
    assert positions == {False, True}


def test_add_macro_to_bunch_with_forward_references() -> None:
    # the new macro is initialized in its place, so a forward-only jump has a
    # target unless it is the last macro of the bunch
    nop = byron.g.macro('nop')
    jmp = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=False, loop=False, forward=True))
    top_frame = byron.g.bunch([nop, jmp], size=(4, 9))
    byron.rrandom.seed(42)
    parents = [generate_individual(top_frame=top_frame) for _ in range(20)]
    parents = [p for p in parents if all(p.genome.out_degree(n) < 8 for n in p.genome if _is_bunch(p, n))]
    offspring = [add_macro_to_bunch(p) for p in parents for _ in range(10)]
    assert sum(1 for o in offspring if not o) < len(offspring) // 4


def test_swap_frame_keeps_the_position() -> None:
    def inner(text: str) -> type:
        return byron.g.sequence([byron.g.macro(text + '{v}', v=byron.g.integer_parameter(0, 10**6))])

    top_frame = byron.g.sequence([inner('a'), inner('b'), inner('c')])
    byron.rrandom.seed(42)
    parents = [generate_individual(top_frame=top_frame) for _ in range(2)]
    for _ in range(10):
        for child in swap_frame_exact(*parents):
            assert [line[0] for line in body(child.create_phenotype())] == ['a', 'b', 'c']


def _is_bunch(individual: Individual, node: int) -> bool:
    return isinstance(individual.genome.nodes[node]['_selement'], MacroBunch)
