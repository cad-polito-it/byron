# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Local and global references as forms of an alternative of parameters.

A reference stores its target in an edge of the genome, so the individuals
must stay sound through clones, copies, checkpoints and genetic operators,
whatever the form of the alternatives.
"""

import json
from collections import Counter
from pathlib import Path

import networkx as nx
import pytest

import byron
from byron.classes.individual import Individual
from byron.classes.node_reference import NodeReference
from byron.classes.parameter import (
    ParameterAlternative,
    ParameterGlobalReferenceABC,
    ParameterIntegerABC,
    ParameterLocalReferenceABC,
)
from byron.global_symbols import LINK, SYNTAX
from byron.operators.graph_tools import fasten_subtree_parameters
from byron.operators.initializers import generate_individual
from byron.operators.mutations import parameter_alternative_mutation, parameter_mutation_any
from byron.operators.xover_tools import _copy_subtrees, _has_legal_target

g = byron.g


def make_grammar() -> type:
    """Jumps to a sibling, to a procedure or to a fixed place, or a number."""
    number = g.integer_parameter(0, 1_000_000)
    ret = g.macro('ret')
    procedure = g.sequence([g.macro('proc_{_node}:', _label=''), g.bunch([g.macro('add {n}', n=number)], size=3), ret])
    far = g.global_reference(procedure, creative_zeal=1, first_macro=True)
    jump = g.macro('jump {t}', t=g.local_reference() | far | 'end')
    nested = g.macro('call {t} {n}', t=number | [g.local_reference(loop=False) | [far | 'nil']], n=number)
    return g.sequence([g.bunch([jump, nested, g.macro('nop')], size=(3, 9)), 'end:'])


@pytest.fixture(scope='module')
def top_frame() -> type:
    return make_grammar()


def individuals(top_frame: type, number: int) -> list[Individual]:
    """Random individuals, generated with a fixed seed."""
    byron.rrandom.seed(42)
    return [generate_individual(top_frame=top_frame) for _ in range(number)]


def body(individual: Individual) -> list[str]:
    """The lines of the canonic phenotype, without the header."""
    return individual.create_phenotype().strip().splitlines()[1:]


def alternatives(individual: Individual) -> list[ParameterAlternative]:
    """The alternatives of parameters of an individual."""
    return [p for p in individual.parameters if isinstance(p, ParameterAlternative)]


def check(individual: Individual) -> None:
    """Asserts that an individual is sound, and its references legal."""
    G = individual.genome
    assert individual.valid and individual.run_paranoia_checks()
    for node in G:
        parameters = [p for p in G.nodes[node].values() if isinstance(p, byron.C.ParameterABC)]
        keys = [p.reference.key for p in parameters if p.reference is not None]
        assert sorted(k for *_, k, t in G.out_edges(node, keys=True, data='_type') if t == LINK) == sorted(keys)
        for p in parameters:
            assert p.reference is None or _has_legal_target(p.reference)
            for level in p.levels if isinstance(p, ParameterAlternative) else ():
                assert level._node_reference == NodeReference(G, node)


def test_every_form_is_drawn(top_frame: type) -> None:
    kinds = (ParameterLocalReferenceABC, ParameterGlobalReferenceABC, ParameterIntegerABC, type(None))
    seen = Counter()
    for individual in individuals(top_frame, 60):
        check(individual)
        lines = body(individual)
        for p in alternatives(individual):
            innermost = p.levels[-1].form
            seen[next((k for k in kinds if isinstance(innermost, k)), str(innermost))] += 1
            assert (p.reference is innermost) == isinstance(innermost, kinds[:2])
        # the target of a jump is named where it is written
        for line in lines:
            if line.startswith('jump n'):
                target = line.split()[1]
                assert f'{target}:' in lines or f'proc_{target}:' in lines
    assert set(seen) == {*kinds[:3], 'end', 'nil'}


def test_unset_reference_is_printed_as_unset(top_frame: type) -> None:
    individual = next(i for i in individuals(top_frame, 20) if any(p.reference for p in alternatives(i)))
    parameter = next(p for p in alternatives(individual) if p.reference)
    assert f'{parameter}' == str(parameter) == str(parameter.value) == f'n{int(parameter.value)}'
    assert f'{parameter:d}' == str(int(parameter.value))
    parameter.value = None
    assert f'{parameter}' == str(parameter) == '*UNSET*'


def test_clone_and_json_round_trip(top_frame: type) -> None:
    for original in individuals(top_frame, 30):
        copy = Individual(top_frame)
        copy.from_json(json.loads(json.dumps(original.to_json())))
        assert copy.to_json() == original.to_json()
        for twin in (copy, original.clone):
            check(twin)
            assert body(twin) == body(original)
            assert twin.fingerprint == original.fingerprint
            # the twin has its own edges: a change leaves the original alone
            before = body(original)
            for p in alternatives(twin):
                p.change_form()
            assert body(original) == before
            check(original)


def test_a_saved_target_must_exist(top_frame: type) -> None:
    original = next(i for i in individuals(top_frame, 20) if any(p.reference for p in alternatives(i)))
    data = original.to_json()
    parameter = next(
        p for n in data['nodes'] for p in n.get('parameters', {}).values() if 'target' in p.get('parameter', {})
    )
    parameter['parameter']['target'] = 10**9
    with pytest.raises(byron.classes.jsonable.SerializationError, match='does not exist'):
        Individual(top_frame).from_json(data)


def test_fingerprint_sees_the_target() -> None:
    top_frame = g.sequence([g.macro('to {t}', t=g.alternative([g.local_reference()])), 'a', 'b'])
    individual = individuals(top_frame, 1)[0].clone  # not finalized
    (parameter,) = individual.parameters
    fingerprints = set()
    for target in parameter.reference.potential_targets:
        parameter.value = target
        fingerprints.add(individual.fingerprint)
    assert len(fingerprints) == 3


def test_copy_in_another_genome(top_frame: type) -> None:
    for original in individuals(top_frame, 30):
        G = original.genome
        root = next(v for _, v in G.edges(0))
        # a number equal to the id of a copied node is not a target
        for p in alternatives(original):
            if isinstance(p.form, ParameterIntegerABC):
                p.value = int(root)
        receiver = Individual(top_frame)
        (new_root,) = _copy_subtrees(G, [root], receiver.genome)
        receiver.genome.add_edge(0, new_root, _type=SYNTAX)
        old = [p for n in _nodes(G, root) for p in _alternatives_of(G, n)]
        new = [p for n in _nodes(receiver.genome, new_root) for p in _alternatives_of(receiver.genome, n)]
        assert len(old) == len(new)
        for p, q in zip(old, new):
            assert all(level._node_reference.graph is receiver.genome for level in q.levels)
            assert [type(x.form) for x in p.levels] == [type(x.form) for x in q.levels]
            if p.reference is None:
                assert p.value == q.value
            elif isinstance(p.reference, ParameterLocalReferenceABC):
                assert _nodes(G, root).index(p.value) == _nodes(receiver.genome, new_root).index(q.value)
            else:  # its procedure was not copied
                assert q.value is None


def _nodes(G: nx.MultiDiGraph, root: int) -> list[int]:
    """The nodes of a subtree, in preorder."""
    return list(byron.tools.selector.select_nodes(G, within=root, include_zero=True))


def _alternatives_of(G: nx.MultiDiGraph, node: int) -> list[ParameterAlternative]:
    """The alternatives of parameters of a node."""
    return [p for p in G.nodes[node].values() if isinstance(p, ParameterAlternative)]


def test_the_old_edge_leaves_with_the_form(top_frame: type) -> None:
    moves = set()
    (individual, *_) = individuals(top_frame, 5)
    for _ in range(200):
        before = [type(p.reference).__mro__[1] for p in alternatives(individual)]
        for child in parameter_alternative_mutation(individual):
            check(child)
            after = [type(p.reference).__mro__[1] for p in alternatives(child)]
            moves |= {(p, q) for p, q in zip(before, after) if p is not q}
            individual = child
    references = {ParameterLocalReferenceABC, ParameterGlobalReferenceABC}
    assert {(p, q) for p in references for q in references if p is not q} <= moves
    assert {p for p, q in moves if q is object} == references  # to a plain form
    assert {q for p, q in moves if p is object} == references  # and back


def test_abort_without_a_target() -> None:
    """A form without a legal target is a failure, never an unset reference."""
    only = g.macro('to {t}', t='x' | g.local_reference(backward=True, loop=False, forward=False))
    top_frame = g.sequence([only])
    byron.rrandom.seed(42)
    parent = next(i for i in iter(lambda: Individual(top_frame), None) if _unrolled(i, top_frame))
    for _ in range(10):
        assert parameter_alternative_mutation(parent) == []
        assert parameter_mutation_any(parent, strength=0.5) == []
    assert body(parent) == ['to x']


def _unrolled(individual: Individual, top_frame: type) -> bool:
    """Unrolls the top frame, and tells whether it worked."""
    try:
        return byron.operators.graph_tools.unroll_individual(individual, top_frame) is not None
    except byron.user_messages.ByronOperatorFailure:
        return False


@pytest.mark.paranoia
def test_a_lost_edge_is_detected(top_frame: type) -> None:
    individual = next(i for i in individuals(top_frame, 20) if any(p.reference for p in alternatives(i)))
    check(individual)
    next(p for p in alternatives(individual) if p.reference).value = None
    with pytest.raises(AssertionError, match='Problem with parameter'):
        individual.run_paranoia_checks()


def test_fastening_twice_keeps_the_targets(top_frame: type) -> None:
    for individual in individuals(top_frame, 10):
        before = body(individual)
        fasten_subtree_parameters(NodeReference(individual.genome, 0))
        check(individual)
        assert body(individual) == before


def test_every_operator_keeps_the_references_legal(top_frame: type) -> None:
    population = individuals(top_frame, 12)
    operators = [
        o for o in byron.status.get_operators() if o.num_parents and o.__module__.startswith('byron.operators.')
    ]
    offspring = Counter()
    for step in range(25 * len(operators)):
        operator = operators[step % len(operators)]
        parents = [byron.rrandom.choice(population) for _ in range(operator.num_parents)]
        # from the genome, as the cached fingerprint would not see a change
        before = [p._compute_fingerprint() for p in parents]
        for child in operator(*parents):
            check(child)
            offspring[operator.__name__] += 1
            population[byron.rrandom.random_int(0, len(population))] = child
        assert [p._compute_fingerprint() for p in parents] == before
    crossovers = [o.__name__ for o in operators if o.num_parents == 2]
    assert all(offspring[name] for name in crossovers)
    assert any(p.reference for i in population for p in alternatives(i))


def test_packed_tree_with_references() -> None:
    """A partial mutation of a frame parameter copies the tree."""
    label = g.macro('l{_node};', _label='')
    jump = g.macro('j{t}{n};', t=g.local_reference(loop=False) | 'x', n=g.integer_parameter(0, 100))
    block = g.sequence([g.bunch([label, jump], size=(3, 6))])
    top_frame = g.sequence([g.macro('do {b}', b=g.frame_parameter(block))])
    (individual, *_) = individuals(top_frame, 1)
    made = 0
    for _ in range(100):
        for child in byron.op.parameter_mutation_frame(individual, strength=0.6):
            check(child)
            individual, made = child, made + 1
    assert made > 30


@byron.fitness_function
def _jumps(text: str) -> float:
    """The number of jumps."""
    return float(text.count('jump'))


def test_resumed_run_equals_uninterrupted_run(top_frame: type, tmp_path: Path) -> None:
    def run(generations: int, path: Path, **options: object) -> list[list[str]]:
        """Runs the algorithm, and returns the final phenotypes."""
        evaluator = byron.evaluator.PythonEvaluator(_jumps, strip_phenotypes=True)
        parameters = {'mu': 8, 'lambda_': 8, 'max_generation': generations}
        byron.rrandom.seed(42)
        population = byron.ea.simple_ea(
            top_frame, evaluator, parameters=parameters, max_fitness=999.0, checkpoint_file=str(path), **options
        )
        return [body(i) for i in population.individuals]

    whole = run(8, tmp_path / 'whole.json')
    run(4, tmp_path / 'part.json')
    byron.rrandom.seed(1)
    assert run(8, tmp_path / 'part.json', resume=True) == whole
