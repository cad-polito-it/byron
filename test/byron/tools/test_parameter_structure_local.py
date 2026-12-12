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

"""Tests for local references (`byron.f.local_reference`).

A local reference must point to a sibling macro in the same bunch, and only
in the directions it allows: backward, to itself (loop), or forward.
"""

import itertools

import pytest

import byron
from byron.classes.individual import Individual
from byron.classes.node_reference import NodeReference
from byron.global_symbols import LINK
from byron.operators.initializers import random_individual
from byron.operators.mutations import generic_parameter_mutation
from byron.tools.graph import get_siblings

NUM_INDIVIDUALS = 10

# (backward, loop, forward), excluding the combination with no target at all
DIRECTIONS = [d for d in itertools.product([True, False], repeat=3) if any(d)]


def _directions_id(directions: tuple[bool, bool, bool]) -> str:
    """Names a parametrized test after the allowed directions."""
    return '+'.join(n for n, d in zip(['backward', 'loop', 'forward'], directions) if d)


def make_individuals(directions: tuple[bool, bool, bool]) -> list[Individual]:
    """Generates random individuals with jumps in the given directions."""
    backward, loop, forward = directions
    add = byron.f.macro('add {r}', r=byron.f.integer_parameter(0, 8))
    jmp = byron.f.macro('jmp {t}', t=byron.f.local_reference(backward=backward, loop=loop, forward=forward))
    top_frame = byron.f.sequence([byron.f.bunch([add, jmp], size=(5, 12))])
    byron.rrandom.seed(42)
    return [random_individual(top_frame=top_frame)[0] for _ in range(NUM_INDIVIDUALS)]


def check_references(individual: Individual, directions: tuple[bool, bool, bool]) -> int:
    """Asserts that all references respect the directions, and returns how
    many there are."""
    backward, loop, forward = directions
    G = individual.genome
    links = [(u, v) for u, v, t in G.edges(data='_type') if t == LINK]
    for source, target in links:
        siblings = list(get_siblings(NodeReference(G, source)))
        assert target in siblings, "a local reference leaves its bunch"
        offset = siblings.index(target) - siblings.index(source)
        assert (offset < 0 and backward) or (offset == 0 and loop) or (offset > 0 and forward)
        # the target is labeled, and the reference uses the label
        assert f"{target}:" in individual.dump()
    assert len({u for u, _ in links}) == len(links), "a macro has more than one reference"
    return len(links)


@pytest.mark.parametrize('directions', DIRECTIONS, ids=_directions_id)
def test_local_reference_directions(directions: tuple[bool, bool, bool]) -> None:
    individuals = make_individuals(directions)
    assert sum(check_references(i, directions) for i in individuals) > 0
    for individual in individuals:
        assert individual.valid
        assert individual.run_paranoia_checks()


@pytest.mark.parametrize('directions', DIRECTIONS, ids=_directions_id)
def test_local_reference_after_mutation(directions: tuple[bool, bool, bool]) -> None:
    for individual in make_individuals(directions):
        for child in generic_parameter_mutation(individual, strength=1.0):
            check_references(child, directions)
            assert child.run_paranoia_checks()
