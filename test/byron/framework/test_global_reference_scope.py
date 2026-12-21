# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests of the scope of global references: the targets, and the bunches
where new targets are created, are restricted to an enclosing frame."""

import pytest

import byron
from byron.classes.individual import Individual
from byron.global_symbols import LINK
from byron.operators.frame_xovers import swap_frame_any, swap_frame_exact
from byron.operators.initializers import random_individual
from byron.tools.providers import provide_tags
from byron.user_messages import ByronError


def _grammar(tag: str, scope: object) -> tuple[type, type, type]:
    """A program of two instances of the same function, with a scoped use."""
    variable = byron.f.macro(f'var_{tag} {{_node}}', _label='')
    use = byron.f.macro(f'use_{tag} {{v}}', v=byron.f.global_reference(variable, scope=scope))
    function = byron.f.sequence(
        [byron.f.bunch([variable], size=(0, 6, 0)), byron.f.bunch([use], size=(2, 6))],
        name=f'function_{tag}',
    )
    return byron.f.sequence([function, function]), use, function


def _links(individual: Individual, use: type) -> list[tuple[int, int]]:
    """Lists the links of the scoped references, as (source, target)."""
    G = individual.genome
    return [(u, v) for u, v, t in G.edges(data='_type') if t == LINK and type(G.nodes[u]['_selement']) is use]


def _function_of(individual: Individual, node: int, function: type) -> object:
    """Returns the instance of `function` that encloses a node."""
    G = individual.genome
    provide_tags(G, '_path', force=True)
    return next(e for e in reversed(G.nodes[node]['_path']) if type(e) is function)


def _crossings(individuals: list[Individual], use: type, function: type) -> int:
    """Counts the links that leave the function of their reference."""
    return sum(
        _function_of(i, u, function) is not _function_of(i, v, function) for i in individuals for u, v in _links(i, use)
    )


@pytest.mark.parametrize('kind', ['int', 'name'])
def test_links_stay_in_their_function(kind):
    # the use is in a bunch (level 0) inside the function (level 1)
    tag = f'in_{kind}'
    scope = 1 if kind == 'int' else f'function_{tag}'
    top_frame, use, function = _grammar(tag, scope)
    byron.rrandom.seed(42)
    individuals = [random_individual(top_frame=top_frame)[0] for _ in range(20)]
    assert sum(len(_links(i, use)) for i in individuals) > 0
    assert _crossings(individuals, use, function) == 0


@pytest.mark.filterwarnings('ignore::byron.user_messages.messaging.ByronPerformanceWarning')
def test_class_scope():
    # a frame class exists only after the elements it contains, so a class
    # given as a scope can never enclose the reference
    variable = byron.f.macro('var_cls {_node}', _label='')
    inner = byron.f.bunch([variable], size=(0, 6, 0))
    holder = byron.f.sequence([inner], name='holder_cls')
    use = byron.f.macro('use_cls {v}', v=byron.f.global_reference(variable, scope=holder))
    function = byron.f.sequence([holder, byron.f.bunch([use], size=(2, 6))], name='function_cls')
    top_frame = byron.f.sequence([function, function])
    # the use is not inside `holder`: no frame of that class encloses it
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr('byron.operators.initializers.MAX_ATTEMPTS', 50)
        with pytest.raises(ByronError):
            random_individual(top_frame=top_frame)


def test_large_scope_is_the_outermost_frame():
    top_frame, use, function = _grammar('clamp', 99)
    byron.rrandom.seed(42)
    individuals = [random_individual(top_frame=top_frame)[0] for _ in range(20)]
    # the whole program is in scope, so links cross the two functions
    assert _crossings(individuals, use, function) > 0


@pytest.mark.filterwarnings('ignore::byron.user_messages.messaging.ByronPerformanceWarning')
def test_a_name_that_encloses_nothing_fails(monkeypatch):
    monkeypatch.setattr('byron.operators.initializers.MAX_ATTEMPTS', 50)
    top_frame, _, _ = _grammar('nowhere', 'no_such_frame')
    byron.rrandom.seed(42)
    with pytest.raises(ByronError):
        random_individual(top_frame=top_frame)


def test_crossover_keeps_the_links_in_scope():
    top_frame, use, function = _grammar('cross', 1)
    byron.rrandom.seed(42)
    parents = [random_individual(top_frame=top_frame)[0] for _ in range(10)]
    offspring = list()
    for k in range(30):
        # _any may move a macro to another function, out of its old scope
        for crossover in (swap_frame_exact, swap_frame_any):
            offspring += crossover(parents[k % 10], parents[(k + 1) % 10])
    assert offspring
    assert _crossings(offspring, use, function) == 0


def test_no_scope_is_the_same_reference():
    variable = byron.f.macro('var_none {_node}', _label='')
    assert byron.f.global_reference(variable) is byron.f.global_reference(variable, scope=None)


@pytest.mark.paranoia
@pytest.mark.parametrize('scope', [-1, True, 1.5])
def test_invalid_scope(scope):
    variable = byron.f.macro('var_bad {_node}', _label='')
    with pytest.raises(AssertionError):
        byron.f.global_reference(variable, scope=scope)
