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

"""Tests for `byron.f.signature`, the signature of a grammar."""

import subprocess
import sys
import warnings

import pytest

import byron
from byron.classes.population import Population
from byron.global_symbols import ATTRIBUTE_SIGNATURE, DEFAULT_EXTRA_PARAMETERS
from byron.operators.initializers import random_individual

GRAMMAR = """
import byron
add = byron.f.macro('add r{r}', r=byron.f.integer_parameter(0, 8))
jmp = byron.f.macro('jmp {t}', t=byron.f.local_reference(backward=True, loop=False, forward=True))
var = byron.f.macro('var {_node}', _label='')
use = byron.f.macro('use {v}', v=byron.f.global_reference(var, creative_zeal=1))
top_frame = byron.f.sequence([byron.f.bunch([add, jmp, use], size=(2, 6))])
"""


def make_grammar(text: str = 'add r{r}', *, reordered: bool = False) -> type:
    """A grammar with local and global references, built in two orders."""
    if reordered:
        var = byron.f.macro('var {_node}', _label='')
        jmp = byron.f.macro('jmp {t}', t=byron.f.local_reference(backward=True, loop=False, forward=True))
        add = byron.f.macro(text, r=byron.f.integer_parameter(0, 8))
    else:
        add = byron.f.macro(text, r=byron.f.integer_parameter(0, 8))
        jmp = byron.f.macro('jmp {t}', t=byron.f.local_reference(backward=True, loop=False, forward=True))
        var = byron.f.macro('var {_node}', _label='')
    use = byron.f.macro('use {v}', v=byron.f.global_reference(var, creative_zeal=1))
    return byron.f.sequence([byron.f.bunch([add, jmp, use], size=(2, 6))])


def test_same_grammar_same_signature() -> None:
    first, second = make_grammar(), make_grammar()
    assert first is not second
    assert byron.f.signature(first) == byron.f.signature(second)
    assert byron.f.signature(first).diff(byron.f.signature(second)) == []


def test_build_order_does_not_matter() -> None:
    assert byron.f.signature(make_grammar()) == byron.f.signature(make_grammar(reordered=True))


def test_changed_macro_changes_signature() -> None:
    before, after = byron.f.signature(make_grammar()), byron.f.signature(make_grammar('add {r}'))
    assert before != after
    (line,) = before.diff(after)
    assert "'add r{r}' → 'add {r}'" in line
    assert 'add r{r}' in before.summarize_diff(after)


def test_global_parameters_are_part_of_the_signature() -> None:
    before = byron.f.signature(make_grammar())
    old = DEFAULT_EXTRA_PARAMETERS['_comment']
    try:
        byron.f.set_global_parameter('_comment', '#')
        after = byron.f.signature(make_grammar())
    finally:
        byron.f.set_global_parameter('_comment', old)
    assert before != after
    assert any('_comment' in line for line in before.diff(after))


def test_target_of_global_reference_is_described() -> None:
    """The target frame of a global reference is not among the successors."""

    def grammar(text: str) -> type:
        external = byron.f.sequence([byron.f.macro(text)])
        call = byron.f.macro('call {f}', f=byron.f.global_reference(external, creative_zeal=1))
        return byron.f.sequence([call])

    assert byron.f.signature(grammar('proc')) != byron.f.signature(grammar('function'))
    assert len(byron.f.signature(grammar('proc')).elements) == 5  # sequence, call, reference, external, macro


def test_shared_parameters_are_told_apart() -> None:
    """One shared parameter used by two macros is not two shared parameters."""
    number = byron.f.integer_parameter(0, 8)
    shared = byron.f.make_shared_parameter(number)
    once = byron.f.sequence([byron.f.macro('a {x}', x=shared), byron.f.macro('b {x}', x=shared)])
    twice = byron.f.sequence(
        [
            byron.f.macro('a {x}', x=byron.f.make_shared_parameter(number)),
            byron.f.macro('b {x}', x=byron.f.make_shared_parameter(number)),
        ]
    )
    assert byron.f.signature(once) != byron.f.signature(twice)


def test_recursive_grammar() -> None:
    def grammar() -> type:
        term = byron.f.macro('x')
        op = byron.f.macro('{o}', o=byron.f.choice_parameter('+-'))
        return byron.f.bnf([[term], [op, byron.f.SELF, byron.f.SELF]])

    signature = byron.f.signature(grammar())
    assert signature == byron.f.signature(grammar())
    # the second derivation refers back to the root, element #0
    assert 0 in signature.description['elements'][signature.description['elements'][0]['alternatives'][1]]['children']


def test_signature_is_stable_across_processes() -> None:
    """Class ids contain a UUID, which the signature must not depend on."""
    script = GRAMMAR + "print(byron.f.signature(top_frame).digest)"
    digests = {
        subprocess.run([sys.executable, '-c', script], capture_output=True, text=True, check=True).stdout.split()[-1]
        for _ in range(2)
    }
    namespace = dict()
    exec(GRAMMAR, namespace)
    assert digests == {byron.f.signature(namespace['top_frame']).digest}


def test_individuals_record_their_grammar() -> None:
    top_frame = make_grammar()
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    assert individual.signature == individual.genome.graph[ATTRIBUTE_SIGNATURE]
    assert individual.signature == byron.f.signature(top_frame).digest
    assert individual.clone.signature == individual.signature


def test_population_warns_about_other_grammars() -> None:
    top_frame = make_grammar()
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    with warnings.catch_warnings():
        warnings.simplefilter('error')
        Population(top_frame).__iadd__([individual])  # same grammar: no warning
    old = DEFAULT_EXTRA_PARAMETERS['_comment']
    try:
        byron.f.set_global_parameter('_comment', '#')
        population = Population(top_frame)
        with pytest.warns(UserWarning, match='different grammar'):
            population += [individual]
    finally:
        byron.f.set_global_parameter('_comment', old)
    # only a warning: the individual is in the population
    assert population.individuals == [individual]
