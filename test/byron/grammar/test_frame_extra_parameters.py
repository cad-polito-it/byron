# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests of the keyword arguments starting with `_`, which are extra
parameters of the frames as they are of the macros."""

from collections.abc import Callable

import pytest

import byron
from byron.operators.initializers import generate_individual


def factories() -> list:
    """Returns a function per frame factory, taking keyword arguments."""
    return [
        lambda **kw: byron.g.sequence(['xp_s'], **kw),
        lambda **kw: byron.g.alternative(['xp_a', byron.g.sequence(['xp_b'])], **kw),
        lambda **kw: byron.g.bunch(['xp_c'], size=2, **kw),
        lambda **kw: byron.g.bnf([['xp_d'], ['xp_e', byron.g.SELF]], **kw),
    ]


@pytest.mark.parametrize('factory', factories(), ids=['sequence', 'alternative', 'bunch', 'bnf'])
def test_a_keyword_is_an_extra_parameter(factory: Callable[..., object]) -> None:
    assert factory(_foo=1).EXTRA_PARAMETERS == {'_foo': 1}
    assert factory(extra_parameters={'_a': 1}, _b=2).EXTRA_PARAMETERS == {'_a': 1, '_b': 2}
    # the dictionary of the caller is copied, not changed
    extra = {'_a': 1}
    factory(extra_parameters=extra, _b=2)
    assert extra == {'_a': 1}


@pytest.mark.paranoia
@pytest.mark.parametrize('factory', factories(), ids=['sequence', 'alternative', 'bunch', 'bnf'])
def test_an_unexpected_keyword_is_rejected(factory: Callable[..., object]) -> None:
    with pytest.raises(AssertionError, match="unexpected keyword argument 'nme'"):
        factory(nme='typo')


@pytest.mark.paranoia
@pytest.mark.parametrize('factory', factories(), ids=['sequence', 'alternative', 'bunch', 'bnf'])
def test_an_extra_parameter_given_twice_is_rejected(factory: Callable[..., object]) -> None:
    with pytest.raises(AssertionError, match="extra parameter '_a' given twice"):
        factory(extra_parameters={'_a': 1}, _a=2)


def test_legal_keywords_are_still_accepted() -> None:
    frame = byron.g.bunch(['xp_f'], size=(1, 3), name='xp_named', max_instances=2, separator=None, _foo=1)
    assert frame.EXTRA_PARAMETERS == {'_foo': 1}
    assert frame.MAX_INSTANCES == 2


def test_a_keyword_changes_the_dump() -> None:
    top_frame = byron.g.sequence(['xp_g', 'xp_h'], _text_after_macro=' ')
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    assert 'xp_g xp_h ' in individual.create_phenotype()


def test_a_keyword_orders_the_frames() -> None:
    first = byron.g.sequence(['xp_first'], _order=1)
    second = byron.g.sequence(['xp_second'], _order=2)
    top_frame = byron.g.sequence([second, first])
    byron.rrandom.seed(42)
    lines = [
        line
        for line in generate_individual(top_frame=top_frame).create_phenotype().splitlines()
        if line.startswith('xp_')
    ]
    assert lines == ['xp_first', 'xp_second']
