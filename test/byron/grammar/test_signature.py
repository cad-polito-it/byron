# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for `byron.g.signature`, the signature of a grammar."""

import subprocess
import sys
import warnings

import pytest

import byron
from byron.classes.population import Population
from byron.global_symbols import ATTRIBUTE_SIGNATURE, DEFAULT_EXTRA_PARAMETERS
from byron.operators.initializers import generate_individual

GRAMMAR = """
import byron
add = byron.g.macro('add r{r}', r=byron.g.integer_parameter(0, 8))
jmp = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=True))
var = byron.g.macro('var {_node}', _label='')
use = byron.g.macro('use {v}', v=byron.g.global_reference(var, creative_zeal=1))
top_frame = byron.g.sequence([byron.g.bunch([add, jmp, use], size=(2, 6))])
"""


def make_grammar(text: str = 'add r{r}', *, reordered: bool = False) -> type:
    """A grammar with local and global references, built in two orders."""
    if reordered:
        var = byron.g.macro('var {_node}', _label='')
        jmp = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=True))
        add = byron.g.macro(text, r=byron.g.integer_parameter(0, 8))
    else:
        add = byron.g.macro(text, r=byron.g.integer_parameter(0, 8))
        jmp = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=True))
        var = byron.g.macro('var {_node}', _label='')
    use = byron.g.macro('use {v}', v=byron.g.global_reference(var, creative_zeal=1))
    return byron.g.sequence([byron.g.bunch([add, jmp, use], size=(2, 6))])


def test_same_grammar_same_signature() -> None:
    first, second = make_grammar(), make_grammar()
    assert first is not second
    assert byron.g.signature(first) == byron.g.signature(second)
    assert byron.g.signature(first).diff(byron.g.signature(second)) == []


def test_build_order_does_not_matter() -> None:
    assert byron.g.signature(make_grammar()) == byron.g.signature(make_grammar(reordered=True))


def test_changed_macro_changes_signature() -> None:
    before, after = byron.g.signature(make_grammar()), byron.g.signature(make_grammar('add {r}'))
    assert before != after
    (line,) = before.diff(after)
    assert "'add r{r}' → 'add {r}'" in line
    assert 'add r{r}' in before.summarize_diff(after)


def test_global_parameters_are_part_of_the_signature() -> None:
    before = byron.g.signature(make_grammar())
    old = DEFAULT_EXTRA_PARAMETERS['_comment']
    try:
        byron.g.set_global_parameter('_comment', '#')
        after = byron.g.signature(make_grammar())
    finally:
        byron.g.set_global_parameter('_comment', old)
    assert before != after
    assert any('_comment' in line for line in before.diff(after))


def test_target_of_global_reference_is_described() -> None:
    """The target frame of a global reference is not among the successors."""

    def grammar(text: str) -> type:
        external = byron.g.sequence([byron.g.macro(text)])
        call = byron.g.macro('call {f}', f=byron.g.global_reference(external, creative_zeal=1))
        return byron.g.sequence([call])

    assert byron.g.signature(grammar('proc')) != byron.g.signature(grammar('function'))
    assert len(byron.g.signature(grammar('proc')).elements) == 5  # sequence, call, reference, external, macro


def test_shared_parameters_are_told_apart() -> None:
    """One shared parameter used by two macros is not two shared parameters."""
    number = byron.g.integer_parameter(0, 8)
    shared = byron.g.make_shared_parameter(number)
    once = byron.g.sequence([byron.g.macro('a {x}', x=shared), byron.g.macro('b {x}', x=shared)])
    twice = byron.g.sequence(
        [
            byron.g.macro('a {x}', x=byron.g.make_shared_parameter(number)),
            byron.g.macro('b {x}', x=byron.g.make_shared_parameter(number)),
        ]
    )
    assert byron.g.signature(once) != byron.g.signature(twice)


def test_recursive_grammar() -> None:
    def grammar() -> type:
        term = byron.g.macro('x')
        op = byron.g.macro('{o}', o=byron.g.choice_parameter('+-'))
        return byron.g.bnf([[term], [op, byron.g.SELF, byron.g.SELF]])

    signature = byron.g.signature(grammar())
    assert signature == byron.g.signature(grammar())
    # the second derivation refers back to the root, element #0
    assert 0 in signature.description['elements'][signature.description['elements'][0]['alternatives'][1]]['children']


def test_strip_of_a_bnf_is_in_the_signature() -> None:
    options = [{}, {'strip': ' '}, {'strip': ''}, {'strip': 'sympy'}, {'strip': None}]
    digests = [byron.g.signature(byron.g.bnf([['x'], ['-', byron.g.SELF]], **o)).digest for o in options]
    assert digests[0] == digests[1]
    assert len(set(digests)) == 4


def test_signature_is_stable_across_processes() -> None:
    """Class ids contain a UUID, which the signature must not depend on."""
    script = GRAMMAR + "print(byron.g.signature(top_frame).digest)"
    digests = {
        subprocess.run(
            [sys.executable, '-c', script], capture_output=True, encoding='utf-8', check=True
        ).stdout.split()[-1]
        for _ in range(2)
    }
    namespace = dict()
    exec(GRAMMAR, namespace)
    assert digests == {byron.g.signature(namespace['top_frame']).digest}


def test_individuals_record_their_grammar() -> None:
    top_frame = make_grammar()
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    assert individual.signature == individual.genome.graph[ATTRIBUTE_SIGNATURE]
    assert individual.signature == byron.g.signature(top_frame).digest
    assert individual.clone.signature == individual.signature


def test_population_warns_about_other_grammars() -> None:
    top_frame = make_grammar()
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    with warnings.catch_warnings():
        warnings.simplefilter('error')
        Population(top_frame).__iadd__([individual])  # same grammar: no warning
    old = DEFAULT_EXTRA_PARAMETERS['_comment']
    try:
        byron.g.set_global_parameter('_comment', '#')
        population = Population(top_frame)
        with pytest.warns(UserWarning, match='different grammar'):
            population += [individual]
    finally:
        byron.g.set_global_parameter('_comment', old)
    # only a warning: the individual is in the population
    assert population.individuals == [individual]


@pytest.mark.parametrize('kind', ['macro', 'frame', 'parameter'])
def test_forms_of_alternatives_are_part_of_the_signature(kind: str) -> None:
    def grammar(*limits: int) -> type:
        """An alternative of the kind, with a form for each limit."""
        parameters = [byron.g.integer_parameter(0, n) for n in limits]
        macros = [byron.g.macro('{p}', p=p) for p in parameters]
        if kind == 'parameter':
            return byron.g.sequence([byron.g.macro('{p}', p=byron.g.alternative(parameters))])
        forms = macros if kind == 'macro' else [byron.g.sequence([m]) for m in macros]
        return byron.g.sequence([byron.g.alternative(forms)])

    assert byron.g.signature(grammar(5, 7)) == byron.g.signature(grammar(5, 7))
    assert len({byron.g.signature(grammar(*limits)).digest for limits in ((5, 7), (7, 5), (5, 8), (5,))}) == 4
