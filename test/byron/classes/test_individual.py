# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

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


def test_describe_without_lineage() -> None:
    """An individual built directly has no lineage, hence no parents."""
    individual = Individual(byron.f.sequence([byron.f.macro('nop')]))
    assert individual.lineage is None
    description = individual.describe(include_fitness=False, max_recursion=None)
    assert '\n' not in description and description.endswith(' / None')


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
    top_frame = byron.f.bunch([integer], size=3, _text_after_macro=' ')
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


@pytest.mark.paranoia
def test_edge_keys_are_checked() -> None:
    """FRAMEWORK edges have key 0; LINK edges, the key of a parameter (>= 1)."""
    target = byron.f.macro('t_keys')
    ref = byron.f.macro('r_keys {p}', p=byron.f.global_reference(target, first_macro=False))
    top_frame = byron.f.sequence([byron.f.bunch([target], size=2), byron.f.bunch([ref], size=1)])
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    assert individual.run_paranoia_checks()
    G = individual.genome

    u, v, k = next((u, v, k) for u, v, k, d in G.edges(keys=True, data='_type') if d == FRAMEWORK and u != 0)
    data = G.edges[u, v, k]
    G.remove_edge(u, v, k)
    G.add_edge(u, v, key=3, **data)
    with pytest.raises(AssertionError, match='other than 0'):
        individual.run_paranoia_checks()
    G.remove_edge(u, v, 3)
    G.add_edge(u, v, key=0, **data)
    assert individual.run_paranoia_checks()
