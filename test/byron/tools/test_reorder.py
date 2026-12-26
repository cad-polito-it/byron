# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests of `reorder`, which sorts the children by `_order`, and of its
use on every offspring of the genetic operators."""

import pytest

import byron
from byron.classes import NodeReference
from byron.classes.individual import Individual
from byron.classes.node import NODE_ZERO
from byron.global_symbols import LINK
from byron.operators.initializers import generate_individual
from byron.operators.mutations import add_macro_to_bunch
from byron.tools.graph import get_successors, reorder, set_successors_order


def individual_of(top_frame: type) -> Individual:
    """Returns a random individual of the given top frame."""
    byron.rrandom.seed(42)
    return generate_individual(top_frame=top_frame)


def scrambled(individual: Individual) -> Individual:
    """Reverses the children of every node of the genome, in place."""
    G = individual.genome
    for node in list(G.nodes):
        ref = NodeReference(G, node)
        set_successors_order(ref, tuple(reversed(get_successors(ref))))
    return individual


def body(individual: Individual) -> list[str]:
    """Returns the lines of the dump that are not the header."""
    return [line for line in individual.create_phenotype().splitlines() if line and not line.startswith(';')]


def edges(individual: Individual) -> list[tuple]:
    """Returns the edges of the genome, in order, with keys and data."""
    return list(individual.genome.edges(keys=True, data=True))


def test_children_are_sorted_by_order() -> None:
    top_frame = byron.g.sequence([byron.g.macro(f'p{p}', _order=p) for p in (3, 1, 2)])
    individual = scrambled(individual_of(top_frame))
    assert body(individual) == ['p3', 'p2', 'p1']
    reorder(individual.genome)
    assert body(individual) == ['p1', 'p2', 'p3']


def test_sort_is_stable_and_missing_order_go_last() -> None:
    top_frame = byron.g.sequence(
        [
            byron.g.macro('none_a'),
            byron.g.macro('two_a', _order=2),
            byron.g.macro('none_b'),
            byron.g.macro('one', _order=1),
            byron.g.macro('two_b', _order=2),
        ]
    )
    individual = individual_of(top_frame)
    assert body(individual) == ['one', 'two_a', 'two_b', 'none_a', 'none_b']
    reorder(scrambled(individual).genome)
    assert body(individual) == ['one', 'two_b', 'two_a', 'none_b', 'none_a']


def test_grandchildren_are_sorted_too() -> None:
    def inner(name: str, order: int) -> type:
        macros = [byron.g.macro(f'{name}{p}', _order=p) for p in (2, 1)]
        return byron.g.sequence(macros, _order=order)

    top_frame = byron.g.sequence([inner('a', 2), inner('b', 1)])
    individual = scrambled(individual_of(top_frame))
    assert body(individual) == ['b1', 'b2', 'a1', 'a2'][::-1]
    reorder(individual.genome)
    assert body(individual) == ['b1', 'b2', 'a1', 'a2']


def test_order_of_the_parent_is_not_inherited() -> None:
    # `x` has no order of its own, so it goes after `y`, even if its frame
    # has a lower _order than that of `y`
    top_frame = byron.g.sequence([byron.g.macro('x'), byron.g.macro('y', _order=5)], _order=1)
    individual = individual_of(top_frame)
    reorder(individual.genome)
    assert body(individual) == ['y', 'x']


def test_without_order_nothing_changes() -> None:
    top_frame = byron.g.bunch([byron.g.macro('n{v}', v=byron.g.integer_parameter(0, 10**6))], size=(4, 9))
    individual = scrambled(individual_of(top_frame))
    before = edges(individual)
    reorder(individual.genome)
    assert edges(individual) == before


def test_order_values_that_cannot_be_compared_raise() -> None:
    top_frame = byron.g.sequence([byron.g.macro('a', _order='A'), byron.g.macro('b', _order=(2, 3))])
    with pytest.raises(TypeError):
        individual_of(top_frame)


def test_references_survive() -> None:
    nop = byron.g.macro('nop', _order=2)
    jmp = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=True, forward=True), _order=1)
    top_frame = byron.g.bunch([nop, jmp], size=(6, 9))
    individual = scrambled(individual_of(top_frame))
    G = individual.genome
    links = {(u, v, k) for u, v, k, t in G.edges(keys=True, data='_type') if t == LINK}
    assert links
    reorder(G)
    assert {(u, v, k) for u, v, k, t in G.edges(keys=True, data='_type') if t == LINK} == links
    lines = [line.split()[0] for line in body(individual) if not line.endswith(':')]
    assert lines == sorted(lines, key=lambda word: word != 'jmp')
    assert individual.valid


# =[ THE OPERATORS ]===========================================================


def test_initializers_give_sorted_individuals() -> None:
    top_frame = byron.g.sequence([byron.g.macro(f'p{p}', _order=p) for p in (3, 1, 2)])
    assert body(individual_of(top_frame)) == ['p1', 'p2', 'p3']


def test_mutations_give_sorted_offspring() -> None:
    low = byron.g.macro('low{v}', v=byron.g.integer_parameter(0, 10**6), _order=1)
    high = byron.g.macro('high{v}', v=byron.g.integer_parameter(0, 10**6), _order=2)
    top_frame = byron.g.bunch([low, high], size=(3, 12))
    parent = individual_of(top_frame)
    offspring = [o for _ in range(20) for o in add_macro_to_bunch(parent)]
    assert offspring
    for individual in [parent, *offspring]:
        words = [line.rstrip('0123456789') for line in body(individual)]
        assert words == sorted(words, key=lambda word: word != 'low')


def test_operators_leave_grammars_without_order_alone() -> None:
    # the order the operator built is already the one `reorder` leaves
    top_frame = byron.g.bunch([byron.g.macro('n{v}', v=byron.g.integer_parameter(0, 10**6))], size=(4, 9))
    individual = individual_of(top_frame)
    before = edges(individual)
    reorder(individual.genome)
    assert edges(individual) == before
    assert get_successors(NodeReference(individual.genome, NODE_ZERO))
