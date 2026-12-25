# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for the crossovers between macro bunches."""

from collections.abc import Callable
from inspect import signature
from itertools import product

import pytest

import byron
from byron.classes.frame import FrameABC, MacroBunch
from byron.classes.individual import Individual
from byron.classes.parameter import ParameterABC, ParameterStructuralABC
from byron.operators import macro_bunch_xovers as mbx
from byron.operators.xover_tools import (
    _children,
    _has_legal_target,
    _is_global_reference,
    _is_local_reference,
    _root,
    _subtree,
)
from byron.registry import GENETIC_OPERATORS
from byron.tools.selector import select_nodes
from byron.user_messages import ByronOperatorFailure

CROSSOVERS = ['swap', 'one_cut_equal', 'one_cut_different', 'two_cut', 'uniform']
VARIANTS = {'exact': None, 'approx_1': 2, 'approx_2': 3, 'any': 1}
NAMES = [f"macro_bunch_{c}_{v}" for c, v in product(CROSSOVERS, VARIANTS)]
# the crossovers that use the strength of the mutations
STRENGTH_CROSSOVERS = ('swap', 'uniform')


# =[ GRAMMARS ]===============================================================


@pytest.fixture(scope='module')
def plain() -> type[FrameABC]:
    """A single bunch of additions, without references."""
    add = byron.g.macro(
        'add {v}, {n}', v=byron.g.choice_parameter(['x', 'y', 'z']), n=byron.g.integer_parameter(0, 100)
    )
    return byron.g.sequence([byron.g.bunch([add], size=(2, 9), name='MbxPlainBody')], name='MbxPlain')


@pytest.fixture(scope='module')
def assembly() -> type[FrameABC]:
    """An assembly-like program: jumps, calls and conditions in two blocks.

    The same bunch class appears in two different sequences, so its context
    of length 2 differs, while its context of length 1 does not.
    """
    g = byron.g
    var = g.macro('{v}', v=g.choice_parameter(['x', 'y']))
    cond = g.sequence([var, g.macro(' {o} ', o=g.choice_parameter(['<', '>'])), var])
    add = g.macro('add {v}, {n}', v=g.choice_parameter(['x', 'y']), n=g.integer_parameter(1, 4))
    jmp = g.macro('jmp {t}', t=g.local_reference(backward=True, loop=False, forward=False))
    branch = g.macro(
        'if {c} goto {t}', c=g.frame_parameter(cond), t=g.local_reference(backward=False, loop=False, forward=True)
    )
    proc = g.sequence([g.macro('proc_{_node}:', _label=''), g.bunch([add], size=(1, 3)), g.macro('ret')])
    call = g.macro('call proc_{p}', p=g.global_reference(proc, creative_zeal=1, first_macro=True))
    body = g.bunch([add, jmp, branch, call], size=(3, 9), name='MbxAsmBody')
    first = g.sequence([g.macro('first:'), body], name='MbxAsmFirst')
    second = g.sequence([g.macro('second:'), body], name='MbxAsmSecond')
    return g.sequence([first, second, g.macro('halt')], name='MbxAsm')


def _population(top_frame: type[FrameABC], n: int, seed: int) -> list[Individual]:
    """Some random individuals; the list keeps their genomes alive."""
    byron.rrandom.seed(seed)
    return [byron.op.generate_individual(top_frame) for _ in range(n)]


def _bunches(individual: Individual) -> list[int]:
    """The macro bunches of an individual, in preorder."""
    return list(select_nodes(individual.genome, element=MacroBunch))


def _macros(individual: Individual, bunch: int) -> list[tuple]:
    """The values of the plain parameters of the macros of a bunch."""
    G = individual.genome
    return [
        tuple(repr(p.value) for _, p in sorted(G.nodes[c].items()) if isinstance(p, ParameterABC))
        for c in _children(G, bunch)
    ]


def _plain_pair(plain: type[FrameABC], seed: int) -> tuple[list[Individual], list[tuple], list[tuple]]:
    """Two random individuals of `plain`, with the macros of their bunches."""
    parents = _population(plain, 2, seed)
    return parents, _macros(parents[0], _bunches(parents[0])[0]), _macros(parents[1], _bunches(parents[1])[0])


# =[ REGISTRATION ]===========================================================


def test_only_the_variants_are_exported() -> None:
    # `__all__` is sorted: the order of the operators is the one of definition
    assert mbx.__all__ == sorted(NAMES)


def test_variants_are_built_in_crossovers() -> None:
    names = [o.__name__ for o in byron.status.get_operators()]
    start = names.index(NAMES[0])  # after the mutations, before swap_frame
    assert names[start : start + len(NAMES)] == NAMES
    for name in NAMES:
        op = GENETIC_OPERATORS[(mbx.__name__, name)]
        assert op is getattr(mbx, name)
        assert op.num_parents == 2


@pytest.mark.parametrize('name', NAMES)
def test_variant_sets_limit_context(name: str, plain: type[FrameABC], monkeypatch: pytest.MonkeyPatch) -> None:
    crossover, variant = next((c, v) for c, v in product(CROSSOVERS, VARIANTS) if name == f"macro_bunch_{c}_{v}")
    seen = list()

    def fake(parent1: Individual, parent2: Individual, *args: object, **kwargs: object) -> list[Individual]:
        seen.append((args, kwargs))
        return []

    monkeypatch.setattr(mbx, f"_{crossover}", fake)
    parents = _population(plain, 2, 0)
    if crossover in STRENGTH_CROSSOVERS:
        getattr(mbx, name)(*parents, strength=0.3, limit_context=99, foo='bar')
        assert seen == [((), {'strength': 0.3, 'limit_context': VARIANTS[variant], 'foo': 'bar'})]
    else:
        getattr(mbx, name)(*parents)
        assert seen == [((), {'limit_context': VARIANTS[variant]})]


@pytest.mark.parametrize('name', NAMES)
def test_strength_only_where_used(name: str) -> None:
    """Only the swap and the uniform crossovers take a `strength`."""
    crossover = next(c for c, v in product(CROSSOVERS, VARIANTS) if name == f"macro_bunch_{c}_{v}")
    assert ('strength' in signature(getattr(mbx, name)).parameters) == (crossover in STRENGTH_CROSSOVERS)


# =[ THE OFFSPRING ]==========================================================


@pytest.mark.parametrize('name', NAMES)
def test_offspring_are_valid(name: str, assembly: type[FrameABC]) -> None:
    """Whatever the number of offspring, none is invalid."""
    individuals = _population(assembly, 12, 7)
    takes_strength = 'strength' in signature(getattr(mbx, name)).parameters
    strengths = [{'strength': 1.0}, {'strength': 0.5}] if takes_strength else [{}]
    successes = 0
    for parent1, parent2 in zip(individuals[::2], individuals[1::2]):
        for kwargs in strengths:
            offspring = getattr(mbx, name)(parent1, parent2, **kwargs)
            successes += bool(offspring)
            for individual in offspring:
                G = individual.genome
                for node in G:
                    for param in G.nodes[node].values():
                        if isinstance(param, ParameterStructuralABC):
                            assert _has_legal_target(param)
                for bunch in _bunches(individual):
                    size = G.nodes[bunch]['_selement'].SIZE
                    assert size[0] <= len(_children(G, bunch)) < size[1]
    assert successes


@pytest.mark.parametrize('seed', range(10))
def test_swap(seed: int, plain: type[FrameABC]) -> None:
    parents, a, b = _plain_pair(plain, seed)
    try:
        offspring = mbx._swap(*parents, strength=0.7, limit_context=None)
    except ByronOperatorFailure:
        return
    o1, o2 = (_macros(o, _bunches(o)[0]) for o in offspring)
    assert (len(o1), len(o2)) == (len(a), len(b))
    common = min(len(a), len(b))
    assert all((o1[i], o2[i]) in ((a[i], b[i]), (b[i], a[i])) for i in range(common))
    assert o1[common:] == a[common:] and o2[common:] == b[common:]


@pytest.mark.parametrize('seed', range(10))
def test_one_cut_equal(seed: int, plain: type[FrameABC]) -> None:
    byron.rrandom.seed(seed)
    individuals = _population(plain, 30, seed)
    # two parents with bunches of the same size
    parents = next(
        (p, q)
        for p in individuals
        for q in individuals
        if p is not q and len(_macros(p, _bunches(p)[0])) == len(_macros(q, _bunches(q)[0]))
    )
    a, b = (_macros(p, _bunches(p)[0]) for p in parents)
    try:
        offspring = mbx._one_cut_equal(*parents, limit_context=None)
    except ByronOperatorFailure:
        return
    o1, o2 = (_macros(o, _bunches(o)[0]) for o in offspring)
    assert any(o1 == a[:p] + b[p:] and o2 == b[:p] + a[p:] for p in range(1, len(a)))


@pytest.mark.parametrize('seed', range(10))
def test_one_cut_different(seed: int, plain: type[FrameABC]) -> None:
    parents, a, b = _plain_pair(plain, seed)
    try:
        offspring = mbx._one_cut_different(*parents, limit_context=None)
    except ByronOperatorFailure:
        return
    o1, o2 = (_macros(o, _bunches(o)[0]) for o in offspring)
    cuts = product(range(len(a) + 1), range(len(b) + 1))
    assert any(o1 == a[:p1] + b[p2:] and o2 == b[:p2] + a[p1:] for p1, p2 in cuts)
    assert 2 <= len(o1) <= 8 and 2 <= len(o2) <= 8


@pytest.mark.parametrize('seed', range(10))
def test_two_cut(seed: int, plain: type[FrameABC]) -> None:
    parents, a, b = _plain_pair(plain, seed)
    try:
        offspring = mbx._two_cut(*parents, limit_context=None)
    except ByronOperatorFailure:
        return
    o1, o2 = (_macros(o, _bunches(o)[0]) for o in offspring)
    segments1 = [(s, e) for s in range(len(a)) for e in range(s + 1, len(a) + 1)]
    segments2 = [(s, e) for s in range(len(b)) for e in range(s + 1, len(b) + 1)]
    assert any(
        o1 == a[:s1] + b[s2:e2] + a[e1:] and o2 == b[:s2] + a[s1:e1] + b[e2:]
        for (s1, e1), (s2, e2) in product(segments1, segments2)
    )
    assert 2 <= len(o1) <= 8 and 2 <= len(o2) <= 8


@pytest.mark.parametrize('seed', range(10))
def test_uniform(seed: int, plain: type[FrameABC]) -> None:
    individuals = _population(plain, 30, seed)
    parents = next(
        (p, q)
        for p in individuals
        for q in individuals
        if p is not q and len(_macros(p, _bunches(p)[0])) == len(_macros(q, _bunches(q)[0]))
    )
    a, b = (_macros(p, _bunches(p)[0]) for p in parents)
    try:
        offspring = mbx._uniform(*parents, limit_context=None)
    except ByronOperatorFailure:
        return
    o1, o2 = (_macros(o, _bunches(o)[0]) for o in offspring)
    assert all((o1[i], o2[i]) in ((a[i], b[i]), (b[i], a[i])) for i in range(len(a)))


def test_no_compatible_bunch() -> None:
    """Without macro bunches, every crossover aborts."""
    top = byron.g.sequence([byron.g.macro('x {v}', v=byron.g.integer_parameter(0, 9))], name='MbxNoBunch')
    parents = _population(top, 2, 0)
    for name in NAMES:
        assert getattr(mbx, name)(*parents) == []


# =[ REFERENCES ]=============================================================


def _fixed_draw(cut: int) -> Callable:
    """A draw of a one-cut plan at `cut`, for both bunches."""

    def draw(n1: int, n2: int, size: tuple[int, int]) -> tuple[list, list]:
        return mbx._join((0, 0, cut), (1, cut, n2)), mbx._join((1, 0, cut), (0, cut, n1))

    return draw


def test_copied_macros_keep_offsets_and_procedures(assembly: type[FrameABC], monkeypatch: pytest.MonkeyPatch) -> None:
    """A copied macro keeps the offset of its jump and copies its procedure."""
    chosen = list()

    def choose_pair(*args: object) -> tuple[int, int]:
        chosen.append(choose(*args))
        return chosen[-1]

    choose = mbx._choose_pair
    monkeypatch.setattr(mbx, '_choose_pair', choose_pair)

    def draw(n1: int, n2: int, size: tuple[int, int]) -> tuple[list, list]:
        # each offspring takes the whole bunch of the donor, so every macro
        # keeps its position
        return mbx._join((1, 0, n2)), mbx._join((0, 0, n1))

    individuals = _population(assembly, 40, 5)
    jumps = calls = 0
    for parent1, parent2 in zip(individuals[::2], individuals[1::2]):
        try:
            offspring = mbx._crossover(parent1, parent2, None, lambda n1, n2, size: True, draw)
        except ByronOperatorFailure:
            continue
        bunches = chosen[-1]
        for receiver, (child, donor) in enumerate(((offspring[0], parent2), (offspring[1], parent1))):
            G, D = child.genome, donor.genome
            # the bunches of the body come first in preorder, before the
            # trees that the crossover hung from node zero
            index = _bunches((parent1, parent2)[receiver]).index(bunches[receiver])
            new_bunch = _bunches(child)[index]
            new_macros, old_macros = _children(G, new_bunch), _children(D, bunches[1 - receiver])
            assert len(new_macros) == len(old_macros)
            for new, old in zip(new_macros, old_macros):
                for key, param in D.nodes[old].items():
                    if not isinstance(param, ParameterStructuralABC) or param.value is None:
                        continue
                    copy = G.nodes[new][key]
                    if _is_local_reference(param):
                        assert new_macros.index(copy.value) == old_macros.index(param.value)
                        jumps += 1
                    elif _is_global_reference(param):
                        root, copy_root = _root(D, param.value), _root(G, copy.value)
                        if type(D.nodes[root]['_selement']) is D.graph['top_frame']:
                            continue
                        classes = [type(D.nodes[n]['_selement']) for n in _subtree(D, root)]
                        assert [type(G.nodes[n]['_selement']) for n in _subtree(G, copy_root)] == classes
                        assert _subtree(G, copy_root).index(copy.value) == _subtree(D, root).index(param.value)
                        calls += 1
    assert jumps and calls


def test_out_of_range_offsets_get_a_legal_target(assembly: type[FrameABC]) -> None:
    """A jump moved before its target is repaired, or the crossover aborts."""
    individuals = _population(assembly, 40, 11)
    for parent1, parent2 in zip(individuals[::2], individuals[1::2]):
        try:
            offspring = mbx._crossover(parent1, parent2, None, lambda n1, n2, size: min(n1, n2) >= 1, _fixed_draw(0))
        except ByronOperatorFailure:
            continue
        for child in offspring:
            G = child.genome
            for node in G:
                for param in G.nodes[node].values():
                    if isinstance(param, ParameterStructuralABC):
                        assert _has_legal_target(param)


# =[ CONTEXT ]================================================================


def test_context(assembly: type[FrameABC]) -> None:
    (individual,) = _population(assembly, 1, 0)
    G = individual.genome
    first, second = _bunches(individual)[:2]
    assert mbx._context(G, first, 1) == mbx._context(G, second, 1) == (type(G.nodes[first]['_selement']),)
    assert mbx._context(G, first, 2) != mbx._context(G, second, 2)
    assert mbx._context(G, first, 3) != mbx._context(G, second, 3)
    assert mbx._context(G, first, None) == mbx._context(G, first, 0)
    assert mbx._context(G, first, None)[0].__name__ == 'MacroZero'
    assert len(mbx._context(G, first, None)) == 4


@pytest.mark.parametrize(('limit_context', 'crossed'), [(None, False), (3, False), (2, False), (1, True)])
def test_choose_pair(limit_context: int | None, crossed: bool, assembly: type[FrameABC]) -> None:
    """Bunches in different sequences are paired only with a short context."""
    parents = _population(assembly, 2, 1)
    G1, G2 = (p.genome for p in parents)
    seen = set()
    for _ in range(100):
        b1, b2 = mbx._choose_pair(G1, G2, limit_context, lambda n1, n2, size: True)
        assert type(G1.nodes[b1]['_selement']) is type(G2.nodes[b2]['_selement'])
        seen.add(mbx._context(G1, b1, 2) != mbx._context(G2, b2, 2))
    assert (True in seen) == crossed


def test_cuts_respect_the_sizes() -> None:
    for n1, n2 in product(range(1, 7), repeat=2):
        for cut1, cut2 in mbx._one_cuts(n1, n2, (2, 5)):
            assert 2 <= cut1 + n2 - cut2 <= 5 and 2 <= cut2 + n1 - cut1 <= 5
            assert (cut1, cut2) not in ((0, 0), (n1, n2))
        for length1, length2, weight in mbx._two_cut_lengths(n1, n2, (2, 5)):
            assert 2 <= n1 - length1 + length2 <= 5 and 2 <= n2 - length2 + length1 <= 5
            assert weight == (n1 - length1 + 1) * (n2 - length2 + 1)
    assert mbx._one_cuts(1, 1, (1, 2)) == []
