# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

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
from byron.operators.initializers import generate_individual
from byron.operators.mutations import parameter_mutation_any

NUM_INDIVIDUALS = 5


@pytest.fixture(scope='module')
def top_frame() -> type:
    """A grammar exercising every kind of random choice: parameters, bunch
    sizes, alternatives and local references."""
    integer = byron.g.macro('int {v}', v=byron.g.integer_parameter(0, 1000))
    real = byron.g.macro('float {v}', v=byron.g.float_parameter(-1.0, 1.0))
    array = byron.g.macro('bits {v}', v=byron.g.array_parameter('01', 8))
    choice = byron.g.macro('op {v}', v=byron.g.choice_parameter(['add', 'sub', 'mul']))
    jump = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=True))
    body = byron.g.bunch([integer, real, array, choice, jump], size=(5, 15))
    return byron.g.sequence([byron.g.alternative([body, byron.g.sequence([body, body])])])


def phenotype(individual: Individual) -> str:
    """Returns the phenotype without the header line, which holds a timestamp,
    and with the labels renumbered in order of appearance.

    Labels are derived from node ids, which come from a global counter and
    thus differ between otherwise identical individuals.
    """
    text = individual.create_phenotype().split('\n', 1)[1]
    labels: dict[str, str] = {}
    return re.sub(r'\bn[0-9]+\b', lambda m: labels.setdefault(m[0], f"L{len(labels)}"), text)


def generate(top_frame: type) -> list[str]:
    """Generates some individuals and mutants, and returns their phenotypes."""
    parents = [generate_individual(top_frame=top_frame) for _ in range(NUM_INDIVIDUALS)]
    mutants = [m for p in parents for m in parameter_mutation_any(p, strength=0.5)]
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
