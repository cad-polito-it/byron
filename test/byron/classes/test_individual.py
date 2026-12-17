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

"""Tests for `Individual`: structure, cloning and phenotype rendering."""

import re

import networkx as nx
import pytest

import byron
from byron.classes.individual import Individual
from byron.classes.node import NODE_ZERO
from byron.classes.readymade_macros import MacroZero
from byron.global_symbols import DEFAULT_EXTRA_PARAMETERS, DEFAULT_OPTIONS, FRAMEWORK
from byron.operators.initializers import random_individual


def body(individual: Individual, extra_parameters: dict | None = None) -> list[str]:
    """Returns the lines of the phenotype after the header."""
    return individual.dump(extra_parameters).split('\n')[1:]


@pytest.fixture
def individual() -> Individual:
    """A random individual with a bunch of integer macros."""
    integer = byron.f.macro('int {v}', v=byron.f.integer_parameter(0, 256))
    top_frame = byron.f.sequence([byron.f.macro('begin'), byron.f.bunch([integer], size=(3, 6)), byron.f.macro('end')])
    byron.rrandom.seed(42)
    return random_individual(top_frame=top_frame)[0]


def test_structure(individual: Individual) -> None:
    tree = individual.structure_tree
    assert nx.is_arborescence(tree)
    assert next(n for n, d in tree.in_degree() if d == 0) == NODE_ZERO
    assert isinstance(individual.genome.nodes[NODE_ZERO]['_selement'], MacroZero)
    assert all(individual.genome.edges[e]['_type'] == FRAMEWORK for e in individual.genome.edges(keys=True))
    assert individual.macros and individual.frames and individual.parameters


def test_str(individual: Individual) -> None:
    """`str()` works before and after the fitness is set, as in log messages."""
    assert str(individual) == f"𝕚{individual.id} (None / {individual.age})"
    individual.fitness = byron.fit.make_fitness(3.0)
    assert str(individual).startswith(f"𝐢{individual.id} (")


def test_header(individual: Individual) -> None:
    header = individual.dump().split('\n')[0]
    assert header.startswith(f"; Automagically written by Byron v{byron.__version__}")


def test_phenotype(individual: Individual) -> None:
    lines = body(individual)
    assert lines[0] == 'begin'
    assert lines[-2:] == ['end', '']
    assert all(line.startswith('int ') and 0 <= int(line[4:]) < 256 for line in lines[1:-2])
    assert 3 <= len(lines[1:-2]) < 6


def test_clone(individual: Individual) -> None:
    clone = individual.clone
    assert clone is not individual
    assert clone.id != individual.id
    assert clone.dump({'$dump_header': False}) == individual.dump(
        {'$dump_header': False}
    )  # the header holds a timestamp
    assert clone.lineage.operator is None
    assert clone.lineage.parents == (individual,)
    assert not clone.finalized
    # the genomes are independent
    original = individual.dump({'$dump_header': False})
    parameter = next(p for p in clone.parameters if isinstance(p.value, int))
    parameter.value = (parameter.value + 1) % 256
    assert individual.dump({'$dump_header': False}) == original
    assert clone.dump({'$dump_header': False}) != original


def test_global_extra_parameters(individual: Individual) -> None:
    lines = body(individual, DEFAULT_EXTRA_PARAMETERS | {'_text_before_macro': '\t', '_text_after_macro': ' ;\n'})
    assert lines[0] == '\tbegin ;'
    assert all(line.startswith('\t') and line.endswith(' ;') for line in lines[:-1])


def test_comment_parameter(individual: Individual) -> None:
    header = individual.dump(DEFAULT_EXTRA_PARAMETERS | {'_comment': '#'}).split('\n')[0]
    assert header.startswith('# Automagically written by Byron')


def test_partial_extra_parameters(individual: Individual) -> None:
    """A partial dict overrides the defaults instead of replacing them."""
    assert individual.dump({'_comment': '#'}).startswith('# Automagically written by Byron')


def test_no_header(individual: Individual) -> None:
    assert individual.dump({'$dump_header': False}).split('\n') == body(individual)


def test_no_header_global_option(individual: Individual, monkeypatch: pytest.MonkeyPatch) -> None:
    lines = body(individual)
    monkeypatch.setitem(DEFAULT_OPTIONS, '$dump_header', False)
    assert individual.dump().split('\n') == lines


def test_stripped(individual: Individual) -> None:
    """No header, no node information, nothing after the macros."""
    lines = body(individual)
    assert individual.dump({'$stripped': True}) == ''.join(lines)
    assert individual.dump({'$stripped': True, '$dump_node_info': True}) == ''.join(lines)


def test_stripped_global_option(individual: Individual, monkeypatch: pytest.MonkeyPatch) -> None:
    """The option wins over the defaults the population passes."""
    lines = body(individual)
    monkeypatch.setitem(DEFAULT_OPTIONS, '$stripped', True)
    assert individual.dump() == ''.join(lines)
    assert individual.dump(DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS) == ''.join(lines)


def test_stripped_keeps_the_extra_parameters_of_the_frames() -> None:
    integer = byron.f.macro('{v}', v=byron.f.integer_parameter(0, 10))
    top_frame = byron.f.bunch([integer], size=3, extra_parameters={'_text_after_macro': ' '})
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    assert individual.dump({'$stripped': True}) == ' '.join(body(individual)).strip() + ' '


def test_stripped_in_the_top_frame() -> None:
    """Declared by a frame, it strips its subtree and drops the header."""
    integer = byron.f.macro('{v}', v=byron.f.integer_parameter(0, 10))
    top_frame = byron.f.bunch([integer], size=3, extra_parameters={'$stripped': True})
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    assert re.fullmatch(r'\d{3}', individual.dump())
    assert individual.dump({'$dump_node_info': True}) == individual.dump()
    assert byron.f.as_text(individual) == individual.dump()


def test_stripped_in_an_inner_frame() -> None:
    """Only the subtree of the frame is stripped; the header stays."""
    integer = byron.f.macro('{v}', v=byron.f.integer_parameter(0, 10))
    inner = byron.f.bunch([integer], size=3, extra_parameters={'$stripped': True})
    top_frame = byron.f.sequence([byron.f.macro('begin'), inner, byron.f.macro('end')])
    byron.rrandom.seed(42)
    lines = body(random_individual(top_frame=top_frame)[0])
    assert lines[0] == 'begin' and re.fullmatch(r'\d{3}end', lines[1]) and lines[2:] == ['']


def test_macro_extra_parameters() -> None:
    indented = byron.f.macro('nop', _text_before_macro='    ')
    top_frame = byron.f.sequence([byron.f.macro('label:'), indented, indented])
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    assert body(individual) == ['label:', '    nop', '    nop', '']
