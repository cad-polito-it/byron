# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for `Individual`: structure, cloning and phenotype rendering."""

import gc
import re
import weakref

import networkx as nx
import pytest

import byron
from byron.classes.individual import Individual
from byron.classes.node import NODE_ZERO
from byron.classes.node_reference import NodeReference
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


def test_text_parameters_are_formatted() -> None:
    """Known bug L17: they may contain variables, as the label does."""
    five = byron.g.macro('add {v}', v=byron.g.integer_parameter(5, 6), _text_before_macro='{_node} {v:02} ')
    top_frame = byron.g.sequence([five], _text_before_frame='<{_node.type_}>', _text_after_node='{{{_comment}}}')
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    text = individual.create_phenotype({'$dump_header': False})
    frame, macro = (individual.canonic_representation.G.nodes[n]['_selement'] for n in (1, 2))
    assert text == f'<{type(frame)}>{{;}}n2 05 add 5\n{{;}}' and isinstance(macro, five)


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


@pytest.mark.paranoia
@pytest.mark.parametrize('alternative', [False, True])
def test_parameters_are_fastened_to_their_own_individual(alternative: bool) -> None:
    """Neither a copy of the genome nor another node of it is accepted."""
    target = byron.g.local_reference(backward=True, loop=True, forward=True)
    if alternative:
        target = byron.g.alternative([target, byron.g.local_reference(backward=True, loop=True)])
    byron.rrandom.seed(42)
    top_frame = byron.g.bunch([byron.g.macro('jmp {t}', t=target)], size=5)
    individual = generate_individual(top_frame=top_frame).clone  # not finalized
    assert individual.run_paranoia_checks()
    G = individual.genome
    first, second = [n for n in individual.nodes if 't' in G.nodes[n]][:2]
    parameter = G.nodes[first]['t']
    # the alternative, if there is one, and the reference
    for fastened in {id(p): p for p in (parameter, parameter.reference)}.values():
        for wrong in NodeReference(G.copy(), first), NodeReference(G, second):
            fastened._node_reference = wrong
            with pytest.raises(AssertionError, match='fastened outside its individual'):
                individual.run_paranoia_checks()
        fastened._node_reference = NodeReference(G, first)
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


# =[ Equality ]===============================================================


def test_equality_is_about_the_genotype(individual: Individual) -> None:
    clone = individual.clone
    assert clone == individual and individual == clone
    clone.finalize()
    individual.fitness = make_fitness(1.0)
    assert clone == individual and individual == clone  # only one is evaluated
    changed = individual.clone
    _change(changed)
    assert changed != individual and individual != changed
    assert individual != individual.fingerprint and individual != None  # noqa: E711 (it tests the operator)


def test_the_genome_outlives_the_individual(individual: Individual) -> None:
    """A genome kept by the caller is not emptied with its individual."""
    clone = individual.clone
    genome, nodes, alive = clone.genome, list(clone.genome), weakref.ref(clone)
    del clone
    assert alive() is None
    assert list(genome) == nodes


def test_the_genome_is_freed_with_the_individual(labeled: Individual) -> None:
    """The references of a genome do not keep it alive."""
    clone = labeled.clone
    assert any(p.reference is not None for p in clone.parameters)
    genome = weakref.ref(clone.genome)
    del clone
    gc.collect()  # the parameters and the genome refer to each other
    assert genome() is None


def test_equality_through_a_proxy(individual: Individual) -> None:
    """The parents in a lineage are weak proxies."""
    assert individual == weakref.proxy(individual)
    assert individual.clone == weakref.proxy(individual)


def test_equality_ignores_the_fitness(individual: Individual) -> None:
    """A noisy fitness function may give two values to the same genotype."""
    twin = individual.clone
    twin.finalize()
    individual.fitness = make_fitness(1.0)
    assert individual == twin  # only one of them is evaluated
    twin.fitness = make_fitness(2.0)
    assert individual == twin


def test_hash_agrees_with_equality(individual: Individual) -> None:
    twin, changed = individual.clone, individual.clone
    _change(changed)
    twin.finalize()
    changed.finalize()
    assert hash(twin) == hash(individual)
    assert len({individual, twin, changed}) == 2


@pytest.mark.paranoia
def test_hash_needs_a_finalized_individual(individual: Individual) -> None:
    with pytest.raises(AssertionError, match="can't hash .* expected a finalized individual"):
        hash(individual.clone)


def test_fingerprint_is_cached_once_finalized(individual: Individual) -> None:
    fingerprint = individual.fingerprint
    assert individual.fingerprint is fingerprint
    clone = individual.clone
    assert individual.fingerprint is fingerprint  # cloning keeps it
    assert individual.canonic_representation.fingerprint is fingerprint
    assert clone.fingerprint == fingerprint and clone.fingerprint is not clone.fingerprint
    _change(clone)
    assert clone.fingerprint != fingerprint
    clone.finalize()
    assert clone.fingerprint != fingerprint and clone.fingerprint is clone.fingerprint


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


def test_symbols_of_a_clone(individual: Individual) -> None:
    clone = individual.clone
    assert clone.symbols == individual.symbols
    _change(clone)
    assert clone.symbols != individual.symbols


def test_number_of_symbols(individual: Individual) -> None:
    """A node gives a symbol for each of its ancestors, itself, and one more."""
    depth = nx.single_source_shortest_path_length(individual.syntactic_tree, NODE_ZERO)
    assert individual.symbols.total() == sum(d + 2 for d in depth.values())


def test_symbols_of_moved_code(individual: Individual) -> None:
    """Swapping two macros changes only the symbols with their positions."""
    clones = individual.clone, individual.clone
    for clone, values in zip(clones, [(1, 2), (2, 1)], strict=True):
        first, second = [p for p in clone.parameters if isinstance(p.value, int)][:2]
        first.value, second.value = values
    one, two = (c.symbols for c in clones)
    assert (one - two).total() == (two - one).total() == 2


def test_symbols_ignore_the_position_of_a_target(labeled: Individual) -> None:
    """A reference to another node of the same class changes one symbol."""
    clone = labeled.clone
    parameter = next(p for p in clone.parameters if p.reference is not None)
    target = parameter.value
    type_ = type(clone.genome.nodes[target]['_selement'])
    parameter.value = next(n for n, d in clone.genome.nodes(data=True) if n != target and type(d['_selement']) is type_)
    assert (clone.symbols - labeled.symbols).total() == 1


def test_symbols_are_cached_once_finalized(individual: Individual) -> None:
    symbols = individual.symbols
    assert individual.symbols is symbols
    clone = individual.clone
    assert individual.symbols is symbols  # cloning keeps it
    assert clone.symbols is not symbols and clone.symbols is not clone.symbols
