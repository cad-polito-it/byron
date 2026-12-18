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

"""Tests for `frame_parameter`, a parameter that writes a whole frame."""

import json
import re

import networkx as nx
import pytest

import byron
from byron.classes.frame import MacroBunch
from byron.classes.individual import Individual
from byron.classes.node import NODE_ZERO
from byron.classes.parameter import ParameterFrameABC
from byron.framework.parameter_structural_global import _packing_view
from byron.operators.crossovers import (
    _copy_subtrees,
    _subtree,
    bunch_onepoint_crossover,
    subtree_crossover,
    swap_selement,
)
from byron.operators.initializers import random_individual
from byron.operators.mutations import add_macro_to_bunch, generic_parameter_mutation, remove_macro_from_bunch
from byron.tools.graph import get_node_parameters, get_structure
from byron.user_messages import ByronOperatorFailure

EXPRESSION = r'[xyz]([-+*][xyz])*'


def make_expression() -> type:
    """A frame for expressions such as `x+y*z`, one macro per symbol."""
    var = byron.f.macro('{v}', v=byron.f.choice_parameter(['x', 'y', 'z']))
    op = byron.f.macro('{o}', o=byron.f.choice_parameter(['+', '-', '*']))
    return byron.f.bnf([[var], [var, op, byron.f.SELF]])


def make_statements(creative_zeal: int | float = 1.0) -> type:
    """A grammar of assignments and of `if` statements with a block."""
    assignment = byron.f.macro(
        '{a} = {b}', a=byron.f.choice_parameter(['x', 'y', 'z']), b=byron.f.integer_parameter(0, 10)
    )
    block = byron.f.bunch([assignment], size=(1, 4))
    statement = byron.f.macro(
        'if {c} then\n{b}end',
        c=byron.f.frame_parameter(make_expression(), creative_zeal=creative_zeal),
        b=byron.f.frame_parameter(block, creative_zeal=creative_zeal, strip=False),
    )
    return byron.f.sequence([byron.f.bunch([statement, assignment], size=(2, 6))])


def frame_parameters(individual: Individual) -> list[ParameterFrameABC]:
    """The frame parameters of an individual."""
    return [p for _, p in get_node_parameters(individual.genome) if isinstance(p, ParameterFrameABC)]


def body(individual: Individual) -> str:
    """The phenotype without the header line."""
    return individual.dump().split('\n', 1)[1]


def check_genome(individual: Individual) -> None:
    """Checks the structure of an individual with frame parameters.

    It is valid, the text of no packed tree includes itself, every tree under
    node zero but the body is packed, and the phenotype is a list of
    statements.
    """
    G = individual.genome
    assert individual.valid
    assert nx.is_directed_acyclic_graph(_packing_view(G))
    roots = list(get_structure(G).successors(NODE_ZERO))
    assert set(roots[1:]) == Individual._packed_roots(G)
    statement = rf'(if {EXPRESSION} then\n([xyz] = \d\n)+end|[xyz] = \d)\n'
    assert re.fullmatch(f'({statement})+', body(individual)), body(individual)


def test_stripped_tree_is_written_in_its_macro() -> None:
    """Each assignment writes its own expression, on one line."""
    assignment = byron.f.macro('a = {e}', e=byron.f.frame_parameter(make_expression()))
    top_frame = byron.f.sequence([byron.f.bunch([assignment], size=(3, 6))])
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    lines = individual.dump().splitlines()
    assert sum('Automagically' in line for line in lines) == 1
    assert all(re.fullmatch(f'a = {EXPRESSION}', line) for line in lines[1:]), lines
    parameters = frame_parameters(individual)
    assert len(lines) - 1 == len(parameters) == len(Individual._packed_roots(individual.genome))


def test_unstripped_tree_keeps_its_lines() -> None:
    """A condition is packed in one line, a block keeps a line per statement."""
    byron.rrandom.seed(42)
    for _ in range(5):
        individual = random_individual(top_frame=make_statements())[0]
        check_genome(individual)
        assert 'if ' in body(individual)


def test_stripped_option_is_forced_on_the_tree() -> None:
    """`strip=True` strips the tree even when the dump is not stripped."""
    line = byron.f.macro('{v};', v=byron.f.choice_parameter(['a', 'b']))
    lines = byron.f.bunch([line], size=(2, 4))
    for strip, pattern in [(True, r'\[([ab];)+\]\n'), (False, r'\[([ab];\n)+\]\n')]:
        top_frame = byron.f.sequence([byron.f.macro('[{p}]', p=byron.f.frame_parameter(lines, strip=strip))])
        individual = random_individual(top_frame=top_frame)[0]
        assert re.fullmatch(pattern, body(individual)), body(individual)


@pytest.mark.parametrize('strip', [True, 'strip', None, False, ''])
def test_strip_aliases(strip: bool | str | None) -> None:
    """`True` and `'strip'` give one class; `None`, `False` and `''` another."""
    expression = make_expression()
    stripped = byron.f.frame_parameter(expression)
    unstripped = byron.f.frame_parameter(expression, strip=None)
    assert byron.f.frame_parameter(expression, strip=strip) is (stripped if strip else unstripped)


def test_strip_callable_is_applied_to_the_dump() -> None:
    """A callable `strip` gets the dump of the tree, not stripped."""
    line = byron.f.macro('{v};', v=byron.f.choice_parameter(['a', 'b']))
    lines = byron.f.bunch([line], size=(2, 4))
    seen = list()

    def shout(text: str) -> str:
        seen.append(text)
        return text.upper().replace('\n', ' ')

    top_frame = byron.f.sequence([byron.f.macro('[{p}]', p=byron.f.frame_parameter(lines, strip=shout))])
    individual = random_individual(top_frame=top_frame)[0]
    assert re.fullmatch(r'\[([AB]; )+\]\n', body(individual)), body(individual)
    assert all(re.fullmatch(r'([ab];\n)+', text) for text in seen), seen


def test_strip_sympy_simplifies_the_expression() -> None:
    """With `'sympy'`, the stripped expression is written back by SymPy."""
    sympy = pytest.importorskip('sympy')
    expression = make_expression()
    top_frame = byron.f.sequence([byron.f.macro('a = {e}', e=byron.f.frame_parameter(expression, strip='sympy'))])
    plain = byron.f.sequence([byron.f.macro('a = {e}', e=byron.f.frame_parameter(expression))])
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    byron.rrandom.seed(42)
    reference = random_individual(top_frame=plain)[0]
    text = body(reference).removeprefix('a = ').strip()
    assert body(individual) == f'a = {sympy.parse_expr(text)}\n'


@pytest.mark.parametrize(
    ('text', 'expected'),
    [
        ('I*I', 'I**2'),  # I is a symbol, not the imaginary unit
        ('N*2', '2*N'),  # N is a symbol, not SymPy's numeric evaluation
        ('S+1', 'S + 1'),  # S is a symbol, not the singleton registry
        ('x^2', 'x**2'),  # ^ is a power, not an exclusive or
        ('x*x+x*x*(3+2)', '6*x**2'),
    ],
)
def test_sympy_reads_the_names_of_the_grammar(text: str, expected: str) -> None:
    """SymPy's own names keep the meaning of the grammar (M22)."""
    pytest.importorskip('sympy')
    assert Individual._simplify_with_sympy(text) == expected


def test_sympy_keeps_a_text_it_cannot_parse() -> None:
    """A text that is not an expression is kept, with a warning (M22)."""
    pytest.importorskip('sympy')
    with pytest.warns(UserWarning, match='SymPy can'):
        assert Individual._simplify_with_sympy('lambda') == 'lambda'


def test_strip_sympy_without_sympy_warns(monkeypatch: pytest.MonkeyPatch) -> None:
    """Without SymPy, `'sympy'` warns and does not strip the tree."""
    import importlib.util

    find_spec = importlib.util.find_spec
    monkeypatch.setattr(importlib.util, 'find_spec', lambda name: None if name == 'sympy' else find_spec(name))
    expression = make_expression()
    with pytest.warns(UserWarning, match='SymPy is not installed'):
        parameter = byron.f.frame_parameter(expression, strip='sympy')
    assert parameter is byron.f.frame_parameter(expression, strip=None)


@pytest.mark.paranoia
def test_strip_unknown_string_warns() -> None:
    """An unknown string warns, and does not strip the tree."""
    expression = make_expression()
    with pytest.warns(UserWarning, match='unknown strip'):
        parameter = byron.f.frame_parameter(expression, strip='sympathy')
    assert parameter is byron.f.frame_parameter(expression, strip=None)
    with pytest.raises(AssertionError, match='invalid strip'):
        byron.f.frame_parameter(expression, strip=42)


def test_zero_zeal_shares_the_tree() -> None:
    """With zeal 0 every parameter shares the first tree of its frame."""
    expression = make_expression()
    assignment = byron.f.macro('a = {e}', e=byron.f.frame_parameter(expression, creative_zeal=0))
    top_frame = byron.f.sequence([byron.f.bunch([assignment], size=(3, 6))])
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    assert len(Individual._packed_roots(individual.genome)) == 1
    assert len(set(body(individual).splitlines())) == 1


@pytest.mark.parametrize('creative_zeal', [0, 1.0])
def test_mutation_replaces_the_tree(creative_zeal: int | float) -> None:
    """A mutation gives a new tree to all the sharing parameters, or to one."""
    assignment = byron.f.macro('a = {e}', e=byron.f.frame_parameter(make_expression(), creative_zeal=creative_zeal))
    top_frame = byron.f.sequence([byron.f.bunch([assignment], size=(3, 6))])
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    parameters = frame_parameters(individual)
    before = [p.value for p in parameters]

    parameters[0].mutate()
    after = [p.value for p in parameters]
    assert after[0] not in before
    if creative_zeal == 0:
        assert len(set(before)) == 1 and len(set(after)) == 1  # together
    else:
        assert after[1:] == before[1:]  # only the mutated parameter
    individual.discard_useless_components()
    assert before[0] not in individual.genome
    assert Individual._packed_roots(individual.genome) == set(after)


def make_recursive_expression(name: str) -> type:
    """A grammar whose expressions write expressions through their name."""
    nested = byron.f.macro(
        '({a}{o}{b})',
        a=byron.f.frame_parameter(name, creative_zeal=0),
        o=byron.f.choice_parameter(['+', '*']),
        b=byron.f.frame_parameter(name, creative_zeal=1),
    )
    leaves = [
        byron.f.macro('{v}', v=byron.f.choice_parameter(['x', 'y', 'z'])),
        byron.f.macro('{n}', n=byron.f.integer_parameter(0, 10)),
        byron.f.macro('k'),
    ]
    expression = byron.f.alternative([*leaves, nested], name=name)
    return byron.f.sequence(
        [byron.f.bunch([byron.f.macro('e = {e}', e=byron.f.frame_parameter(expression, creative_zeal=1))], size=(2, 4))]
    )


def test_recursive_frame_through_its_name() -> None:
    """A frame may write instances of itself, without cycles."""
    top_frame = make_recursive_expression('test_frame_parameter.expression')
    term = r'([xyzk]|\d)'
    byron.rrandom.seed(42)
    individuals = [random_individual(top_frame=top_frame)[0] for _ in range(5)]
    for _ in range(50):
        individuals += generic_parameter_mutation(byron.rrandom.choice(individuals))
    for individual in individuals:
        assert individual.valid
        assert nx.is_directed_acyclic_graph(_packing_view(individual.genome))
        for line in body(individual).splitlines():
            text = line.removeprefix('e = ')
            while re.search(rf'\({term}[+*]{term}\)', text):  # reduce the innermost pairs
                text = re.sub(rf'\({term}[+*]{term}\)', 'x', text)
            assert re.fullmatch(term, text), line


def make_formula() -> type:
    """The grammar of the BNF notebook: numbers, `x`, operators, parentheses."""
    leaf = byron.f.alternative([byron.f.integer_parameter(1, 10), 'x'])
    op = byron.f.choice_parameter(['+', '-', '*'])
    return byron.f.bnf([[leaf], [byron.f.SELF, op, byron.f.SELF], ['(', byron.f.SELF, ')']], depth_limit=6)


def tree_types(individual: Individual, root: int) -> list[type]:
    """The types of the nodes of a tree, in preorder."""
    return [type(individual.genome.nodes[n]['_selement']) for n in _subtree(individual.genome, root)]


def test_partial_mutation_with_zero_strength_keeps_the_tree() -> None:
    """With strength 0, the tree is left as it is."""
    top_frame = byron.f.sequence([byron.f.macro('a = {e}', e=byron.f.frame_parameter(make_formula()))])
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    (parameter,) = frame_parameters(individual)
    value, text = parameter.value, body(individual)
    parameter.mutate(0)
    assert parameter.value == value and body(individual) == text


def test_partial_mutation_changes_a_copy_of_the_tree() -> None:
    """A partial mutation changes parameters, and switches alternatives."""
    top_frame = byron.f.sequence([byron.f.macro('a = {e}', e=byron.f.frame_parameter(make_formula()))])
    byron.rrandom.seed(42)
    parent = random_individual(top_frame=top_frame)[0]
    switched = tweaked = 0
    for _ in range(100):
        offspring = parent.clone
        (parameter,) = frame_parameters(offspring)
        old_tree, text = parameter.value, body(parent)
        try:
            parameter.mutate(0.5)
        except ByronOperatorFailure:
            continue  # a new subtree nested too deep
        assert body(parent) == text
        if parameter.value == old_tree:
            assert body(offspring) == text  # no step was drawn
            continue
        assert old_tree in offspring.genome  # until the useless nodes go
        if tree_types(offspring, parameter.value) == tree_types(offspring, old_tree):
            tweaked += 1
        else:
            switched += 1
        offspring.discard_useless_components()
        assert old_tree not in offspring.genome
        assert offspring.valid
        parent = offspring
    assert switched and tweaked


def test_partial_mutation_of_a_shared_tree() -> None:
    """With zeal 0, all the parameters that share a tree get its new copy."""
    assignment = byron.f.macro('a = {e}', e=byron.f.frame_parameter(make_formula(), creative_zeal=0))
    top_frame = byron.f.sequence([byron.f.bunch([assignment], size=(3, 6))])
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    parameters = frame_parameters(individual)
    (old_tree,) = {p.value for p in parameters}
    while parameters[0].value == old_tree:
        try:
            parameters[0].mutate(0.9)
        except ByronOperatorFailure:
            individual = random_individual(top_frame=top_frame)[0]  # too deep
            parameters = frame_parameters(individual)
            (old_tree,) = {p.value for p in parameters}
    assert len({p.value for p in parameters}) == 1
    individual.discard_useless_components()
    assert len(set(body(individual).splitlines())) == 1


def test_partial_mutation_keeps_the_nested_trees() -> None:
    """The copy of a tree shares the trees of its nested frame parameters."""
    top_frame = make_recursive_expression('test_frame_parameter.nested')
    byron.rrandom.seed(42)
    individuals = [random_individual(top_frame=top_frame)[0] for _ in range(5)]
    for _ in range(50):
        offspring = byron.rrandom.choice(individuals).clone
        parameter = byron.rrandom.choice(frame_parameters(offspring))
        try:
            parameter.mutate(0.7)
        except ByronOperatorFailure:
            continue
        offspring.discard_useless_components()
        assert offspring.valid
        assert nx.is_directed_acyclic_graph(_packing_view(offspring.genome))
        assert all(p.value is not None for p in frame_parameters(offspring))
        individuals.append(offspring)


def test_json_round_trip() -> None:
    """Frame parameters and their trees survive a checkpoint."""
    top_frame = make_statements(creative_zeal=1)
    byron.rrandom.seed(42)
    original = random_individual(top_frame=top_frame)[0]
    copy = Individual(top_frame)
    copy.from_json(json.loads(json.dumps(original.to_json())))
    assert body(copy) == body(original)
    check_genome(copy)


def test_operators_keep_the_genome_consistent() -> None:
    """Mutations and crossovers never leave stray or cyclic packed trees."""
    top_frame = make_statements(creative_zeal=1)
    operators = [generic_parameter_mutation, add_macro_to_bunch, remove_macro_from_bunch]
    crossovers = [subtree_crossover, swap_selement]
    byron.rrandom.seed(42)
    population = [random_individual(top_frame=top_frame)[0] for _ in range(6)]
    offspring = list()
    for _ in range(200):
        if byron.rrandom.boolean():
            offspring += byron.rrandom.choice(operators)(byron.rrandom.choice(population))
        else:
            parent1, parent2 = byron.rrandom.choice(population), byron.rrandom.choice(population)
            offspring += byron.rrandom.choice(crossovers)(parent1, parent2)
        population = (population + offspring)[-12:]
    assert offspring
    for individual in offspring:
        check_genome(individual)


def test_subtree_crossover_keeps_the_donor_tree() -> None:
    """A crossover on a packed root gives the donor's tree to the parameter.

    The packed tree is the only inner frame, so the crossover replaces it,
    and the child writes the value of the donor, not a new random one.
    """
    leaf = byron.f.sequence([byron.f.macro('{v}', v=byron.f.integer_parameter(0, 1_000_000))])
    top_frame = byron.f.sequence([byron.f.macro('a = {e}', e=byron.f.frame_parameter(leaf))])
    byron.rrandom.seed(42)
    parent1, parent2 = random_individual(top_frame=top_frame)[0], random_individual(top_frame=top_frame)[0]
    assert body(parent1) != body(parent2)
    (child,) = subtree_crossover(parent1, parent2)
    assert body(child) == body(parent2)
    assert len(Individual._packed_roots(child.genome)) == 1


def test_remove_macro_from_bunch_stays_in_the_bunch() -> None:
    """The mutation never removes a macro from the tree of a frame parameter.

    It used to look for candidates along `LINK` edges too, and reached the
    macros of the packed tree, whose in-degree is 1.
    """
    leaf = byron.f.sequence([byron.f.macro('a'), byron.f.macro('b')])
    line = byron.f.macro('[{p}]', p=byron.f.frame_parameter(leaf))
    top_frame = byron.f.sequence([byron.f.bunch([line], size=(1, 4))])
    byron.rrandom.seed(42)
    for _ in range(20):
        for child in remove_macro_from_bunch(random_individual(top_frame=top_frame)[0]):
            assert re.fullmatch(r'(\[ab\]\n)+', body(child)), body(child)


def test_discard_removes_a_stale_tree_that_references_a_live_one() -> None:
    """A tree that nobody references goes, even if it references a kept one."""
    leaf = byron.f.sequence([byron.f.macro('{v}', v=byron.f.choice_parameter(['x', 'y']))])
    inner = byron.f.sequence([byron.f.macro('[{y}]', y=byron.f.frame_parameter(leaf, creative_zeal=0))])
    outer = byron.f.macro('{x}', x=byron.f.frame_parameter(inner))
    shared = byron.f.macro('{z}', z=byron.f.frame_parameter(leaf, creative_zeal=0))
    top_frame = byron.f.sequence([outer, shared])
    byron.rrandom.seed(42)
    individual = random_individual(top_frame=top_frame)[0]
    G = individual.genome
    # y and z have the same class: tell them apart by their macro
    (x,) = [G.nodes[n]['x'] for n in G if type(G.nodes[n]['_selement']) is outer]
    (z,) = [G.nodes[n]['z'] for n in G if type(G.nodes[n]['_selement']) is shared]
    stale, live = x.value, z.value
    assert {p.value for p in frame_parameters(individual)} == {stale, live}  # y shares z's tree

    x.value = None
    individual.discard_useless_components()
    assert stale not in G and live in G


def test_signature_tells_the_options_apart() -> None:
    """The signature of a grammar depends on `strip` and on the zeal."""
    expression = make_expression()
    digests = [
        byron.f.signature(
            byron.f.sequence([byron.f.macro('{e}', e=byron.f.frame_parameter(expression, **options))])
        ).digest
        for options in [{}, {}, {'strip': False}, {'creative_zeal': 1}, {'creative_zeal': 0.5}]
    ]
    assert digests[0] == digests[1]
    assert len(set(digests)) == 4


@pytest.mark.paranoia
def test_factory_is_cached_and_typed() -> None:
    """Equal arguments give the same class, but a zeal of 1 is not 1.0."""
    expression = make_expression()
    assert byron.f.frame_parameter(expression) is byron.f.frame_parameter(expression, creative_zeal=1.0)
    assert byron.f.frame_parameter(expression, creative_zeal=1) is not byron.f.frame_parameter(expression)
    with pytest.raises(AssertionError, match='invalid creative zeal'):
        byron.f.frame_parameter(expression, creative_zeal=1.5)
    with pytest.raises(AssertionError, match='invalid target frame'):
        byron.f.frame_parameter(byron.f.macro('nop'))


def make_nested_statements() -> type:
    """Statements whose expressions and blocks are frame parameters.

    The values are drawn among a million, so a line of an offspring that
    comes from neither parent is a new random one. The condition and the
    assignment have different frames, so a crossover cannot move a value
    from one to the other.
    """
    condition = byron.f.sequence([byron.f.macro('{v}', v=byron.f.integer_parameter(0, 1_000_000))])
    value = byron.f.sequence([byron.f.macro('{v}', v=byron.f.integer_parameter(0, 1_000_000))])
    assignment = byron.f.macro('a = {e}', e=byron.f.frame_parameter(value))
    block = byron.f.bunch([assignment], size=(1, 3))
    statement = byron.f.macro(
        'if {c}:\n{b}end', c=byron.f.frame_parameter(condition), b=byron.f.frame_parameter(block, strip=False)
    )
    # an inner frame, which subtree_crossover may replace with its macros
    clause = byron.f.alternative([statement, assignment])
    return byron.f.sequence([byron.f.bunch([clause], size=(2, 6))])


@pytest.mark.parametrize('crossover', [bunch_onepoint_crossover, subtree_crossover, swap_selement])
def test_crossovers_keep_the_packed_trees(crossover) -> None:
    """Every line of an offspring comes from one of its parents (M19).

    The packed trees of the copied macros, nested ones included, are copied
    with them, instead of being replaced by new random ones.
    """
    top_frame = make_nested_statements()
    byron.rrandom.seed(42)
    population = [random_individual(top_frame=top_frame)[0] for _ in range(6)]
    children = 0
    for _ in range(100):
        parent1, parent2 = byron.rrandom.choice(population), byron.rrandom.choice(population)
        lines = set(body(parent1).splitlines()) | set(body(parent2).splitlines())
        try:
            offspring = crossover(parent1, parent2)
        except ByronOperatorFailure:
            continue
        for child in offspring:
            assert child.valid
            assert nx.is_directed_acyclic_graph(_packing_view(child.genome))
            assert set(body(child).splitlines()) <= lines, body(child)
            children += 1
    assert children > 10


def test_copy_shares_the_copied_packed_trees() -> None:
    """Frame parameters that share a tree share its copy (M19)."""
    leaf = byron.f.sequence([byron.f.macro('{v}', v=byron.f.integer_parameter(0, 1_000_000))])
    assignment = byron.f.macro('a = {e}', e=byron.f.frame_parameter(leaf, creative_zeal=0))
    top_frame = byron.f.sequence([byron.f.bunch([assignment], size=(3, 4))])
    byron.rrandom.seed(42)
    donor, receiver = random_individual(top_frame=top_frame)[0], random_individual(top_frame=top_frame)[0]
    (bunch,) = [n for n in donor.genome if isinstance(donor.genome.nodes[n]['_selement'], MacroBunch)]
    G1 = receiver.genome
    roots = _copy_subtrees(donor.genome, list(donor.genome.successors(bunch)), G1)
    targets = {G1.nodes[r]['e'].value for r in roots}
    assert len(targets) == 1
    (target,) = targets
    assert target not in donor.genome and target in G1.successors(NODE_ZERO)
