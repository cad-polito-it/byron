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
# v1 / August 2023 / Squillero (GX)

"""Reproducibility tests.

All randomness in Byron must come from the global `byron.rrandom`: seeding it
must be enough to reproduce individuals and offspring, and the standard
`random` module must have no effect.
"""

import random
import re

import pytest

import byron
from byron.classes.individual import Individual
from byron.operators.initializers import random_individual
from byron.operators.mutations import generic_parameter_mutation

NUM_INDIVIDUALS = 5


@pytest.fixture(scope='module')
def top_frame() -> type:
    """A grammar exercising every kind of random choice: parameters, bunch
    sizes, alternatives and local references."""
    integer = byron.f.macro('int {v}', v=byron.f.integer_parameter(0, 1000))
    real = byron.f.macro('float {v}', v=byron.f.float_parameter(-1.0, 1.0))
    array = byron.f.macro('bits {v}', v=byron.f.array_parameter('01', 8))
    choice = byron.f.macro('op {v}', v=byron.f.choice_parameter(['add', 'sub', 'mul']))
    jump = byron.f.macro('jmp {t}', t=byron.f.local_reference(backward=True, loop=False, forward=True))
    body = byron.f.bunch([integer, real, array, choice, jump], size=(5, 15))
    return byron.f.sequence([byron.f.alternative([body, byron.f.sequence([body, body])])])


def phenotype(individual: Individual) -> str:
    """Returns the phenotype without the header line, which holds a timestamp,
    and with the labels renumbered in order of appearance.

    Labels are derived from node ids, which come from a global counter and
    thus differ between otherwise identical individuals.
    """
    text = individual.dump().split('\n', 1)[1]
    labels: dict[str, str] = {}
    return re.sub(r'\bn[0-9]+\b', lambda m: labels.setdefault(m[0], f"L{len(labels)}"), text)


def generate(top_frame: type) -> list[str]:
    """Generates some individuals and mutants, and returns their phenotypes."""
    parents = [random_individual(top_frame=top_frame)[0] for _ in range(NUM_INDIVIDUALS)]
    mutants = [m for p in parents for m in generic_parameter_mutation(p, strength=0.5)]
    return [phenotype(i) for i in parents + mutants]


def test_same_seed_same_individuals(top_frame: type) -> None:
    byron.rrandom.seed(42)
    reference = generate(top_frame)
    byron.rrandom.seed(42)
    assert generate(top_frame) == reference


def test_different_seed_different_individuals(top_frame: type) -> None:
    byron.rrandom.seed(42)
    reference = generate(top_frame)
    byron.rrandom.seed(43)
    assert generate(top_frame) != reference


def test_python_random_is_not_used(top_frame: type) -> None:
    random.seed(1)
    byron.rrandom.seed(42)
    reference = generate(top_frame)
    random.seed(2)
    byron.rrandom.seed(42)
    assert generate(top_frame) == reference


def test_restored_state(top_frame: type) -> None:
    byron.rrandom.seed(42)
    generate(top_frame)
    state = byron.rrandom.state
    reference = generate(top_frame)
    byron.rrandom.state = state
    assert generate(top_frame) == reference
