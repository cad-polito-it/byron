# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Contract tests for the built-in genetic operators.

Every operator discovered by `byron.status.get_operators()` is run on a small
grammar without structural references (crossovers with references are
covered by `test/byron/operators/test_macro_bunch_xovers.py` and
`test/byron/operators/test_frame_xovers.py`). The offspring must be valid
and consistent, and the parents must be left untouched.
"""

from collections.abc import Callable

import networkx as nx
import pytest
from conftest import reset_operator_statistics

import byron
from byron.classes import FrameBunch, MacroBunch, NodeReference, ParameterABC
from byron.classes.individual import Individual
from byron.global_symbols import LINK
from byron.operators.initializers import generate_individual, random_individual
from byron.operators.mutations import _parameter_kinds, shuffle_frame, shuffle_macrobunch
from byron.randy.main import Randy
from byron.tools.graph import get_successors
from byron.user_messages import ByronOperatorFailure

NUM_PARENTS = 6
NUM_CALLS = 10

OPERATORS = byron.status.get_operators()
MUTATIONS = [op for op in OPERATORS if op.num_parents == 1]
CROSSOVERS = [op for op in OPERATORS if op.num_parents == 2]
# the type of parameter that each parameter mutation changes
PARAMETER_KINDS = {f'parameter_mutation_{kind}': parameter for kind, parameter in _parameter_kinds()}


def _operator_id(op: Callable) -> str:
    """Names a parametrized test after the operator."""
    return op.__name__


def phenotype(individual: Individual) -> str:
    """Returns the phenotype without the header, which holds a timestamp."""
    return individual.create_phenotype().split('\n', 1)[1]


def get_bunch(individual: Individual, kind: type = MacroBunch) -> tuple[int, tuple[int, ...]]:
    """Returns the first bunch node of the given kind and its children."""
    G = individual.genome
    node = next(n for n in G if isinstance(G.nodes[n]['_selement'], kind))
    return node, get_successors(NodeReference(G, node))


def get_parent_label(child: Individual, node: int) -> int:
    """Returns the label of a node in the parent, saved by `clone`."""
    return child.genome.nodes[node]['%old_label']


def get_node_parameters(individual: Individual, node: int) -> dict[str, ParameterABC]:
    """Returns the parameters of a node, by name."""
    return {k: v for k, v in individual.genome.nodes[node].items() if isinstance(v, ParameterABC)}


def check_consistency(individual: Individual, top_frame: type) -> None:
    """Asserts that an individual is valid and structurally sound."""
    assert individual.valid
    assert individual.run_paranoia_checks()
    assert individual.top_frame == top_frame
    assert nx.is_arborescence(individual.syntactic_tree)


@pytest.fixture(scope='module')
def top_frame() -> type:
    """A bunch of macros, a bunch of single-macro frames, and alternatives.

    The macros use integer, array and choice parameters. The bunch of frames
    gives `shuffle_frame` a section to work on, without adding a
    second bunch of macros.
    """
    integer = byron.g.macro('int {v}', v=byron.g.integer_parameter(0, 256))
    array = byron.g.macro('bits {v}', v=byron.g.array_parameter('01', 8))
    choice = byron.g.macro('op {v}', v=byron.g.choice_parameter(['add', 'sub', 'mul']))
    subsections = [byron.g.sequence([integer]), byron.g.sequence([choice])]
    either = byron.g.macro('or {v}', v=byron.g.integer_parameter(0, 256) | byron.g.array_parameter('01', 8))
    return byron.g.sequence(
        [
            byron.g.bunch([integer, array, choice], size=(3, 10)),
            byron.g.bunch(subsections, size=(2, 5)),
            either,
            integer | array,
            subsections[0] | subsections[1],
        ]
    )


@pytest.fixture
def parents(top_frame: type) -> list[Individual]:
    """A few random individuals, generated with a fixed seed."""
    byron.rrandom.seed(42)
    # `top_frame=` must be a keyword, see known bug M9
    return [generate_individual(top_frame=top_frame) for _ in range(NUM_PARENTS)]


def test_operators_are_registered() -> None:
    assert any(op.num_parents is None for op in OPERATORS)
    assert MUTATIONS
    assert CROSSOVERS
    assert all(byron.registry.get_byron_type(op) == byron.global_symbols.GENETIC_OPERATOR for op in OPERATORS)


def test_random_individual(top_frame: type) -> None:
    byron.rrandom.seed(42)
    offspring = random_individual(top_frame=top_frame)
    assert len(offspring) == 1
    check_consistency(offspring[0], top_frame)
    assert offspring[0].lineage.operator == random_individual
    assert offspring[0].finalized and not offspring[0].has_fitness


@pytest.mark.parametrize('mutation', MUTATIONS, ids=_operator_id)
def test_mutation(mutation: Callable, top_frame: type, parents: list[Individual]) -> None:
    before = [phenotype(p) for p in parents]
    successes = 0
    for k in range(NUM_CALLS):
        parent = parents[k % NUM_PARENTS]
        offspring = mutation(parent, strength=0.5)
        assert isinstance(offspring, list)
        for child in offspring:
            check_consistency(child, top_frame)
            assert child is not parent
            assert child.id != parent.id
            assert child.lineage.operator == mutation
            assert [p.id for p in child.lineage.parents] == [parent.id]
        successes += bool(offspring)
    # a parameter mutation can only abort if the grammar lacks its parameters
    kind = PARAMETER_KINDS.get(mutation.__name__)
    if kind is None or any(isinstance(q, kind) for p in parents for q in p.parameters):
        assert successes > 0, f"{mutation.__name__} never produced an offspring"
    else:
        assert successes == 0, f"{mutation.__name__} mutated a parameter that is not a {kind.__name__}"
    assert [phenotype(p) for p in parents] == before, "a parent was modified"


@pytest.mark.parametrize('crossover', CROSSOVERS, ids=_operator_id)
def test_crossover(crossover: Callable, top_frame: type, parents: list[Individual]) -> None:
    before = [phenotype(p) for p in parents]
    successes = 0
    for k in range(NUM_CALLS):
        parent1, parent2 = parents[k % NUM_PARENTS], parents[(k + 1) % NUM_PARENTS]
        offspring = crossover(parent1, parent2)
        assert isinstance(offspring, list)
        for child in offspring:
            check_consistency(child, top_frame)
            assert child.id not in (parent1.id, parent2.id)
            assert child.lineage.operator == crossover
            assert [p.id for p in child.lineage.parents] == [parent1.id, parent2.id]
        successes += bool(offspring)
    assert successes > 0, f"{crossover.__name__} never produced an offspring"
    assert [phenotype(p) for p in parents] == before, "a parent was modified"


def test_operator_statistics(parents: list[Individual]) -> None:
    mutation = byron.operators.mutations.parameter_mutation_any
    calls, offspring, aborts = mutation.stats.calls, mutation.stats.offspring, mutation.stats.aborts
    results = [mutation(p, strength=0.5) for p in parents]
    assert mutation.stats.calls == calls + len(parents)
    assert mutation.stats.offspring == offspring + sum(len(r) for r in results)
    assert mutation.stats.aborts == aborts + sum(not r for r in results)


@pytest.mark.parametrize('outcome', ['failure', 'none', 'empty'])
def test_operator_abort(outcome: str, parents: list[Individual]) -> None:
    @byron.genetic_operator(num_parents=1)
    def aborting_mutation(parent: Individual, strength: float = 1.0) -> list[Individual] | None:
        """Aborts in one of the three ways an operator can."""
        if outcome == 'failure':
            raise ByronOperatorFailure
        return None if outcome == 'none' else []

    assert aborting_mutation(parents[0], strength=1.0) == []
    assert aborting_mutation.stats.calls == 1
    assert aborting_mutation.stats.aborts == 1
    assert aborting_mutation.stats.offspring == 0


def test_invalid_offspring_are_dropped(parents: list[Individual]) -> None:
    @byron.genetic_operator(num_parents=1)
    def invalid_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
        """Returns a clone with a parameter set to an invalid value."""
        child = parent.clone
        next(p for p in child.parameters if isinstance(p.value, int))._value = -1
        return [child]

    assert invalid_mutation(parents[0], strength=1.0) == []
    assert invalid_mutation.stats.aborts == 1


def test_shuffle_macrobunch_reorders_only(parents: list[Individual]) -> None:
    byron.rrandom.seed(42)
    for parent in parents:
        offspring = shuffle_macrobunch(parent, strength=0.5)
        assert len(offspring) == 1
        child = offspring[0]
        node, before = get_bunch(parent)
        child_node, child_macros = get_bunch(child)
        after = tuple(get_parent_label(child, n) for n in child_macros)
        assert get_parent_label(child, child_node) == node
        assert after != before, "the order of the macros did not change"
        assert sorted(after) == sorted(before), "the macros are not the same"
        for n in child_macros:
            p = get_parent_label(child, n)
            assert type(child.genome.nodes[n]['_selement']) is type(parent.genome.nodes[p]['_selement'])
            assert get_node_parameters(child, n) == get_node_parameters(parent, p)


@pytest.mark.parametrize('strength', [0.01, 0.5, 1.0])
def test_shuffle_macrobunch_strength(
    strength: float, parents: list[Individual], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Counts the swaps: one at a low strength, `len(bunch) - 1` at 1."""
    draws = 0
    random_int = Randy.random_int

    def counting_random_int(self: Randy, *args: int, **kwargs: int | float | None) -> int:
        """Counts the calls to `Randy.random_int`."""
        nonlocal draws
        draws += 1
        return random_int(self, *args, **kwargs)

    monkeypatch.setattr(Randy, 'random_int', counting_random_int)
    byron.rrandom.seed(42)
    for parent in parents:
        size = len(get_bunch(parent)[1])
        draws = 0
        assert shuffle_macrobunch(parent, strength=strength)
        swaps = (draws - 1) // 2  # one draw picks the bunch, two per swap
        assert 1 <= swaps
        if strength < 0.1:
            assert swaps == 1
        elif strength == 1:
            assert swaps >= size - 1


def test_shuffle_macrobunch_keeps_references() -> None:
    jump = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=True))
    nop = byron.g.macro('nop')
    top_frame = byron.g.sequence([byron.g.bunch([jump, nop], size=(5, 10))])
    byron.rrandom.seed(42)
    for _ in range(NUM_PARENTS):
        parent = generate_individual(top_frame=top_frame)
        offspring = shuffle_macrobunch(parent, strength=1.0)
        assert len(offspring) == 1
        check_consistency(offspring[0], top_frame)
        child = offspring[0]
        # edge keys are parameter keys, which change in the clone
        links = sorted((u, v) for u, v, d in parent.genome.edges(data='_type') if d == LINK)
        assert links, "the parent has no references to check"
        assert (
            sorted(
                (get_parent_label(child, u), get_parent_label(child, v))
                for u, v, d in child.genome.edges(data='_type')
                if d == LINK
            )
            == links
        )


def test_shuffle_macrobunch_fails_on_broken_references() -> None:
    jump = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=False))
    nop = byron.g.macro('nop')
    top_frame = byron.g.sequence([byron.g.bunch([jump, nop], size=(5, 10))])
    byron.rrandom.seed(42)
    reset_operator_statistics()
    for _ in range(20):
        for child in shuffle_macrobunch(generate_individual(top_frame=top_frame), strength=1.0):
            _, order = get_bunch(child)
            # forward=False, loop=False: every jump targets an earlier macro
            assert all(order.index(v) < order.index(u) for u, v, d in child.genome.edges(data='_type') if d == LINK)
    assert shuffle_macrobunch.stats.aborts > 0, "no swap broke a reference"
    assert shuffle_macrobunch.stats.offspring > 0, "no swap kept the references"


@pytest.mark.parametrize('grammar', ['single_macro', 'no_bunch'])
def test_shuffle_macrobunch_fails(grammar: str) -> None:
    integer = byron.g.macro('int {v}', v=byron.g.integer_parameter(0, 256))
    if grammar == 'single_macro':
        top_frame = byron.g.sequence([byron.g.bunch([integer], size=(1, 2))])
    else:
        top_frame = byron.g.sequence([integer, integer])
    byron.rrandom.seed(42)
    parent = generate_individual(top_frame=top_frame)
    reset_operator_statistics()
    assert shuffle_macrobunch(parent, strength=1.0) == []
    assert shuffle_macrobunch.stats.calls == 1
    assert shuffle_macrobunch.stats.aborts == 1


@pytest.mark.parametrize('strength', [0.01, 1.0])
def test_shuffle_frame_reorders_only(strength: float, parents: list[Individual]) -> None:
    byron.rrandom.seed(42)
    done = 0
    for parent in parents:
        offspring = shuffle_frame(parent, strength=strength)
        # a swap of two subsections with the same content is a no-op, and
        # the call aborts
        if not offspring:
            continue
        done += 1
        (child,) = offspring
        node, before = get_bunch(parent, FrameBunch)
        child_node, child_frames = get_bunch(child, FrameBunch)
        after = tuple(get_parent_label(child, n) for n in child_frames)
        assert get_parent_label(child, child_node) == node
        assert sorted(after) == sorted(before), "the subsections are not the same"
        moved = sum(a != b for a, b in zip(after, before))
        assert moved == 2 if strength < 0.1 else moved >= 2
        for n in child_frames:
            # each subsection keeps its own subtree
            p = get_parent_label(child, n)
            kids = [get_parent_label(child, m) for m in get_successors(NodeReference(child.genome, n))]
            assert kids == list(get_successors(NodeReference(parent.genome, p)))
        # the bunch of macros is not touched
        assert tuple(get_parent_label(child, n) for n in get_bunch(child)[1]) == get_bunch(parent)[1]
    assert done, "every call aborted"


def test_shuffle_frame_keeps_sequence_order() -> None:
    integer = byron.g.macro('int {v}', v=byron.g.integer_parameter(0, 256))
    nop = byron.g.macro('nop')
    first, second = byron.g.sequence([integer]), byron.g.sequence([nop])
    # only the two `first` frames can trade places; `nop` stays at index 1
    top_frame = byron.g.sequence([first, nop, first, second])
    byron.rrandom.seed(42)
    reset_operator_statistics()
    for _ in range(20):
        for child in shuffle_frame(generate_individual(top_frame=top_frame), strength=0.01):
            G = child.genome
            top = next(n for n in G if type(G.nodes[n]['_selement']) is top_frame)
            children = get_successors(NodeReference(G, top))
            assert [type(G.nodes[c]['_selement']) for c in children] == list(top_frame.SEQUENCE)
    assert shuffle_frame.stats.offspring > 0, "no swap was done"


def test_shuffle_frame_swaps_macros_of_a_sequence() -> None:
    """Two macros of the same class in a sequence may trade places."""
    integer = byron.g.macro('int {v}', v=byron.g.integer_parameter(0, 1_000_000))
    top_frame = byron.g.sequence([integer, byron.g.macro('nop'), integer])
    byron.rrandom.seed(42)
    parent = generate_individual(top_frame=top_frame)
    (child,) = shuffle_frame(parent, strength=1.0)
    first, nop, last = phenotype(parent).splitlines()
    assert phenotype(child).splitlines() == [last, nop, first]


@pytest.mark.parametrize('grammar', ['no_frames', 'distinct_frames', 'backward_reference'])
def test_shuffle_frame_fails(grammar: str) -> None:
    integer = byron.g.macro('int {v}', v=byron.g.integer_parameter(0, 256))
    first, second = byron.g.sequence([integer]), byron.g.sequence([byron.g.macro('nop')])
    if grammar == 'no_frames':
        top_frame = byron.g.sequence([byron.g.bunch([integer], size=(2, 5))])
    elif grammar == 'distinct_frames':
        top_frame = byron.g.sequence([first, second])
    else:
        # the jump can only target the first frame, which every swap moves
        jump = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=False))
        top_frame = byron.g.sequence([first, jump, first])
    byron.rrandom.seed(42)
    parents = [generate_individual(top_frame=top_frame) for _ in range(5)]
    reset_operator_statistics()
    assert all(shuffle_frame(p, strength=1.0) == [] for p in parents)
    assert shuffle_frame.stats.calls == shuffle_frame.stats.aborts == len(parents)
