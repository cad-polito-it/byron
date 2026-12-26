# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""The parameter mutations, one for each kind of parameter.

`byron.operators.mutations` creates a `parameter_mutation_<kind>` for each
`Parameter*ABC` class of `byron.classes.parameter`, plus
`parameter_mutation_any`; each one mutates one parameter of its kind.
"""

from collections.abc import Sequence
from typing import Any

import pytest
from conftest import reset_operator_statistics

import byron
from byron.classes import parameter as parameter_module
from byron.classes.individual import Individual
from byron.classes.parameter import (
    ParameterABC,
    ParameterChoiceABC,
    ParameterFloatABC,
    ParameterFloatArrayABC,
    ParameterFrameABC,
    ParameterGlobalReferenceABC,
    ParameterIntegerABC,
    ParameterLocalReferenceABC,
    ParameterStructuralABC,
)
from byron.operators import mutations
from byron.operators.initializers import generate_individual

NUM_PARENTS = 6
NUM_CALLS = 30
KINDS = [
    'integer',
    'float',
    'array',
    'float_array',
    'choice',
    'shared',
    'structural',
    'local_reference',
    'global_reference',
    'frame',
    'any',
]


class ChoiceSpy:
    """Stands for `rrandom` in `mutations`, and records each `choice`."""

    def __init__(self) -> None:
        self.calls: list[tuple[list, Any]] = list()

    def choice(self, seq: Sequence[Any], *args: Any, **kwargs: Any) -> Any:
        chosen = byron.rrandom.choice(seq, *args, **kwargs)
        self.calls.append((list(seq), chosen))
        return chosen

    def __getattr__(self, name: str) -> Any:
        return getattr(byron.rrandom, name)


def phenotype(individual: Individual) -> str:
    """Returns the phenotype without the header, which holds a timestamp."""
    return individual.create_phenotype().split('\n', 1)[1]


@pytest.fixture(scope='module')
def top_frame() -> type:
    """A grammar with a parameter of every kind."""
    var = byron.g.macro('var {_node}', _label='')
    shared = byron.g.make_shared_parameter(byron.g.integer_parameter(0, 1_000_000))
    calc = byron.g.macro(
        'calc {n} {i} {k} {f} {c} {s}',
        n=byron.g.float_parameter(-1, 1),
        i=byron.g.integer_parameter(0, 100),
        k=byron.g.array_parameter('01', 6),
        f=byron.g.float_array_parameter(-1, 1, 3),
        c=byron.g.choice_parameter(['x', 'y', 'z']),
        s=shared,
    )
    jmp = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=True))
    use = byron.g.macro('use {v}', v=byron.g.global_reference(var, creative_zeal=1))
    leaf = byron.g.sequence([byron.g.macro('{v}', v=byron.g.integer_parameter(0, 1_000_000))])
    let = byron.g.macro('let {e}', e=byron.g.frame_parameter(leaf))
    return byron.g.sequence([byron.g.bunch([var], size=2), byron.g.bunch([calc, jmp, use, let], size=(6, 12))])


@pytest.fixture
def parents(top_frame: type) -> list[Individual]:
    """A few random individuals, generated with a fixed seed."""
    byron.rrandom.seed(42)
    return [generate_individual(top_frame=top_frame) for _ in range(NUM_PARENTS)]


def test_kinds_follow_the_abcs() -> None:
    """One kind per ABC, in the order of definition, then `any`."""
    kinds = mutations._parameter_kinds()
    assert [k for k, _ in kinds] == KINDS
    assert kinds[-1] == ('any', ParameterABC)
    # `ParameterAlternative` has `parameter_alternative_mutation` instead
    abcs = {getattr(parameter_module, n) for n in parameter_module.__all__ if n.endswith('ABC')} - {ParameterABC}
    assert {t for _, t in kinds[:-1]} == abcs


@pytest.mark.parametrize('kind', KINDS)
def test_operators_are_registered(kind: str) -> None:
    operator = getattr(mutations, f'parameter_mutation_{kind}')
    assert operator.__name__ in mutations.__all__
    assert operator in byron.status.get_operators()
    assert getattr(byron.op, operator.__name__) is operator
    assert operator.num_parents == 1
    assert byron.registry.get_byron_type(operator) == byron.global_symbols.GENETIC_OPERATOR


def test_parameter_mutations_come_last() -> None:
    """The other mutations keep their order, the generated ones follow."""
    names = [f'parameter_mutation_{k}' for k in KINDS]
    # `__all__` is sorted, the generated names are appended to it
    assert mutations.__all__[: -len(names)] == [
        'add_macro_to_bunch',
        'frame_alternative_mutation',
        'macro_alternative_mutation',
        'parameter_alternative_mutation',
        'remove_macro_from_bunch',
        'shuffle_frame',
        'shuffle_macrobunch',
    ]
    assert mutations.__all__[-len(names) :] == names
    # the order of the operators is the one of definition
    order = [o.__name__ for o in byron.status.get_operators() if o.num_parents == 1]
    assert order == [
        'add_macro_to_bunch',
        'remove_macro_from_bunch',
        'shuffle_macrobunch',
        'shuffle_frame',
        'macro_alternative_mutation',
        'frame_alternative_mutation',
        'parameter_alternative_mutation',
        *names,
    ]


@pytest.mark.parametrize('kind', KINDS)
def test_mutation_draws_only_its_kind(kind: str, parents: list[Individual], monkeypatch: pytest.MonkeyPatch) -> None:
    """The candidates are all the parameters of the kind, and only them."""
    abc = dict(mutations._parameter_kinds())[kind]
    operator = getattr(mutations, f'parameter_mutation_{kind}')
    spy = ChoiceSpy()
    monkeypatch.setattr(mutations, 'rrandom', spy)
    before = [phenotype(p) for p in parents]
    offspring = 0
    for k in range(NUM_CALLS):
        parent = parents[k % NUM_PARENTS]
        expected = len([p for p in parent.parameters if isinstance(p, abc)])
        spy.calls.clear()
        children = operator(parent, strength=0.5)
        if not expected:
            assert children == [] and spy.calls == []
            continue
        candidates, chosen = spy.calls[0]
        assert len(candidates) == expected
        assert all(isinstance(p, abc) for p in candidates)
        assert isinstance(chosen, abc)
        for child in children:
            assert child.valid
            assert child.lineage.operator == operator
        offspring += len(children)
    assert offspring > 0, f"{operator.__name__} never produced an offspring"
    assert [phenotype(p) for p in parents] == before, "a parent was modified"


def test_mutation_aborts_without_candidates() -> None:
    reset_operator_statistics()
    num = byron.g.macro('int {v}', v=byron.g.integer_parameter(0, 256))
    top_frame = byron.g.sequence([byron.g.bunch([num], size=(2, 5))])
    byron.rrandom.seed(42)
    parent = generate_individual(top_frame=top_frame)
    kinds = ('frame', 'local_reference', 'global_reference', 'structural', 'shared', 'choice', 'array')
    for kind in (*kinds, 'float', 'float_array'):
        operator = getattr(mutations, f'parameter_mutation_{kind}')
        reasons = operator.abort_reasons.copy()
        assert operator(parent) == []
        assert operator.stats.aborts == 1
        abc = dict(mutations._parameter_kinds())[kind]
        assert operator.abort_reasons - reasons == {f"No {abc.__name__} parameter": 1}
    assert mutations.parameter_mutation_integer(parent) != []


def test_grammar_parameters_derive_from_the_abcs() -> None:
    """The kinds of the parameters are told by their ABCs."""
    choice = byron.g.choice_parameter(['a', 'b'])
    local = byron.g.local_reference()
    var = byron.g.macro('var {_node}', _label='')
    global_ = byron.g.global_reference(var)
    frame = byron.g.frame_parameter(byron.g.sequence([byron.g.macro('x')]))
    assert issubclass(choice, ParameterChoiceABC)
    assert issubclass(local, ParameterLocalReferenceABC) and not issubclass(local, ParameterGlobalReferenceABC)
    assert issubclass(global_, ParameterGlobalReferenceABC) and not issubclass(global_, ParameterLocalReferenceABC)
    assert issubclass(frame, ParameterFrameABC) and not issubclass(frame, ParameterGlobalReferenceABC)
    assert all(issubclass(c, ParameterStructuralABC) for c in (local, global_, frame))
    assert not issubclass(byron.g.counter_parameter(), ParameterChoiceABC)


def test_numeric_parameters_derive_from_their_abcs() -> None:
    """Integers, floats and float arrays have an ABC each, and no other."""
    integer = byron.g.integer_parameter(0, 10)
    float_ = byron.g.float_parameter(0, 1)
    array = byron.g.float_array_parameter(0, 1, 3)
    abcs = (ParameterIntegerABC, ParameterFloatABC, ParameterFloatArrayABC)
    for cls, abc in zip((integer, float_, array), abcs, strict=True):
        assert [a for a in abcs if issubclass(cls, a)] == [abc]
