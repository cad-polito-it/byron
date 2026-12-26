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
from byron.classes.population import Population
from byron.classes.readymade_macros import MacroZero
from byron.fitness import make_fitness
from byron.global_symbols import DEFAULT_EXTRA_PARAMETERS, DEFAULT_OPTIONS, SYNTAX
from byron.operators.initializers import generate_individual


def body(individual: Individual, extra_parameters: dict | None = None) -> list[str]:
    """Returns the lines of the phenotype after the header."""
    return individual.create_phenotype(extra_parameters).split('\n')[1:]


@pytest.fixture
def individual() -> Individual:
    """A random individual with a bunch of integer macros."""
    integer = byron.g.macro('int {v}', v=byron.g.integer_parameter(0, 256))
    top_frame = byron.g.sequence([byron.g.macro('begin'), byron.g.bunch([integer], size=(3, 6)), byron.g.macro('end')])
    byron.rrandom.seed(42)
    return generate_individual(top_frame=top_frame)


def test_structure(individual: Individual) -> None:
    tree = individual.syntactic_tree
    assert nx.is_arborescence(tree)
    assert next(n for n, d in tree.in_degree() if d == 0) == NODE_ZERO
    assert isinstance(individual.genome.nodes[NODE_ZERO]['_selement'], MacroZero)
    assert all(individual.genome.edges[e]['_type'] == SYNTAX for e in individual.genome.edges(keys=True))
    assert individual.macros and individual.frames and individual.parameters


def test_str(individual: Individual) -> None:
    """`str()` works before and after the fitness is set, as in log messages."""
    clone = individual.clone  # not finalized
    assert str(clone) == f"𝕚{clone.id} (None / {clone.age})"
    assert str(individual) == f"𝐢{individual.id} (None / {individual.age})"
    individual.fitness = byron.fit.make_fitness(3.0)
    assert str(individual).startswith(f"𝐢{individual.id} (")


def test_header(individual: Individual) -> None:
    header = individual.create_phenotype().split('\n')[0]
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
    assert clone.create_phenotype({'$dump_header': False}) == individual.create_phenotype(
        {'$dump_header': False}
    )  # the header holds a timestamp
    assert clone.lineage.operator is None
    assert clone.lineage.parents == (individual,)
    assert not clone.finalized
    # the genomes are independent
    original = individual.create_phenotype({'$dump_header': False})
    parameter = next(p for p in clone.parameters if isinstance(p.value, int))
    parameter.value = (parameter.value + 1) % 256
    assert individual.create_phenotype({'$dump_header': False}) == original
    assert clone.create_phenotype({'$dump_header': False}) != original


def test_describe_without_lineage() -> None:
    """An individual built directly has no lineage, hence no parents."""
    individual = Individual(byron.g.sequence([byron.g.macro('nop')]))
    assert individual.lineage is None
    description = individual.describe(include_fitness=False, max_recursion=None)
    assert '\n' not in description and description.endswith(' / None')


def test_global_extra_parameters(individual: Individual) -> None:
    lines = body(individual, DEFAULT_EXTRA_PARAMETERS | {'_text_before_macro': '\t', '_text_after_macro': ' ;\n'})
    assert lines[0] == '\tbegin ;'
    assert all(line.startswith('\t') and line.endswith(' ;') for line in lines[:-1])


def test_comment_parameter(individual: Individual) -> None:
    header = individual.create_phenotype(DEFAULT_EXTRA_PARAMETERS | {'_comment': '#'}).split('\n')[0]
    assert header.startswith('# Automagically written by Byron')


def test_partial_extra_parameters(individual: Individual) -> None:
    """A partial dict overrides the defaults instead of replacing them."""
    assert individual.create_phenotype({'_comment': '#'}).startswith('# Automagically written by Byron')


def test_no_header(individual: Individual) -> None:
    assert individual.create_phenotype({'$dump_header': False}).split('\n') == body(individual)


def test_no_header_global_option(individual: Individual, monkeypatch: pytest.MonkeyPatch) -> None:
    lines = body(individual)
    monkeypatch.setitem(DEFAULT_OPTIONS, '$dump_header', False)
    assert individual.create_phenotype().split('\n') == lines


def test_stripped(individual: Individual) -> None:
    """No header, no node information, nothing after the macros."""
    lines = body(individual)
    assert individual.create_phenotype({'$stripped': True}) == ''.join(lines)
    assert individual.create_phenotype({'$stripped': True, '$dump_node_info': True}) == ''.join(lines)


def test_stripped_global_option(individual: Individual, monkeypatch: pytest.MonkeyPatch) -> None:
    """The option wins over the defaults the population passes."""
    lines = body(individual)
    monkeypatch.setitem(DEFAULT_OPTIONS, '$stripped', True)
    assert individual.create_phenotype() == ''.join(lines)
    assert individual.create_phenotype(DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS) == ''.join(lines)


def test_stripped_keeps_the_extra_parameters_of_the_frames() -> None:
    integer = byron.g.macro('{v}', v=byron.g.integer_parameter(0, 10))
    top_frame = byron.g.bunch([integer], size=3, _text_after_macro=' ')
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    assert individual.create_phenotype({'$stripped': True}) == ' '.join(body(individual)).strip() + ' '


def test_stripped_in_the_top_frame() -> None:
    """Declared by a frame, it strips its subtree and drops the header."""
    integer = byron.g.macro('{v}', v=byron.g.integer_parameter(0, 10))
    top_frame = byron.g.bunch([integer], size=3, extra_parameters={'$stripped': True})
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    assert re.fullmatch(r'\d{3}', individual.create_phenotype())
    assert individual.create_phenotype({'$dump_node_info': True}) == individual.create_phenotype()
    assert byron.as_text(individual) == individual.create_phenotype()


def test_stripped_in_an_inner_frame() -> None:
    """Only the subtree of the frame is stripped; the header stays."""
    integer = byron.g.macro('{v}', v=byron.g.integer_parameter(0, 10))
    inner = byron.g.bunch([integer], size=3, extra_parameters={'$stripped': True})
    top_frame = byron.g.sequence([byron.g.macro('begin'), inner, byron.g.macro('end')])
    byron.rrandom.seed(42)
    lines = body(generate_individual(top_frame=top_frame))
    assert lines[0] == 'begin' and re.fullmatch(r'\d{3}end', lines[1]) and lines[2:] == ['']


def test_macro_extra_parameters() -> None:
    indented = byron.g.macro('nop', _text_before_macro='    ')
    top_frame = byron.g.sequence([byron.g.macro('label:'), indented, indented])
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    assert body(individual) == ['label:', '    nop', '    nop', '']


@pytest.mark.paranoia
def test_edge_keys_are_checked() -> None:
    """SYNTAX edges have key 0; LINK edges, the key of a parameter (>= 1)."""
    target = byron.g.macro('t_keys')
    ref = byron.g.macro('r_keys {p}', p=byron.g.global_reference(target, first_macro=False))
    top_frame = byron.g.sequence([byron.g.bunch([target], size=2), byron.g.bunch([ref], size=1)])
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame).clone  # not finalized
    assert individual.run_paranoia_checks()
    G = individual.genome

    u, v, k = next((u, v, k) for u, v, k, d in G.edges(keys=True, data='_type') if d == SYNTAX and u != 0)
    data = G.edges[u, v, k]
    G.remove_edge(u, v, k)
    G.add_edge(u, v, key=3, **data)
    with pytest.raises(AssertionError, match='other than 0'):
        individual.run_paranoia_checks()
    G.remove_edge(u, v, 3)
    G.add_edge(u, v, key=0, **data)
    assert individual.run_paranoia_checks()


# =[ The phenotype and the finalized state ]==================================


@pytest.fixture
def labeled() -> Individual:
    """A random individual with references and counters, not finalized."""
    line = byron.g.macro(
        '{c} jmp {t}', c=byron.g.counter_parameter(), t=byron.g.local_reference(backward=True, loop=True, forward=True)
    )
    byron.rrandom.seed(42)
    return generate_individual(top_frame=byron.g.bunch([line], size=5)).clone


def _change(individual: Individual) -> None:
    """Changes the first integer of an individual."""
    parameter = next(p for p in individual.parameters if isinstance(p.value, int))
    parameter.value = (parameter.value + 1) % 256


def test_nodes_are_normalized_by_default(labeled: Individual) -> None:
    text = labeled.create_phenotype({'$dump_header': False})
    names = {int(n) for n in re.findall(r'\bn(\d+)', text)}
    assert names and names <= set(range(len(labeled.genome)))
    assert labeled.clone.create_phenotype({'$dump_header': False}) == text  # other ids, same text


def test_real_nodes(labeled: Individual) -> None:
    text = labeled.create_phenotype({'$dump_header': False}, real_nodes=True)
    names = {int(n) for n in re.findall(r'\bn(\d+)', text)}
    assert names and names <= {int(n) for n in labeled.genome}
    assert min(names) >= len(labeled.genome)


def test_create_phenotype_leaves_the_genome_alone(labeled: Individual) -> None:
    before = list(labeled.genome), [p.value for p in labeled.parameters]
    for _ in range(2):
        lines = labeled.create_phenotype({'$dump_header': False, '_label': ''}).splitlines()
        assert [line.split()[0] for line in lines] == ['1', '2', '3', '4', '5']  # restarted
    assert (list(labeled.genome), [p.value for p in labeled.parameters]) == before


def test_phenotype_is_cached_once_finalized(individual: Individual) -> None:
    """The very same object, before and after the evaluation."""
    assert individual.finalized and not individual.has_fitness
    text = individual.phenotype
    assert individual.phenotype is text
    individual.fitness = make_fitness(1.0)
    assert individual.has_fitness and individual.phenotype is text


def test_phenotype_is_not_cached_before(individual: Individual) -> None:
    """The phenotype of a clone follows its changes."""
    text = individual.phenotype
    clone = individual.clone
    assert not clone.finalized
    assert clone.phenotype.split('\n')[1:] == text.split('\n')[1:]
    _change(clone)
    assert clone.phenotype.split('\n')[1:] != text.split('\n')[1:]
    assert individual.phenotype is text


def test_phenotype_follows_the_global_parameters(individual: Individual, monkeypatch: pytest.MonkeyPatch) -> None:
    assert individual.phenotype.startswith('; ')
    monkeypatch.setitem(DEFAULT_EXTRA_PARAMETERS, '_comment', '#')
    assert individual.phenotype.startswith('# ')


def test_canonic_representation_keeps_the_state(individual: Individual) -> None:
    assert individual.canonic_representation.finalized
    assert not individual.clone.canonic_representation.finalized


@pytest.mark.paranoia
def test_a_finalized_genotype_cannot_change(individual: Individual) -> None:
    assert individual.run_paranoia_checks()
    with pytest.raises(AssertionError, match='expected an individual not finalized'):
        individual.genome = individual.clone.genome
    with pytest.raises(AssertionError, match='expected an individual not finalized'):
        individual.discard_useless_components()
    _change(individual)
    with pytest.raises(AssertionError, match='changed after it was finalized'):
        individual.run_paranoia_checks()
    with pytest.raises(AssertionError, match='changed after it was finalized'):
        individual.fitness = make_fitness(1.0)


@pytest.mark.paranoia
def test_fitness_is_set_once_and_after_finalizing(individual: Individual) -> None:
    clone = individual.clone
    with pytest.raises(AssertionError, match='expected a finalized individual'):
        clone.fitness = make_fitness(1.0)
    clone.finalize()
    clone.fitness = make_fitness(1.0)
    with pytest.raises(AssertionError, match='already set'):
        clone.fitness = make_fitness(2.0)


def test_the_phenotype_is_what_is_evaluated(individual: Individual) -> None:
    """A population finalizes an individual, and evaluates its phenotype."""
    received = list()

    @byron.fitness_function
    def fitness(phenotype: str) -> float:
        received.append(phenotype)
        return 1.0

    population = Population(individual.top_frame)
    clone = individual.clone
    population += [clone]
    assert clone.finalized and not clone.has_fitness
    byron.evaluator.PythonEvaluator(fitness)(population)
    assert clone.has_fitness and len(received) == 1 and received[0] is clone.phenotype
