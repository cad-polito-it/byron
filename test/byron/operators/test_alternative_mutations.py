# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""The mutations that change the form of an alternative.

Each one always gives another form to one alternative, of macros, of frames
or of parameters, and never mutates its current form instead.
"""

import pytest

import byron
from byron.classes.frame import FrameAlternative
from byron.classes.individual import Individual
from byron.classes.macro import MacroAlternative
from byron.classes.parameter import ParameterAlternative, ParameterStructuralABC
from byron.operators.initializers import generate_individual
from byron.operators.mutations import (
    frame_alternative_mutation,
    macro_alternative_mutation,
    parameter_alternative_mutation,
)
from byron.operators.xover_tools import _has_legal_target

f = byron.f
MUTATIONS = [macro_alternative_mutation, frame_alternative_mutation, parameter_alternative_mutation]


def body(individual: Individual) -> list[str]:
    """The lines of the phenotype, without the header."""
    return individual.dump().strip().splitlines()[1:]


def check(individual: Individual) -> None:
    """Asserts that an individual is sound, and its references legal."""
    assert individual.valid and individual.run_paranoia_checks()
    assert all(_has_legal_target(p) for p in individual.parameters if isinstance(p, ParameterStructuralABC))


@pytest.mark.parametrize('strength', [0.01, 1.0])
def test_macro_form_always_changes(strength: float) -> None:
    number = f.integer_parameter(0, 1_000_000)
    forms = f.macro('a {x} {y}', x=number, y=number) | f.macro('b {x}', x=number) | 'c'
    top_frame = f.sequence([f.bunch([forms], size=4)])
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    for _ in range(60):
        before = body(individual)
        (child,) = macro_alternative_mutation(individual, strength=strength)
        check(child)
        assert body(individual) == before
        changed = [(p, q) for p, q in zip(before, body(child), strict=True) if p != q]
        assert len(changed) == 1  # only one macro, in its place
        assert changed[0][0][0] != changed[0][1][0]  # in another form
        individual = child


def test_nested_macro_forms_change_at_every_level() -> None:
    top_frame = f.sequence([f.macro('a') | [f.macro('b') | 'c']])
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    changes = set()
    for _ in range(100):
        (child,) = macro_alternative_mutation(individual)
        changes.add((*body(individual), *body(child)))
        individual = child
    assert changes == {(p, q) for p in 'abc' for q in 'abc' if p != q}


def test_references_survive_a_new_macro_form() -> None:
    """A reference to the alternative stays, one to a form moves."""
    left = f.macro('left {t}', t=f.local_reference(), _label='')
    either = left | f.macro('right', _label='')
    refs = [f.macro('to {t}', t=f.global_reference(e, creative_zeal=0)) for e in (left, either)]
    top_frame = f.sequence([f.bunch([either], size=5), *refs])
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    children = 0
    for _ in range(100):
        for child in macro_alternative_mutation(individual):
            check(child)
            individual, children = child, children + 1
    assert children > 50


def test_shared_and_frame_parameters_leave_with_their_form() -> None:
    shared = f.make_shared_parameter(f.integer_parameter(0, 1_000_000))
    text = f.frame_parameter(f.sequence([f.macro('{v}', v=f.integer_parameter(0, 9))]))
    forms = f.macro('s {v}', v=shared) | f.macro('t {v}', v=text) | 'u'
    top_frame = f.sequence([f.bunch([forms], size=4)])
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    for _ in range(100):
        for child in macro_alternative_mutation(individual):
            check(child)
            lines = [line for line in body(child) if line[0] == 's']
            assert len(set(lines)) <= 1
            owners = [p for p in child.parameters if isinstance(p, shared) and p.is_owner]
            assert len(owners) == bool(lines)
            individual = child


def test_frame_form_always_changes() -> None:
    value = f.macro('{v}', v=f.integer_parameter(0, 1_000_000))
    forms = 'a' + value | 'b' + value + value | 'c' + f.sequence([value])
    top_frame = f.sequence([f.bunch([forms], size=3)])
    assert issubclass(forms, FrameAlternative)
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)

    def split(i: Individual) -> list[str]:
        """The text of each alternative."""
        return ' '.join(body(i)).replace('a', '|a').replace('b', '|b').replace('c', '|c').split('|')[1:]

    for _ in range(60):
        (child,) = frame_alternative_mutation(individual)
        check(child)
        changed = [(p, q) for p, q in zip(split(individual), split(child), strict=True) if p.strip() != q.strip()]
        assert len(changed) == 1 and changed[0][0][0] != changed[0][1][0]
        individual = child


def test_frame_mutation_respects_the_depth_limit() -> None:
    limit = 3
    rule = f.bnf([['x'], ['(', f.SELF, ')'], [f.SELF, '+', f.SELF]], depth_limit=limit)
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=rule)
    texts = set()
    for _ in range(300):
        for child in frame_alternative_mutation(individual):
            check(child)
            tree = child.structure_tree
            stack = [(0, 0)]
            while stack:
                node, depth = stack.pop()
                depth += type(child.genome.nodes[node]['_selement']) is rule
                assert depth <= limit
                stack.extend((c, depth) for c in tree.successors(node))
            texts.add(' '.join(body(child)))
            individual = child
    assert len(texts) > 5


def test_references_into_a_replaced_frame_get_a_target() -> None:
    label = f.macro('here', _label='')
    forms = f.sequence([label, label]) | f.sequence([label, 'x', label])
    jump = f.macro('jump {t}', t=f.global_reference(label, creative_zeal=0))
    top_frame = f.sequence([f.bunch([forms], size=2), jump, jump])
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    for _ in range(50):
        (child,) = frame_alternative_mutation(individual)
        check(child)
        individual = child


@pytest.mark.parametrize('strength', [0.01, 1.0])
def test_parameter_form_always_changes(strength: float) -> None:
    parameter = f.integer_parameter(0, 100) | f.array_parameter('xy', 8) | 'eax'
    macro = f.macro('m {p} {q}', p=parameter, q=f.integer_parameter(0, 1_000_000))
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=f.sequence([f.bunch([macro], size=3)]))
    for _ in range(60):
        (child,) = parameter_alternative_mutation(individual, strength=strength)
        check(child)
        old = [(k, p) for k, p in enumerate(individual.parameters)]
        changed = [(p, q) for (_, p), q in zip(old, child.parameters, strict=True) if p.value != q.value]
        assert len(changed) == 1
        ((before, after),) = changed
        assert isinstance(before, ParameterAlternative)
        assert type(before.form) is not type(after.form)
        individual = child


@pytest.mark.parametrize('mutation', MUTATIONS, ids=lambda m: m.__name__)
def test_abort_without_another_form(mutation: object) -> None:
    single = f.macro('n {p}', p=f.alternative([f.integer_parameter(0, 100)]))
    top_frame = f.sequence([f.alternative([single]), f.alternative([f.sequence([single])])])
    byron.rrandom.seed(42)
    parent = generate_individual(top_frame=top_frame)
    reasons = mutation.abort_reasons.copy()
    assert mutation(parent) == []
    ((reason, times),) = (mutation.abort_reasons - reasons).items()
    assert times == 1 and 'with another form' in reason


def test_kinds_are_not_confused() -> None:
    """Each mutation changes only the alternatives of its kind."""
    number = f.integer_parameter(0, 1_000_000)
    top_frame = f.sequence(
        [
            f.macro('p {v}', v=number | 'k'),
            f.macro('m {v}', v=number) | 'n',
            f.sequence([f.macro('f {v}', v=number)]) | f.sequence(['g']),
        ]
    )
    byron.rrandom.seed(42)
    parent = generate_individual(top_frame=top_frame)
    lines = {parameter_alternative_mutation: 0, macro_alternative_mutation: 1, frame_alternative_mutation: 2}
    for mutation, line in lines.items():
        for _ in range(10):
            (child,) = mutation(parent)
            assert [i for i, (p, q) in enumerate(zip(body(parent), body(child), strict=True)) if p != q] == [line]
    assert any(isinstance(m, MacroAlternative) for m in parent.macros)
