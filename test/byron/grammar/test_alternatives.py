# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests of the alternatives of macros, of frames and of parameters."""

import json
import warnings
from collections import Counter

import pytest

import byron
import byron.user_messages.messaging as messaging
from byron.classes.frame import FrameAlternative, MacroBunch
from byron.classes.individual import Individual
from byron.classes.macro import Macro, MacroAlternative
from byron.classes.parameter import ParameterAlternative, ParameterChoiceABC, ParameterIntegerABC
from byron.grammar.parameter_structural_global import _macro_target
from byron.operators.initializers import generate_individual
from byron.operators.mutations import parameter_mutation_shared
from byron.operators.xover_tools import _copy_subtrees
from byron.tools.selector import select_nodes

g = byron.g


def body(individual: Individual) -> list[str]:
    """The lines of the phenotype, without the header."""
    return individual.create_phenotype().strip().splitlines()[1:]


def individuals(top_frame: type, number: int = 200) -> list[Individual]:
    """Random individuals, generated with a fixed seed."""
    byron.rrandom.seed(42)
    return [generate_individual(top_frame=top_frame) for _ in range(number)]


# =[ KIND ]===================================================================


def test_the_kind_is_that_of_the_forms() -> None:
    macro, frame, parameter = g.macro('ka'), g.sequence(['kb']), g.integer_parameter(0, 10)
    assert issubclass(g.alternative([macro, 'kc']), MacroAlternative)
    assert issubclass(g.alternative([frame, frame]), FrameAlternative)
    assert issubclass(g.alternative([frame, macro, 'kc']), FrameAlternative)
    assert issubclass(g.alternative([parameter, 'kc']), ParameterAlternative)
    assert issubclass(macro | 'kc', Macro)
    assert issubclass('kc' | parameter, ParameterAlternative)


@pytest.mark.paranoia
def test_parameters_do_not_mix() -> None:
    parameter = g.integer_parameter(0, 10)
    for other in (g.macro('ma'), g.sequence(['mb'])):
        with pytest.raises(AssertionError, match='alternative of parameters and other elements'):
            parameter | other


@pytest.mark.paranoia
@pytest.mark.parametrize('options', [{'name': 'x'}, {'max_instances': 2}, {'extra_parameters': {'_a': 1}}, {'_a': 1}])
def test_parameters_take_no_options(options: dict) -> None:
    with pytest.raises(AssertionError, match='with options'):
        g.alternative([g.integer_parameter(0, 10), 'a'], **options)


@pytest.mark.paranoia
def test_frame_and_shared_parameters_are_rejected() -> None:
    integer = g.integer_parameter(0, 10)
    for other in (g.frame_parameter(g.sequence(['ra'])), g.make_shared_parameter(integer)):
        with pytest.raises(AssertionError, match='frame or shared parameter'):
            integer | other


def test_references_are_accepted() -> None:
    integer = g.integer_parameter(0, 10)
    for reference in (g.local_reference(), g.global_reference(g.sequence(['rb']))):
        assert (integer | reference).ALTERNATIVES == (integer, reference)
        assert ('end' | reference).ALTERNATIVES[1] is reference


@pytest.mark.paranoia
def test_references_are_not_shared() -> None:
    reference, integer = g.local_reference(), g.integer_parameter(0, 10)
    for parameter in (reference, integer | reference, integer | ['a' | reference]):
        with pytest.raises(AssertionError, match='reference in the shared parameter'):
            g.make_shared_parameter(parameter)
    g.make_shared_parameter(integer | ['a' | g.float_parameter(0, 1)])


def test_strings_in_a_macro_are_fixed_parameters() -> None:
    macro = g.macro('mov {dst}, {src}', dst='eax', src=g.integer_parameter(5, 6) | 'ebx')
    lines = Counter(line for i in individuals(g.sequence([macro])) for line in body(i))
    assert set(lines) == {'mov eax, 5', 'mov eax, ebx'}
    assert issubclass(g.as_parameter('eax'), ParameterChoiceABC)
    assert g.as_parameter('eax') is g.as_parameter('eax')


def test_only_an_alternative_of_strings_is_a_doubt(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(messaging, 'test_mode', False)

    def hints(factory: object, elements: list) -> list[str]:
        """The friendly warnings about strings."""
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            factory(elements)
        return [str(w.message) for w in caught if 'choice_parameter' in str(w.message)]

    if __debug__:
        (hint,) = hints(g.alternative, ['wa', 'wb'])
        assert "choice_parameter(['wa', 'wb'])" in hint
    assert hints(g.alternative, ['wa', g.macro('wc')]) == []
    assert hints(g.alternative, ['wa', g.integer_parameter(0, 9)]) == []
    assert hints(g.bunch, ['wa', 'wb']) == []


# =[ MACROS ]=================================================================


def test_macro_alternative_is_one_node() -> None:
    top_frame = g.sequence([g.macro('add {v}', v=g.integer_parameter(0, 9)) | g.macro('nop')])
    drawn = individuals(top_frame, 400)
    assert all(len(i.genome) == 3 for i in drawn)  # node zero, the sequence, the macro
    forms = Counter(body(i)[0].split()[0] for i in drawn)
    assert set(forms) == {'add', 'nop'} and min(forms.values()) > 150
    assert all(len(i.parameters) == (body(i)[0] != 'nop') for i in drawn)


def test_nesting_changes_the_probabilities() -> None:
    a, b, c = g.macro('a'), g.macro('b'), g.macro('c')
    flat = Counter(body(i)[0] for i in individuals(g.sequence([a | b | c]), 900))
    nested = Counter(body(i)[0] for i in individuals(g.sequence([a | [b | c]]), 900))
    assert all(240 < flat[x] < 360 for x in 'abc')
    assert 390 < nested['a'] < 510 and all(165 < nested[x] < 285 for x in 'bc')


def test_a_bunch_of_macro_alternatives_is_a_macro_bunch() -> None:
    assert issubclass(g.bunch([g.macro('ba') | 'bb', 'bc'], size=(1, 5)), MacroBunch)


def test_extra_parameters_of_the_form_win() -> None:
    form = g.macro('{_x} {_y}', _x=1)
    top_frame = g.sequence([g.alternative([form], _x=2, _y=3)])
    assert body(individuals(top_frame, 1)[0]) == ['1 3']


def test_checks_of_the_form_are_run() -> None:
    form = g.macro('checked {v}', v=g.integer_parameter(0, 10))
    (individual,) = individuals(g.sequence([g.alternative([form])]), 1)
    assert individual.valid
    form.add_node_check(lambda _: False)
    assert not individual.valid


def test_max_instances() -> None:
    alternative = g.alternative(['ia', g.macro('ib')], max_instances=2)
    top_frame = g.sequence([g.bunch([alternative, 'ic'], size=(4, 6))])
    assert all(sum(line != 'ic' for line in body(i)) <= 2 for i in individuals(top_frame, 50))


def test_references_to_a_form_and_to_the_alternative() -> None:
    left, right = g.macro('left', _label='{_node}: '), g.macro('right', _label='{_node}: ')
    either = g.alternative([left, right], name='alternatives_either')
    pool = g.bunch([either], size=8)
    to_left = g.macro('to {t}', t=g.global_reference(left, creative_zeal=0))
    to_any = g.macro('any {t}', t=g.global_reference('alternatives_either', creative_zeal=0))
    seen = set()
    for individual in individuals(g.sequence([pool, to_left, to_any]), 60):
        G = individual.genome
        nodes = set(select_nodes(G, element=left))
        assert nodes == {n for n in select_nodes(G, element=either) if G.nodes[n]['_selement'].text == 'left'}
        for n in G:
            for p in G.nodes[n].values():
                if isinstance(p, byron.C.ParameterGlobalReferenceABC):
                    target = G.nodes[p.value]['_selement']
                    assert isinstance(target, either)
                    if G.nodes[n]['_selement'].text == 'to {t}':
                        assert type(target.form) is left
                    else:
                        seen.add(target.text)
    assert seen == {'left', 'right'}


def test_names_of_macro_alternatives_are_macros() -> None:
    form = g.macro('named form')
    form.baptize('alternatives_form')
    alternative = g.alternative([form, 'other'], name='alternatives_named')
    assert _macro_target('alternatives_named') is alternative
    assert _macro_target('alternatives_form') is form
    with pytest.raises(byron.user_messages.ByronError):
        g.alternative(['ea', form], name='alternatives_named')


def test_frame_parameter_of_a_macro_alternative() -> None:
    either = g.macro('{v}', v=g.integer_parameter(0, 10)) | 'x'
    top_frame = g.sequence([g.macro('y = {e}', e=g.frame_parameter(either))])
    texts = {body(i)[0] for i in individuals(top_frame)}
    assert texts == {'y = x'} | {f'y = {n}' for n in range(10)}


# =[ PARAMETERS ]=============================================================


def test_first_form_is_uniform() -> None:
    parameter = g.integer_parameter(0, 10) | g.float_parameter(0, 1) | 'eax'
    byron.rrandom.seed(42)
    forms = Counter()
    for _ in range(900):
        instance = parameter()
        assert instance.value is None
        instance.mutate(1)
        assert instance.is_correct(instance.value) and instance.run_paranoia_checks()
        forms[type(instance.form)] += 1
    assert len(forms) == 3 and all(240 < n < 360 for n in forms.values())


def test_mutate_changes_form_or_value() -> None:
    parameter = g.integer_parameter(0, 1000) | g.integer_parameter(5000, 6000)
    byron.rrandom.seed(42)
    instance = parameter()
    instance.mutate(1)
    changed = 0
    for _ in range(1000):
        form, value = instance.form, instance.value
        instance.mutate(0.2)
        assert instance.value != value
        if instance.form is form:
            assert abs(instance.value - value) < 50  # a creep, never a new draw
        else:
            assert type(instance.form) is not type(form)
            changed += 1
    assert 60 < changed < 140  # 0.2 (a draw) times 1/2 (the other form)
    form, value = instance.form, instance.value
    fixed = g.alternative([g.integer_parameter(0, 1000)])()
    fixed.mutate(1)
    assert isinstance(fixed.form, ParameterIntegerABC)
    instance.mutate(0)
    assert instance.form is form


def test_nested_parameter_alternatives() -> None:
    inner = g.integer_parameter(0, 1) | g.integer_parameter(1, 2)
    outer = g.integer_parameter(2, 3) | [inner]
    byron.rrandom.seed(42)
    values = Counter()
    for _ in range(800):
        instance = outer()
        instance.mutate(1)
        values[instance.value] += 1
        assert len(instance.levels) == (1 if instance.value == 2 else 2)
    assert 340 < values[2] < 460 and all(140 < values[v] < 260 for v in (0, 1))


def test_shared_parameter_alternative() -> None:
    shared = g.make_shared_parameter(g.float_parameter(0, 1) | g.array_parameter('01', 6))
    top_frame = g.sequence([g.macro('a {v}', v=shared), g.macro('b {v}', v=shared)])
    for individual in individuals(top_frame, 20):
        for _ in range(10):
            offspring = parameter_mutation_shared(individual, strength=0.5)
            individual = offspring[0] if offspring else individual
            first, second = (line.split()[1] for line in body(individual))
            assert first == second


@pytest.mark.parametrize('kind', ['float', 'array', 'alternative'])
def test_copies_keep_the_whole_shared_value(kind: str) -> None:
    """A copy in another genome kept only the value of a shared parameter."""
    floats, bits = g.float_parameter(0, 1), g.array_parameter('01', 6)
    parameter = {'float': floats, 'array': bits, 'alternative': floats | bits}[kind]
    top_frame = g.sequence([g.macro('s {v}', v=g.make_shared_parameter(parameter))])
    for original in individuals(top_frame, 10):
        for p in original.parameters:
            p.mutate(0.5)
        receiver = Individual(top_frame)
        _copy_subtrees(original.genome, [next(v for _, v in original.genome.edges(0))], receiver.genome)
        (old,), (new,) = original.parameters, receiver.parameters
        assert new.to_json() == old.to_json()
        new.mutate(0.5)  # it needs the symbols of an array


# =[ INDIVIDUALS ]============================================================


def test_json_round_trip() -> None:
    integer = g.integer_parameter(0, 100)
    macro = g.macro('x {v}', v=integer | [g.float_parameter(0, 1) | g.array_parameter('01', 5)])
    top_frame = g.sequence([g.bunch([macro | ['y' | g.macro('z {w}', w=integer)]], size=6)])
    for original in individuals(top_frame, 20):
        copy = Individual(top_frame)
        copy.from_json(json.loads(json.dumps(original.to_json())))
        assert body(copy) == body(original)
        assert copy.fingerprint == original.fingerprint
        assert copy.to_json() == original.to_json()


def test_fingerprint_and_clone_tell_the_form() -> None:
    top_frame = g.sequence([g.macro('one') | 'two'])
    by_text = {body(i)[0]: i for i in individuals(top_frame, 50)}
    one, two = by_text['one'], by_text['two']
    assert one.fingerprint != two.fingerprint
    assert one.clone.fingerprint == one.fingerprint and body(one.clone) == ['one']
