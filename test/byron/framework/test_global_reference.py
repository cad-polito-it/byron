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

"""Tests for `global_reference`."""

import pytest

import byron
from byron.classes.parameter import ParameterStructuralABC
from byron.global_symbols import LINK
from byron.operators.initializers import random_individual
from byron.operators.mutations import generic_parameter_mutation
from byron.user_messages import ByronOperatorFailure


def test_first_macro_targets_the_first_macro() -> None:
    """A creative `first_macro` reference never targets the body of a frame.

    When it must create a target, the reference used to add a macro to a
    bunch inside the target frame, which is not the first macro of it.
    """
    prologue = byron.f.macro('func {_node}() {{', _label='')
    line = byron.f.macro('nop')
    function = byron.f.sequence([prologue, byron.f.bunch([line], size=(1, 10)), byron.f.macro('}}')])
    call = byron.f.macro('call {f}', f=byron.f.global_reference(function, creative_zeal=1, first_macro=True))
    top_frame = byron.f.sequence([byron.f.bunch([call, line], size=(5, 10))])

    byron.rrandom.seed(42)
    individuals = [random_individual(top_frame=top_frame)[0] for _ in range(10)]
    for _ in range(50):
        # mutating the references makes them create more targets
        individuals += generic_parameter_mutation(individuals[-1], strength=1.0)
    targets = [
        type(i.genome.nodes[v]['_selement'])
        for i in individuals
        for u, v, d in i.genome.edges(data='_type')
        if d == LINK and type(i.genome.nodes[u]['_selement']) is call
    ]
    assert targets, "no call was generated"
    assert all(t is prologue for t in targets)


def test_zeal_one_is_not_one_point_zero() -> None:
    """The factory is cached, but an int zeal of 1 is not a float zeal of 1.0.

    An int zeal adds creation slots, a float one is a probability: with an
    untyped cache, `creative_zeal=1.0` returned the class created for `1`.
    """
    function = byron.f.sequence([byron.f.macro('nop')])
    assert byron.f.global_reference(function, creative_zeal=1) is byron.f.global_reference(function, creative_zeal=1)
    assert byron.f.global_reference(function, creative_zeal=1) is not byron.f.global_reference(
        function, creative_zeal=1.0
    )
    assert byron.f.global_reference(function, creative_zeal=1.0).CREATIVE_ZEAL == 1.0
    assert isinstance(byron.f.global_reference(function, creative_zeal=1.0).CREATIVE_ZEAL, float)


def test_no_zeal_and_a_single_target_fails() -> None:
    """With zeal 0, a reference to the only target fails (M17).

    It used to create a new target, as if its zeal were positive.
    """
    proc = byron.f.sequence([byron.f.macro('proc_{_node}:', _label=''), byron.f.macro('ret')], name='proc_m17')
    call = byron.f.macro('call {p}', p=byron.f.global_reference('proc_m17', creative_zeal=0, first_macro=True))
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=byron.f.sequence([call]))[0]
    assert proc is not None
    size = len(individual.genome)
    for _ in range(10):
        clone = individual.clone
        reference = next(p for p in clone.parameters if isinstance(p, ParameterStructuralABC))
        with pytest.raises(ByronOperatorFailure):
            reference.mutate()
        assert len(clone.genome) == size


def test_no_zeal_still_creates_a_missing_target() -> None:
    """With zeal 0, an individual still gets the target it needs (M17)."""
    byron.f.sequence([byron.f.macro('sub_{_node}:', _label=''), byron.f.macro('ret')], name='sub_m17')
    call = byron.f.macro('call {p}', p=byron.f.global_reference('sub_m17', creative_zeal=0, first_macro=True))
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=byron.f.sequence([call]))[0]
    reference = next(p for p in individual.parameters if isinstance(p, ParameterStructuralABC))
    assert reference.value is not None
