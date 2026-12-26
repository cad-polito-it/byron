###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a2 "Don Juan"         #
#        |_____|                    \|/                                    #
#################################### ' #####################################
# Copyright 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Counters are numbered by the dump, from the top of the text to the bottom."""

import re

import pytest

import byron
from byron.operators import mutations
from byron.operators.initializers import random_individual

TEXT = dict(_label='', _comment='#')


def _individual(top_frame):
    """Returns a random individual, retrying the failed attempts."""
    population = list()
    while not population:
        population = random_individual(top_frame)
    return population[0]


def _numbers(individual):
    """The numbers in the dump of an individual, header excluded."""
    dump = individual.create_phenotype({'$dump_header': False})
    return [int(n) for n in re.findall(r'\d+', dump)]


def _basic():
    """A grammar of numbered lines."""
    line = byron.g.counter_parameter()
    macros = [byron.g.macro(f'{{n}} {name}', n=line, **TEXT) for name in ('FOO', 'BAR', 'BAZ')]
    return byron.g.sequence([byron.g.bunch(macros, size=(3, 10)), byron.g.macro('{n} END', n=line, **TEXT)])


def test_numbers_from_top_to_bottom():
    top = _basic()
    for _ in range(10):
        individual = _individual(top)
        numbers = _numbers(individual)
        assert numbers == list(range(1, len(numbers) + 1))
        assert _numbers(individual) == numbers


def test_as_text_gives_the_same_text_twice():
    top = _basic()
    assert byron.as_text(top) == byron.as_text(top)


def test_numbers_after_mutations_and_crossovers():
    top = _basic()
    parents = [_individual(top) for _ in range(10)]
    operators = [o for o in byron.status.get_operators() if o.num_parents in (1, 2)]
    offspring = list()
    for operator in operators:
        for first, second in zip(parents, parents[1:]):
            offspring += operator(*(first, second)[: operator.num_parents])
    assert offspring
    for individual in offspring:
        numbers = _numbers(individual)
        assert numbers == list(range(1, len(numbers) + 1))


def test_counters_are_not_mutated():
    top = _basic()
    with pytest.raises(byron.user_messages.ByronOperatorFailure):
        mutations._parameter_mutation(_individual(top))


def test_fingerprint_ignores_the_numbers():
    individual = _individual(_basic())
    before = individual.fingerprint
    individual.create_phenotype()
    assert individual._compute_fingerprint() == before  # not the cached one


def test_counter_in_an_alternative():
    counter = byron.g.counter_parameter()
    macro = byron.g.macro('{n}', n=counter | byron.g.choice_parameter(['x']), **TEXT)
    top = byron.g.sequence([byron.g.bunch(macro, size=20)])
    numbers = _numbers(_individual(top))
    assert numbers
    assert numbers == list(range(1, len(numbers) + 1))


def test_counter_in_a_frame_parameter():
    counter = byron.g.counter_parameter()
    term = byron.g.macro('{n}', n=counter, _text_after_macro='', _label='')
    expression = byron.g.sequence([term, term])
    macro = byron.g.macro('{n} {e} {m}', n=counter, e=byron.g.frame_parameter(expression), m=counter, **TEXT)
    dump = _individual(byron.g.sequence([macro, macro])).create_phenotype({'$dump_header': False})
    assert dump.split() == ['1', '23', '4', '5', '67', '8']


def test_saved_values_match_the_phenotype():
    top = _basic()
    population = byron.classes.population.Population(top, dict())
    population += [_individual(top) for _ in range(3)]
    for saved in population.to_json()['individuals']:
        values = sorted(p['value'] for n in saved['nodes'] for p in n.get('parameters', dict()).values())
        phenotype = saved['phenotype']
        assert values == list(range(1, len(values) + 1))
        assert all(f'\n{v} ' in phenotype for v in values)


def test_counter_numbered_at_mutation():
    uid = byron.g.counter_parameter(numbered_at_dump=False)
    top = byron.g.sequence([byron.g.bunch(byron.g.macro('{n}', n=uid, **TEXT), size=3)])
    first, second = _individual(top), _individual(top)
    assert _numbers(first) == _numbers(first)
    assert not set(_numbers(first)) & set(_numbers(second))
    mutated = mutations._parameter_mutation(first)[0]
    assert set(_numbers(mutated)) != set(_numbers(first))


def test_same_class_for_the_same_option():
    assert byron.g.counter_parameter() is byron.g.counter_parameter(numbered_at_dump=True)
    assert byron.g.counter_parameter() is not byron.g.counter_parameter(numbered_at_dump=False)
