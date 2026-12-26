# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for `swap_frame`, the crossover that swaps whole subtrees."""

from inspect import signature

import pytest

import byron
from byron.classes.frame import FrameABC, MacroBunch
from byron.classes.individual import Individual
from byron.classes.node import NODE_ZERO
from byron.classes.parameter import ParameterStructuralABC
from byron.global_symbols import LINK
from byron.operators import frame_xovers as fx
from byron.operators.xover_tools import _children, _context, _has_legal_target, _subtree
from byron.registry import GENETIC_OPERATORS
from byron.tools.graph import get_predecessor
from byron.tools.selector import select_nodes
from byron.user_messages import ByronOperatorFailure

VARIANTS = {'exact': None, 'approx_1': 2, 'approx_2': 3, 'any': 1}
NAMES = [f"swap_frame_{v}" for v in VARIANTS]


# =[ GRAMMARS AND HELPERS ]===================================================


@pytest.fixture(scope='module')
def assembly() -> type[FrameABC]:
    """An assembly-like program: jumps, calls and conditions in two blocks.

    The same bunch class appears in two different sequences, so its context
    of length 2 differs, while its context of length 1 does not.
    """
    g = byron.g
    var = g.macro('{v}', v=g.choice_parameter(['x', 'y', 'z', 'w']))
    cond = g.sequence([var, g.macro(' {o} ', o=g.choice_parameter(['<', '>', '=='])), var])
    add = g.macro('add {v}, {n}', v=g.choice_parameter(['x', 'y']), n=g.integer_parameter(1, 100))
    jmp = g.macro('jmp {t}', t=g.local_reference(backward=True, loop=False, forward=False))
    branch = g.macro(
        'if {c} goto {t}', c=g.frame_parameter(cond), t=g.local_reference(backward=False, loop=False, forward=True)
    )
    proc = g.sequence([g.macro('proc_{_node}:', _label=''), g.bunch([add], size=(1, 3)), g.macro('ret')])
    call = g.macro('call proc_{p}', p=g.global_reference(proc, creative_zeal=1, first_macro=True))
    body = g.bunch([add, jmp, branch, call], size=(3, 9), name='FxAsmBody')
    first = g.sequence([g.macro('first:'), body], name='FxAsmFirst')
    second = g.sequence([g.macro('second:'), body], name='FxAsmSecond')
    return g.sequence([first, second, g.macro('halt')], name='FxAsm')


def _population(top_frame: type[FrameABC], n: int, seed: int) -> list[Individual]:
    """Some random individuals; the list keeps their genomes alive."""
    byron.rrandom.seed(seed)
    return [byron.op.generate_individual(top_frame) for _ in range(n)]


def lines(individual: Individual) -> list[str]:
    """The phenotype, without the header and the empty lines."""
    text = individual.create_phenotype({'$dump_header': False})
    return [line.strip() for line in text.splitlines() if line.strip()]


def references(individual: Individual) -> list[ParameterStructuralABC]:
    """The structural parameters of an individual."""
    G = individual.genome
    return [p for n in G for p in G.nodes[n].values() if isinstance(p, ParameterStructuralABC)]


@pytest.fixture
def chosen(monkeypatch: pytest.MonkeyPatch) -> list[tuple[int, int]]:
    """Records the pairs of nodes that `_choose_pair` draws."""
    pairs = list()
    choose = fx._choose_pair

    def spy(*args: object) -> tuple[int, int]:
        pairs.append(choose(*args))
        return pairs[-1]

    monkeypatch.setattr(fx, '_choose_pair', spy)
    return pairs


# =[ REGISTRATION ]===========================================================


def test_only_the_variants_are_exported() -> None:
    # `__all__` is sorted: the order of the operators is the one of definition
    assert fx.__all__ == sorted(NAMES)


def test_variants_are_the_last_built_in_operators() -> None:
    names = [o.__name__ for o in byron.status.get_operators()]
    assert names[-len(NAMES) :] == NAMES
    for name in NAMES:
        op = GENETIC_OPERATORS[(fx.__name__, name)]
        assert op is getattr(fx, name)
        assert op.num_parents == 2


@pytest.mark.parametrize('variant', VARIANTS)
def test_variant_sets_limit_context(variant: str, assembly: type[FrameABC], monkeypatch: pytest.MonkeyPatch) -> None:
    seen = list()

    def fake(parent1: Individual, parent2: Individual, *args: object, **kwargs: object) -> list[Individual]:
        seen.append((args, kwargs))
        return []

    monkeypatch.setattr(fx, '_swap_frame', fake)
    parents = _population(assembly, 2, 0)
    getattr(fx, f"swap_frame_{variant}")(*parents)
    assert seen == [((), {'limit_context': VARIANTS[variant]})]


@pytest.mark.parametrize('variant', VARIANTS)
def test_variant_takes_no_strength(variant: str) -> None:
    assert list(signature(getattr(fx, f"swap_frame_{variant}")).parameters) == ['parent1', 'parent2']


# =[ THE OFFSPRING ]==========================================================


@pytest.mark.parametrize('name', NAMES)
def test_offspring_are_valid(name: str, assembly: type[FrameABC]) -> None:
    """Whatever the number of offspring, they have legal references."""
    individuals = _population(assembly, 30, 7)
    successes = 0
    for parent1, parent2 in zip(individuals[::2], individuals[1::2]):
        before = lines(parent1), lines(parent2)
        offspring = getattr(fx, name)(parent1, parent2)
        successes += bool(offspring)
        for child in offspring:
            assert all(r.graph is child.genome and _has_legal_target(r) for r in references(child))
            G = child.genome
            for bunch in select_nodes(G, element=MacroBunch):
                size = G.nodes[bunch]['_selement'].SIZE
                assert size[0] <= len(_children(G, bunch)) < size[1]
        assert (lines(parent1), lines(parent2)) == before  # the parents are untouched
    assert successes


def test_swap_of_a_single_macro_exchanges_its_values() -> None:
    """The special case of the old `swap_selement`.

    Two macros, so that a child is never a copy of the other parent, which
    the wrapper would drop as a no-op.
    """
    value = byron.g.integer_parameter(0, 1_000_000)
    top = byron.g.sequence([byron.g.macro('a {v}', v=value), byron.g.macro('b {v}', v=value)])
    p1, p2 = _population(top, 2, 20)
    (a1, b1), (a2, b2) = lines(p1), lines(p2)
    assert a1 != a2 and b1 != b2
    offspring = fx.swap_frame_exact(p1, p2)
    assert offspring
    assert all(lines(o) in ([a2, b1], [a1, b2]) for o in offspring)


def test_a_swap_that_copies_a_parent_aborts() -> None:
    """With a single macro, each child would be a copy of the other parent."""
    top = byron.g.sequence([byron.g.macro('{v}', v=byron.g.integer_parameter(0, 1_000_000))])
    p1, p2 = _population(top, 2, 20)
    assert lines(p1) != lines(p2)
    assert fx.swap_frame_exact(p1, p2) == []


def test_identical_subtrees_abort() -> None:
    top = byron.g.sequence([byron.g.macro('{v}', v=byron.g.integer_parameter(0, 1_000_000))])
    (p1,) = _population(top, 1, 21)
    for name in NAMES:
        assert getattr(fx, name)(p1, p1) == []


def test_no_candidate_aborts() -> None:
    """Macros without parameters are never swapped, nor is the body."""
    top = byron.g.sequence([byron.g.macro('nop'), byron.g.macro('halt')])
    p1, p2 = _population(top, 2, 0)
    for name in NAMES:
        assert getattr(fx, name)(p1, p2) == []


def test_the_body_is_never_swapped(assembly: type[FrameABC], chosen: list[tuple[int, int]]) -> None:
    individuals = _population(assembly, 20, 4)
    for parent1, parent2 in zip(individuals[::2], individuals[1::2]):
        try:
            fx._swap_frame(parent1, parent2, limit_context=None)
        except ByronOperatorFailure:
            continue
        node1, node2 = chosen[-1]
        # the body is the first tree hung from node zero
        assert node1 != _children(parent1.genome, NODE_ZERO)[0]
        assert node2 != _children(parent2.genome, NODE_ZERO)[0]
    assert chosen


def test_swap_keeps_the_position() -> None:
    """The new subtree takes the place of the old one, not the last one."""
    pro = byron.g.alternative([byron.g.macro('pro {x}', x=byron.g.integer_parameter(0, 1000))])
    mid = byron.g.macro('mid {x}', x=byron.g.integer_parameter(0, 1000))
    top = byron.g.sequence([pro, mid, byron.g.macro('epilogue')])
    offspring = 0
    for p1, p2 in zip(*[iter(_population(top, 60, 8))] * 2):
        for o in fx.swap_frame_any(p1, p2):
            offspring += 1
            assert lines(o)[0].startswith('pro') and lines(o)[1].startswith('mid') and lines(o)[-1] == 'epilogue'
    assert offspring


def test_swap_copies_the_called_procedures() -> None:
    """A swapped call, or procedure, gives the donor's procedure."""
    body = byron.g.macro('proc {x}', x=byron.g.integer_parameter(0, 1_000_000))
    procedure = byron.g.sequence([body, byron.g.macro('ret')], name='FxSwapProc')
    call = byron.g.macro('call {p}', p=byron.g.global_reference(procedure, creative_zeal=1, first_macro=True))
    top = byron.g.sequence([call])
    for p1, p2 in zip(*[iter(_population(top, 40, 23))] * 2):
        for o, donor in zip(fx.swap_frame_exact(p1, p2), (p2, p1)):
            assert [x for x in lines(o) if x.startswith('proc')] == [x for x in lines(donor) if x.startswith('proc')]
            assert all(r.value in o.genome for r in references(o))


def test_root_local_reference_keeps_its_offset(chosen: list[tuple[int, int]]) -> None:
    """A swapped jump points to the sibling at the same offset."""
    add = byron.g.macro('add {r}', r=byron.g.integer_parameter(0, 1_000_000))
    jmp = byron.g.macro(
        'jmp {t} {r}',
        t=byron.g.local_reference(backward=True, loop=False, forward=False),
        r=byron.g.integer_parameter(0, 1_000_000),
    )
    top = byron.g.sequence([byron.g.bunch([add, jmp], size=(6, 7))])
    checked = 0
    for p1, p2 in zip(*[iter(_population(top, 120, 6))] * 2):
        try:
            child, _ = fx._swap_frame(p1, p2, limit_context=None)
        except ByronOperatorFailure:
            continue
        node1, node2 = chosen[-1]
        D = p2.genome
        if 't' not in D.nodes[node2]:
            continue  # not a jump
        donor_siblings = _children(D, get_predecessor(byron.C.NodeReference(D, node2)))
        offset = donor_siblings.index(D.nodes[node2]['t'].value) - donor_siblings.index(node2)
        position = _children(p1.genome, get_predecessor(byron.C.NodeReference(p1.genome, node1))).index(node1)
        G = child.genome
        siblings = _children(G, next(select_nodes(G, element=MacroBunch)))
        if position + offset >= 0:
            assert G.nodes[siblings[position]]['t'].value == siblings[position + offset]
            checked += 1
    assert checked


def test_referrers_of_the_old_root_reach_the_new_one() -> None:
    """A frame parameter whose packed tree is swapped writes the new tree."""
    leaf = byron.g.sequence([byron.g.macro('{v}', v=byron.g.integer_parameter(0, 1_000_000))])
    tail = byron.g.macro('b = {w}', w=byron.g.integer_parameter(0, 1_000_000))
    top = byron.g.sequence([byron.g.macro('a = {e}', e=byron.g.frame_parameter(leaf)), tail])
    checked = 0
    for p1, p2 in zip(*[iter(_population(top, 20, 42))] * 2):
        offspring = fx.swap_frame_exact(p1, p2)
        (a1, b1), (a2, b2) = lines(p1), lines(p2)
        for o in offspring:
            assert lines(o) in ([a2, b1], [a1, b2])
            G = o.genome
            (packed,) = [v for u, v, t in G.edges(data='_type') if t == LINK]
            assert get_predecessor(byron.C.NodeReference(G, packed)) == NODE_ZERO
            checked += 1
    assert checked


# =[ CONTEXT ]================================================================


@pytest.mark.parametrize(('limit_context', 'differ'), [(None, False), (3, False), (2, True), (1, True)])
def test_choose_pair(limit_context: int | None, differ: bool, assembly: type[FrameABC]) -> None:
    """Paired nodes share `limit_context` classes, and may differ above.

    With 1, two bunches of the two sequences may be paired, and with 2 two
    macros of those bunches; with 3, the sequences are part of the context.
    """
    p1, p2 = _population(assembly, 2, 1)
    G1, G2 = p1.genome, p2.genome
    seen = set()
    for _ in range(500):
        n1, n2 = fx._choose_pair(G1, G2, limit_context)
        assert _context(G1, n1, limit_context) == _context(G2, n2, limit_context)
        assert type(G1.nodes[n1]['_selement']) is type(G2.nodes[n2]['_selement'])
        seen.add(_context(G1, n1, None) != _context(G2, n2, None))
    assert (True in seen) == differ


def test_subtrees_are_copied_whole(assembly: type[FrameABC], chosen: list[tuple[int, int]]) -> None:
    """Each offspring holds a copy of the donor's subtree, of the same size."""
    individuals = _population(assembly, 40, 9)
    for parent1, parent2 in zip(individuals[::2], individuals[1::2]):
        try:
            offspring = fx._swap_frame(parent1, parent2, limit_context=1)
        except ByronOperatorFailure:
            continue
        nodes = chosen[-1]
        for receiver, child in enumerate(offspring):
            D = (parent2, parent1)[receiver].genome
            size = len(_subtree(D, nodes[1 - receiver]))
            G = child.genome
            assert any(
                len(_subtree(G, n)) == size
                and type(G.nodes[n]['_selement']) is type(D.nodes[nodes[1 - receiver]]['_selement'])
                for n in select_nodes(G)
            )
