###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a1 "Don Juan"         #
#        |_____|                    \|/                                    #
#################################### ' #####################################

# Copyright 2023-26 Giovanni Squillero and Alberto Tonda
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at:
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#
# See the License for the specific language governing permissions and
# limitations under the License.

# =[ HISTORY ]===============================================================
# v1 / December 2026 / Claude Code (CC)

"""Tests that the order of the successors is honored everywhere (H5)."""

import json

import networkx as nx
import pytest

import byron
from byron.classes import MacroBunch, NodeReference
from byron.classes.individual import Individual
from byron.classes.node import NODE_ZERO, Node
from byron.global_symbols import FRAMEWORK, LINK
from byron.operators.crossovers import subtree_crossover
from byron.operators.initializers import random_individual
from byron.operators.mutations import add_macro_to_bunch, shuffle_macrobunch
from byron.tools.graph import get_structure, get_successors, set_successors_order


@pytest.fixture
def program():
    """A sequence of three distinct macros, and its individual."""
    macros = [byron.f.macro(text) for text in ('first', 'second', 'third')]
    prog = byron.f.sequence(macros)
    byron.rrandom.seed(1)
    individual = random_individual(top_frame=prog)[0]
    sequence = next(
        n
        for n in individual.genome
        if n != 0 and individual.genome.in_degree(n) == 1 and individual.genome.out_degree(n) == 3
    )
    return individual, sequence


def body(text: str) -> list[str]:
    """Returns the lines of the dump that are not the header."""
    return [line for line in text.splitlines() if line and not line.startswith(';')]


def test_default_order_is_the_insertion_order(program):
    individual, sequence = program
    assert body(individual.dump()) == ['first', 'second', 'third']


def test_set_successors_order_changes_the_successors(program):
    individual, sequence = program
    children = get_successors(NodeReference(individual.genome, sequence))
    reverse = tuple(reversed(children))
    set_successors_order(NodeReference(individual.genome, sequence), reverse)
    assert get_successors(NodeReference(individual.genome, sequence)) == reverse


def test_structure_follows_the_successors_order(program):
    individual, sequence = program
    children = get_successors(NodeReference(individual.genome, sequence))
    reverse = tuple(reversed(children))
    set_successors_order(NodeReference(individual.genome, sequence), reverse)
    tree = get_structure(individual.genome)
    assert tuple(tree.successors(sequence)) == reverse


def test_dump_follows_the_successors_order(program):
    individual, sequence = program
    children = get_successors(NodeReference(individual.genome, sequence))
    set_successors_order(NodeReference(individual.genome, sequence), tuple(reversed(children)))
    assert body(individual.dump()) == ['third', 'second', 'first']


def test_clone_keeps_the_successors_order(program):
    individual, sequence = program
    children = get_successors(NodeReference(individual.genome, sequence))
    set_successors_order(NodeReference(individual.genome, sequence), tuple(reversed(children)))
    clone = individual.clone
    assert body(clone.dump()) == ['third', 'second', 'first']


def test_canonic_representation_keeps_the_successors_order(program):
    individual, sequence = program
    children = get_successors(NodeReference(individual.genome, sequence))
    set_successors_order(NodeReference(individual.genome, sequence), tuple(reversed(children)))
    canonic = individual.canonic_representation
    assert body(canonic.dump()) == ['third', 'second', 'first']
    # the labels follow the order of the phenotype
    assert list(nx.dfs_preorder_nodes(canonic.structure_tree, NODE_ZERO)) == list(range(len(canonic.genome)))


def test_json_round_trip_keeps_the_successors_order(program):
    individual, sequence = program
    children = get_successors(NodeReference(individual.genome, sequence))
    set_successors_order(NodeReference(individual.genome, sequence), tuple(reversed(children)))
    copy = Individual(individual.top_frame)
    copy.from_json(json.loads(json.dumps(individual.to_json())))
    assert body(copy.dump()) == ['third', 'second', 'first']


def test_set_successors_order_with_a_reference_to_a_child():
    # a LINK edge to a child keeps the child in the adjacency of the parent
    # while its FRAMEWORK edge is removed and added back
    G = nx.MultiDiGraph()
    G.add_nodes_from([NODE_ZERO, Node(1), Node(2), Node(3)])
    G.add_edge(NODE_ZERO, Node(1), _type=FRAMEWORK)
    G.add_edge(Node(1), Node(2), _type=FRAMEWORK)
    G.add_edge(Node(1), Node(3), _type=FRAMEWORK)
    G.add_edge(Node(1), Node(2), key='ref', _type=LINK)
    set_successors_order(NodeReference(G, Node(1)), [Node(3), Node(2)])
    assert get_successors(NodeReference(G, Node(1))) == (Node(3), Node(2))
    assert G.edges[Node(1), Node(2), 'ref'] == {'_type': LINK}


def test_reset_labels_keeps_the_successors_order():
    G = nx.MultiDiGraph()
    G.add_nodes_from([NODE_ZERO, Node(1), Node(2), Node(3), Node(4)])
    G.add_edge(NODE_ZERO, Node(1), _type=FRAMEWORK)
    for child in (Node(4), Node(2), Node(3)):
        G.add_edge(Node(1), child, _type=FRAMEWORK)
    Node.reset_labels(G)
    root = next(G.successors(NODE_ZERO))
    assert [G.nodes[n]['%old_label'] for n in get_successors(NodeReference(G, root))] == [4, 2, 3]


@pytest.fixture
def numbers():
    """A bunch of numbered macros, and some individuals."""
    top_frame = byron.f.bunch([byron.f.macro('n{v}', v=byron.f.integer_parameter(0, 10**6))], size=(4, 9))
    byron.rrandom.seed(42)
    return [random_individual(top_frame=top_frame)[0] for _ in range(10)]


def test_shuffle_macrobunch_changes_the_phenotype(numbers):
    for parent in numbers:
        (offspring,) = shuffle_macrobunch(parent)
        assert body(offspring.dump()) != body(parent.dump())
        assert sorted(body(offspring.dump())) == sorted(body(parent.dump()))


def test_add_macro_to_bunch_inserts_anywhere(numbers):
    positions = set()
    for _ in range(5):
        for parent in numbers:
            offspring = add_macro_to_bunch(parent)
            if not offspring:
                continue  # the bunch is full
            old, new = body(parent.dump()), body(offspring[0].dump())
            (i,) = [i for i in range(len(new)) if new[:i] + new[i + 1 :] == old]
            positions.add(i == len(old))
    assert positions == {False, True}


def test_add_macro_to_bunch_with_forward_references():
    # the new macro is initialized in its place, so a forward-only jump has a
    # target unless it is the last macro of the bunch
    nop = byron.f.macro('nop')
    jmp = byron.f.macro('jmp {t}', t=byron.f.local_reference(backward=False, loop=False, forward=True))
    top_frame = byron.f.bunch([nop, jmp], size=(4, 9))
    byron.rrandom.seed(42)
    parents = [random_individual(top_frame=top_frame)[0] for _ in range(20)]
    parents = [p for p in parents if all(p.genome.out_degree(n) < 8 for n in p.genome if _is_bunch(p, n))]
    offspring = [add_macro_to_bunch(p) for p in parents for _ in range(10)]
    assert sum(1 for o in offspring if not o) < len(offspring) // 4


def test_subtree_crossover_keeps_the_position():
    def inner(text: str) -> type:
        return byron.f.sequence([byron.f.macro(text + '{v}', v=byron.f.integer_parameter(0, 10**6))])

    top_frame = byron.f.sequence([inner('a'), inner('b'), inner('c')])
    byron.rrandom.seed(42)
    parents = [random_individual(top_frame=top_frame)[0] for _ in range(2)]
    for _ in range(10):
        offspring = subtree_crossover(*parents)
        if offspring:
            assert [line[0] for line in body(offspring[0].dump())] == ['a', 'b', 'c']


def _is_bunch(individual: Individual, node: int) -> bool:
    return isinstance(individual.genome.nodes[node]['_selement'], MacroBunch)
