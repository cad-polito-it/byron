# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

# v1.1 / December 2026 / Claude Code (CC)

import warnings
from collections.abc import Callable

import pytest

import byron as byron
from byron.operators.initializers import generate_individual
from byron.user_messages import ByronError, messaging

type Strip = bool | str | Callable[[str], str] | None


def make_formula(strip: Strip = True, **kwargs: object) -> type:
    """An expression without parentheses, one macro per symbol."""
    leaf = byron.g.macro('{v}', v=byron.g.choice_parameter('xyz'))
    op = byron.g.macro('{o}', o=byron.g.choice_parameter('+-*'))
    return byron.g.bnf([[leaf], [leaf, op, byron.g.SELF]], strip=strip, **kwargs)


def write(element: type, seed: int) -> str:
    """The text of a random individual, without the header."""
    byron.rrandom.seed(seed)
    return generate_individual(top_frame=element).create_phenotype({'$dump_header': False})


def test_bnf() -> None:
    production = [[byron.g.SELF]]
    name = "test_bnf"
    frame = byron.g.bnf(production, name)
    assert str(frame) == 'Frame❰test_bnf❱'
    assert byron.tools.names.base_name(str(frame)) == name


@pytest.mark.parametrize('kind', ['sequence', 'alternative', 'bunch', 'bnf'])
def test_a_frame_name_cannot_be_defined_again(kind: str) -> None:
    """A second frame with the same name raises, also under -O (M20)."""
    macro = byron.g.macro('x')
    make = {
        'sequence': lambda: byron.g.sequence([macro], name=f'm20_{kind}'),
        'alternative': lambda: byron.g.alternative([macro], name=f'm20_{kind}'),
        'bunch': lambda: byron.g.bunch([macro], name=f'm20_{kind}'),
        'bnf': lambda: byron.g.bnf([[macro]], name=f'm20_{kind}'),
    }[kind]
    make()
    with pytest.raises(ByronError, match='already defined'):
        make()


# =[ STRIP ]==================================================================


@pytest.mark.parametrize('place', ['top', 'sequence', 'parameter'])
@pytest.mark.parametrize('strip', [True, ' ', '', str.upper, None, False])
def test_strip_processes_the_tokens(strip: Strip, place: str) -> None:
    """The text is the one of the plain rule, joined as `strip` tells."""
    wrap = {
        'top': lambda e: e,
        'sequence': lambda e: byron.g.sequence(['begin', e, 'end']),
        'parameter': lambda e: byron.g.macro('begin {e}end', e=byron.g.frame_parameter(e, strip=None)),
    }[place]
    longest = 0
    for seed in range(10):
        tokens = write(make_formula(None), seed).split()
        longest = max(longest, len(tokens))
        lines = ''.join(f'{t}\n' for t in tokens)
        if callable(strip):
            expected = lines.upper()
        elif strip in (None, False):
            expected = lines
        else:
            expected = ('' if strip == '' else ' ').join(tokens) + '\n'
        # the draws of the wrappers come first or not at all
        text = write(wrap(make_formula(strip)), seed)
        if place == 'sequence':
            expected = f'begin\n{expected}end\n'
        elif place == 'parameter':
            expected = f'begin {expected}end\n'
        assert text == expected
    assert longest > 3


def test_strip_sympy_simplifies_the_outermost_rule() -> None:
    """The nested instances are not simplified on their own."""
    sympy = pytest.importorskip('sympy')
    for seed in range(20):
        plain = write(make_formula(''), seed).strip()
        text = write(byron.g.sequence([make_formula('sympy')]), seed)
        assert text == f'{sympy.parse_expr(plain)}\n'


def test_strip_sympy_in_a_stripped_rule() -> None:
    """A rule strips itself in another one, which is on a single line."""
    pytest.importorskip('sympy')
    twice = byron.g.bnf([['x', '+', 'x']], strip='sympy')
    assert write(byron.g.bnf([['print', twice, ';', 'stop']]), 42) == 'print 2*x ; stop\n'
    # under 'sympy', the strip of the inner rule is ignored
    inner = byron.g.bnf([['z', '+', 'y']], strip='sympy')
    assert write(byron.g.bnf([['x', '*', inner]], strip='sympy'), 42) == 'x*z + y\n'


def test_strip_sympy_does_not_merge_the_tokens() -> None:
    """Adjacent names and digits are not one name or one number."""
    pytest.importorskip('sympy')
    for first, second in ['xy', '12']:
        with pytest.warns(UserWarning, match='SymPy can'):
            assert write(byron.g.bnf([[first, second]], strip='sympy'), 42) == f'{first} {second}\n'
    glued = byron.g.macro('1', _text_after_macro='')
    assert write(byron.g.bnf([[glued, '2', '+', '1']], strip='sympy'), 42) == '13\n'


def test_strip_with_nothing_wins_over_a_space() -> None:
    """`''` joins with nothing the inner rules that would use a space too."""
    term = byron.g.bnf([['a', 'b']])
    assert write(byron.g.bnf([[term, 'c']], strip=''), 42) == 'abc\n'
    assert write(byron.g.macro('[{e}]', e=byron.g.frame_parameter(term, strip='')), 42) == '[ab]\n'
    assert write(byron.g.bnf([[term, 'c']]), 42) == 'a b c\n'


def test_glued_tokens_stay_glued() -> None:
    assert write(byron.g.sequence([make_formula(_text_after_macro=''), 'end']), 5) == (
        ''.join(write(make_formula(None), 5).split()) + 'end\n'
    )


def test_the_label_of_a_macro_stays_in_the_stripped_line() -> None:
    """A global reference targets the first macro of the rule, not the rule."""
    rule = byron.g.bnf([['a', 'b']])
    call = byron.g.macro('call {r}', r=byron.g.global_reference(rule, creative_zeal=1, first_macro=True))
    lines = write(byron.g.sequence([call]), 42).splitlines()
    assert lines[1:] == [f'{lines[0].removeprefix("call ")}: a b']


@pytest.mark.paranoia
def test_an_invalid_strip_is_rejected() -> None:
    with pytest.raises(AssertionError, match='invalid strip'):
        byron.g.bnf([['x']], strip=42)


def test_an_unknown_strip_warns() -> None:
    with pytest.warns(UserWarning, match="unknown strip 'strip'"):
        assert byron.g.bnf([['x']], strip='strip').STRIP is None


@pytest.mark.paranoia
def test_spacing_and_strip_are_a_doubt(monkeypatch: pytest.MonkeyPatch) -> None:
    """A `_text_*` parameter with `strip` gives a friendly warning."""
    monkeypatch.setattr(messaging, 'test_mode', False)

    def hints(**kwargs: object) -> list[str]:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            byron.g.bnf([['x'], ['-', byron.g.SELF]], **kwargs)
        return [str(w.message) for w in caught if 'also stripped' in str(w.message)]

    (hint,) = hints(_text_after_macro='')
    assert '_text_after_macro' in hint and 'strip=True' in hint
    (hint,) = hints(extra_parameters={'_text_before_node': '>'}, strip='')
    assert '_text_before_node' in hint
    assert hints(_text_after_macro='', strip=None) == hints(_text_after_macro='', strip=False) == []
    assert hints() == hints(_label='') == []
