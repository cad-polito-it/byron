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

"""Tests for `get_context`."""

from dataclasses import FrozenInstanceError

import pytest

import byron
from byron.classes import NodeReference
from byron.classes.individual import Individual
from byron.classes.node import NODE_ZERO
from byron.operators.initializers import random_individual
from byron.tools.graph import NodeContext, get_context, get_successors


@pytest.fixture(scope='module')
def program() -> tuple[Individual, dict[str, type]]:
    """A program with a backward-only jump, and its grammar elements."""
    add = byron.f.macro('add r{r}', r=byron.f.integer_parameter(0, 8))
    jmp = byron.f.macro('jmp {t}', t=byron.f.local_reference(backward=True, loop=False, forward=False))
    body = byron.f.bunch([add, jmp], size=(3, 6))
    prog = byron.f.sequence([byron.f.macro('start'), body, byron.f.macro('end')])
    byron.rrandom.seed(7)
    # a jump needs a macro before it, so some programs have none
    individual = next(
        i
        for i in (random_individual(top_frame=prog)[0] for _ in range(50))
        if any(n == jmp for n in map(type, i.macros))
    )
    return individual, {'prog': prog, 'body': body, 'jmp': jmp}


def find(individual: Individual, kind: type) -> list[int]:
    """Returns the nodes whose selement is of the given class."""
    return [n for n in individual.genome if type(individual.genome.nodes[n]['_selement']) is kind]


def test_context_of_node_zero(program: tuple[Individual, dict[str, type]]) -> None:
    individual, _ = program
    context = get_context(NodeReference(individual.genome, NODE_ZERO))
    assert isinstance(context, NodeContext)
    assert context.parents == frozenset()
    assert context.siblings == frozenset()
    assert context.descendants == frozenset(individual.genome) - {NODE_ZERO}


def test_context_of_a_bunch(program: tuple[Individual, dict[str, type]]) -> None:
    individual, kinds = program
    G = individual.genome
    (body,) = find(individual, kinds['body'])
    (prog,) = find(individual, kinds['prog'])
    context = get_context(NodeReference(G, body))
    assert context.parents == {prog, NODE_ZERO}
    assert context.descendants == set(get_successors(NodeReference(G, body)))
    # 'start' and 'end'
    assert context.siblings == set(get_successors(NodeReference(G, prog))) - {body}
    assert len(context.siblings) == 2
    assert context.referenced == context.references == frozenset()


def test_context_of_a_jump(program: tuple[Individual, dict[str, type]]) -> None:
    individual, kinds = program
    G = individual.genome
    (body,) = find(individual, kinds['body'])
    for jump in find(individual, kinds['jmp']):
        target = next(v for _, v, k in G.out_edges(jump, keys=True) if k != 0)
        context = get_context(NodeReference(G, jump))
        assert context.references == {target}
        assert context.descendants == frozenset()
        assert context.siblings == set(get_successors(NodeReference(G, body))) - {jump}
        assert jump in get_context(NodeReference(G, target)).referenced


def test_context_is_frozen(program: tuple[Individual, dict[str, type]]) -> None:
    individual, _ = program
    context = get_context(NodeReference(individual.genome, NODE_ZERO))
    with pytest.raises(FrozenInstanceError):
        setattr(context, 'parents', frozenset())


def test_context_of_a_self_reference() -> None:
    """Two parameters referencing their own macro: parallel self-loops."""
    me = byron.f.local_reference(backward=False, loop=True, forward=False)
    twice = byron.f.macro('loop {a} {b}', a=me, b=me)
    top_frame = byron.f.sequence([twice])
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    (node,) = find(individual, twice)
    context = get_context(NodeReference(individual.genome, node))
    assert context.references == context.referenced == {node}
    assert node not in context.parents | context.descendants | context.siblings


@pytest.fixture(scope='module')
def programs_with_globals() -> list[Individual]:
    """Programs whose global references reach variables in other subtrees.

    Creating a target adds a new variable as a separate tree below
    `NODE_ZERO`, so references also cross subtrees.
    """
    variable = byron.f.macro('var {_node}', _label='')
    use = byron.f.macro('use {v}', v=byron.f.global_reference(variable, creative_zeal=1))
    copy = byron.f.macro('{a} = {b}', a=byron.f.global_reference(variable), b=byron.f.global_reference(variable))
    top_frame = byron.f.sequence([byron.f.bunch([variable], size=2), byron.f.bunch([use, copy], size=(5, 15))])
    byron.rrandom.seed(42)
    return [random_individual(top_frame=top_frame)[0] for _ in range(10)]


def test_context_is_consistent(programs_with_globals: list[Individual]) -> None:
    """The five sets agree with each other, for every node of every program."""
    crossing = multiple = 0
    for individual in programs_with_globals:
        G = individual.genome
        contexts = {n: get_context(NodeReference(G, n)) for n in G}
        assert contexts[NODE_ZERO].descendants == frozenset(G) - {NODE_ZERO}
        for node, context in contexts.items():
            assert node not in context.parents | context.descendants | context.siblings
            assert not context.parents & context.descendants
            assert not context.siblings & (context.parents | context.descendants)
            assert node == NODE_ZERO or NODE_ZERO in context.parents
            assert all(node in contexts[p].descendants for p in context.parents)
            assert all(node in contexts[d].parents for d in context.descendants)
            assert all(contexts[s].parents == context.parents for s in context.siblings)
            assert all(node in contexts[r].referenced for r in context.references)
            assert all(node in contexts[r].references for r in context.referenced)
            # frames have no parameters, so they reference nothing
            assert not context.references or G.nodes[node]['_type'] == byron.global_symbols.MACRO
            # only NODE_ZERO in common: the reference crosses two subtrees
            crossing += sum(not (contexts[r].parents & (context.parents - {NODE_ZERO})) for r in context.references)
            multiple += len(context.referenced) > 1
    assert crossing > 0, "no reference crosses subtrees"
    assert multiple > 0, "no node is referenced by more than one node"
