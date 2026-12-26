# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import json
import math
import sys
from collections.abc import Callable, Iterable
from unittest.mock import MagicMock, patch

import pytest

import byron as byron
import byron.grammar.parameter as parameter
from byron.classes.parameter import ParameterArrayABC, ParameterFloatABC, ParameterFloatArrayABC, ParameterIntegerABC
from byron.user_messages import ByronError


class TestIntegerFactory:
    def test_initialization(self) -> None:
        IntParam = parameter._integer(0, 10)
        assert IntParam.MAX == 10
        assert IntParam.MIN == 0
        assert issubclass(IntParam, ParameterIntegerABC)

    def test_is_correct(self) -> None:
        p = parameter._integer(0, 10)()
        assert p.is_correct(5) is True  # correct
        assert p.is_correct(10) is False  # wrong range
        assert p.is_correct(5.5) is False  # wrong type

    @pytest.mark.paranoia
    def test_run_paranoia_checks_fail(self) -> None:
        p = parameter._integer(0, 10)()
        p._value = 15
        with pytest.raises(AssertionError, match=r"TypeError \(paranoia check\): not an int in range 0-10"):
            p.run_paranoia_checks()

    @patch('byron.grammar.parameter.rrandom')
    def test_full_strength_draws_uniformly(self, mock_rrandom: MagicMock) -> None:
        mock_rrandom.random_int.return_value = 7
        p = parameter._integer(0, 10)()
        p._value = 5
        p.mutate(strength=1.0)
        mock_rrandom.random_int.assert_called_once_with(0, 10)
        assert p.value == 7


class TestIntegerCreep:
    def test_strength_zero_moves_by_one(self) -> None:
        byron.rrandom.seed(42)
        p = parameter.integer_parameter(0, 100)()
        for _ in range(50):
            p._value = 50
            p.mutate(strength=0.0)
            assert abs(p.value - 50) == 1

    @patch('byron.grammar.parameter.rrandom')
    def test_pushes_while_draws_are_below_strength(self, mock_rrandom: MagicMock) -> None:
        mock_rrandom.boolean.return_value = True  # push +1
        mock_rrandom.random_float.side_effect = [0.1, 0.2, 0.9]  # two more pushes
        p = parameter.integer_parameter(0, 100)()
        p._value = 50
        p.mutate(strength=0.5)
        assert p.value == 53

    @pytest.mark.parametrize(('start', 'step'), [(0, 1), (9, -1)])
    def test_points_inward_at_the_bounds(self, start: int, step: int) -> None:
        byron.rrandom.seed(42)
        p = parameter.integer_parameter(0, 10)()
        for _ in range(50):
            p._value = start
            p.mutate(strength=0.3)
            assert (p.value - start) * step > 0

    def test_stays_in_range(self) -> None:
        byron.rrandom.seed(42)
        p = parameter.integer_parameter(0, 5)()
        p.mutate(1.0)
        for _ in range(500):
            p.mutate(strength=0.99)
            assert 0 <= p.value < 5

    def test_single_value_range_does_not_change(self) -> None:
        p = parameter._integer(3, 4)()
        p._value = 3
        p.mutate(strength=0.5)
        assert p.value == 3


class TestFloatParameterES:
    def test_sigma_is_a_class_constant(self) -> None:
        FloatParam = parameter.float_parameter(-1, 1, sigma=0.25)
        assert issubclass(FloatParam, ParameterFloatABC)
        assert FloatParam.SIGMA == 0.25
        assert parameter.float_parameter(-1, 1).SIGMA == 0.8
        assert FloatParam()._sigma == 0.25

    def test_full_strength_resets_sigma(self) -> None:
        byron.rrandom.seed(42)
        p = parameter.float_parameter(-1, 1)()
        p.mutate(1.0)
        p.mutate(0.9)
        assert p._sigma != 0.8
        p.mutate(1.0)
        assert p._sigma == 0.8

    def test_sigma_adapts_and_value_stays_in_range(self) -> None:
        byron.rrandom.seed(42)
        p = parameter.float_parameter(-1, 1)()
        p.mutate(1.0)
        sigmas = set()
        for _ in range(500):
            old = p.value
            p.mutate(strength=0.5)
            assert -1 <= p.value < 1
            assert p.value != old
            assert 0 < p._sigma <= 2
            sigmas.add(p._sigma)
        assert len(sigmas) > 400

    @patch('byron.grammar.parameter.rrandom')
    def test_lognormal_update_then_normal_step(self, mock_rrandom: MagicMock) -> None:
        mock_rrandom.normal.side_effect = [1.0, 0.3]  # N(0, 1), then the value
        p = parameter.float_parameter(-10, 10, sigma=0.5)()
        p._value = 0.0
        p.mutate(strength=0.5)
        assert p._sigma == pytest.approx(0.5 * math.exp(0.5))
        assert mock_rrandom.normal.call_args_list[1].args == (0.0, p._sigma)
        assert p.value == 0.3

    @patch('byron.grammar.parameter.rrandom')
    def test_out_of_range_steps_are_redrawn_then_clipped(self, mock_rrandom: MagicMock) -> None:
        mock_rrandom.normal.side_effect = [5.0, 0.5]
        assert parameter._normal_step(0.0, 1.0, -1.0, 1.0) == 0.5
        mock_rrandom.normal.side_effect = [5.0] * parameter._NORMAL_STEP_TRIES
        assert parameter._normal_step(0.0, 1.0, -1.0, 1.0) == math.nextafter(1.0, -1.0)

    def test_json_round_trip_keeps_sigma(self) -> None:
        byron.rrandom.seed(42)
        FloatParam = parameter.float_parameter(-1, 1)
        p = FloatParam()
        p.mutate(1.0)
        p.mutate(0.7)
        q = FloatParam()
        q.from_json(p.to_json())
        assert (q.value, q._sigma) == (p.value, p._sigma)

    def test_shared_json_round_trip_keeps_sigma(self) -> None:
        byron.rrandom.seed(42)
        Shared = byron.g.make_shared_parameter(parameter.float_parameter(-1, 1))
        p = Shared()
        p.mutate(1.0)
        p.mutate(0.7)
        data = p.to_json()
        assert data['sigma'] == p._value_holder.parameter._sigma != 0.8
        p.mutate(1.0)
        p.from_json(data)
        assert p.to_json() == data

    @pytest.mark.paranoia
    def test_sigma_must_be_positive(self) -> None:
        with pytest.raises(ByronError):
            parameter.float_parameter(0, 1, sigma=0)


class TestFloatArrayParameter:
    def test_initialization_constants(self) -> None:
        ArrayParam = parameter.float_array_parameter(-5, 5, 4)
        assert issubclass(ArrayParam, ParameterFloatArrayABC)
        assert not issubclass(ArrayParam, ParameterArrayABC)
        assert ArrayParam.RANGE == (-5.0, 5.0)
        assert ArrayParam.LENGTH == 4
        assert ArrayParam.SEP == ' '
        assert ArrayParam.SIGMA == 0.8
        assert ArrayParam is parameter.float_array_parameter(-5.0, 5.0, 4)

    def test_is_correct(self) -> None:
        p = parameter.float_array_parameter(0, 1, 3, sep=',')()
        assert p.is_correct('0.5,0.0,0.999') is True
        assert p.is_correct('0.5,0.0') is False  # wrong length
        assert p.is_correct('0.5,0.0,1.0') is False  # out of range
        assert p.is_correct('0.5,x,0.1') is False  # not a float
        assert p.is_correct([0.5, 0.0, 0.1]) is False  # not a string

    def test_mutation_moves_all_elements_with_one_sigma(self) -> None:
        byron.rrandom.seed(42)
        p = parameter.float_array_parameter(-5, 5, 6)()
        p.mutate(1.0)
        assert p._sigma == 0.8
        for _ in range(200):
            old = list(p._raw_value)
            p.mutate(strength=0.5)
            assert all(a != b for a, b in zip(old, p._raw_value, strict=True))
            assert all(-5 <= e < 5 for e in p._raw_value)
            assert p.value == ' '.join(str(e) for e in p._raw_value)
        assert p._sigma != 0.8
        p.mutate(1.0)
        assert p._sigma == 0.8

    def test_json_round_trip(self) -> None:
        byron.rrandom.seed(42)
        ArrayParam = parameter.float_array_parameter(-5, 5, 4)
        p = ArrayParam()
        p.mutate(1.0)
        p.mutate(0.5)
        q = ArrayParam()
        q.from_json(p.to_json())
        assert (q.value, q._raw_value, q._sigma) == (p.value, p._raw_value, p._sigma)

    @pytest.mark.paranoia
    def test_empty_separator_is_rejected(self) -> None:
        with pytest.raises(ByronError):
            parameter.float_array_parameter(0, 1, 3, sep='')


class TestIntegerParameter:
    def test_integer_parameter_valid(self) -> None:
        IntParam = parameter.integer_parameter(min_=0, max_=10)
        assert IntParam.MIN == 0
        assert IntParam.MAX == 10

    @patch('byron.grammar.parameter.syntax_warning_hint')  #
    @pytest.mark.paranoia
    def test_integer_parameter_warning_small_range(self, mock_warning: MagicMock) -> None:
        parameter.integer_parameter(min_=5, max_=6)
        mock_warning.assert_called_once()

    @pytest.mark.parametrize('max_', [2**8 - 1, 2**8 + 1])
    @patch('byron.grammar.parameter.syntax_warning_hint')
    @pytest.mark.paranoia
    def test_integer_parameter_warning_maximum(self, mock_warning: MagicMock, max_: int) -> None:
        """Known bug L29: the hint for `2**n + 1` values was off by one."""
        parameter.integer_parameter(min_=0, max_=max_)
        assert f"maximum value is {max_ - 1} " in mock_warning.call_args[0][0]


class TestFloatParameter:
    def test_float_parameter_valid(self) -> None:
        FloatParam = parameter.float_parameter(min_=0.0, max_=5.5)
        assert FloatParam.MIN == 0.0
        assert FloatParam.MAX == 5.5


class TestChoiceParameter:
    def test_choice_parameter_valid_and_sorted(self) -> None:
        ChoiceParam = parameter.choice_parameter(alternatives=[3, 1, 2])
        assert ChoiceParam.ALTERNATIVES == (1, 2, 3)

    @patch('byron.grammar.parameter.syntax_warning_hint')
    @pytest.mark.paranoia
    def test_choice_parameter_size_warning(self, mock_warning: MagicMock) -> None:
        large_list = list(range(1000))
        parameter.choice_parameter(alternatives=large_list)
        mock_warning.assert_called_once()
        assert isinstance(mock_warning.call_args[0][0], str)  # a friendly hint, not its wording


class TestChoiceParameterInstance:
    def test_is_correct(self) -> None:
        ChoiceParam = parameter.choice_parameter(alternatives=["apple", "banana", "cherry"])
        p = ChoiceParam()
        assert p.is_correct("apple") is True
        assert p.is_correct("orange") is False

    @patch('byron.grammar.parameter.rrandom')
    def test_mutate(self, mock_rrandom: MagicMock) -> None:
        ChoiceParam = parameter.choice_parameter(alternatives=[10, 20, 30])
        p = ChoiceParam()
        p._value = 10
        mock_rrandom.choice.return_value = 20

        p.mutate(strength=1.0)
        mock_rrandom.choice.assert_called_with((10, 20, 30))
        assert p.value == 20


class TestArrayParameterIterables:
    @pytest.mark.parametrize(
        'symbols, digits',
        [
            ((c for c in 'cab'), ('a', 'b', 'c')),
            (range(8, 12), ('8', '9', '10', '11')),
            (range(10, 0, -3), ('1', '4', '7', '10')),
            ([3, 1, 2], ('1', '2', '3')),
        ],
    )
    def test_symbols(self, symbols: Iterable, digits: tuple[str, ...]) -> None:
        assert parameter.array_parameter(symbols=symbols, length=2).DIGITS == digits

    def test_numbers_are_joined_by_a_space(self) -> None:
        p = parameter.array_parameter(symbols=(n * n for n in range(5)), length=4)()
        p.mutate()
        assert len(p.value.split(' ')) == 4
        assert p.is_correct('16 0 4 1')

    def test_length_of_a_range_is_checked(self) -> None:
        p = parameter.array_parameter(symbols=range(10), length=4)()
        assert p.is_correct('1 2 3 4')
        assert not p.is_correct('1 2')
        assert not p.is_correct('1 2 3 10')
        assert not p.is_correct('1 2 3 A')

    def test_name_of_many_symbols_is_abbreviated(self) -> None:
        assert str(parameter.array_parameter(symbols=range(1000), length=4)).count('…') == 1

    @pytest.mark.parametrize(
        ('symbols', 'name'),
        [
            ('10-', 'Array[-01ｘ3]'),
            (['foo', 'bar', 'x'], 'Array[bar┊foo┊xｘ3]'),
            ([10, 9], 'Array[9┊10ｘ3]'),
            ('ABCDE', 'Array[ABCDEｘ3]'),
            ('ABCDEF', 'Array[A…Fｘ3]'),
            (range(11), 'Array[0┊…┊10ｘ3]'),
        ],
    )
    def test_name(self, symbols: Iterable, name: str) -> None:
        assert str(parameter.array_parameter(symbols=symbols, length=3)) == name

    def test_old_checkpoint_with_integers(self) -> None:
        p = parameter.array_parameter(symbols=range(10), length=3)()
        p.from_json({'value': '1 2 3', 'raw': [1, 2, 3]})
        p.mutate(strength=0.5)
        assert p.is_correct(p.value)


class TestArrayParameterStr:
    def test_initialization_constants(self) -> None:
        ArrayParam = parameter._array_parameter_str(symbols=('A', 'B', 'C'), length=3, sep='-')
        assert ArrayParam.DIGITS == ('A', 'B', 'C')
        assert ArrayParam.LENGTH == 3

    def test_is_correct(self) -> None:
        ArrayParam = parameter._array_parameter_str(symbols=('A', 'B', 'C'), length=3, sep='')
        p = ArrayParam()

        assert p.is_correct('ABA') is True
        assert p.is_correct('AB') is False
        assert p.is_correct('ABCA') is False
        assert p.is_correct('AXC') is False

    @patch('byron.grammar.parameter.rrandom')
    def test_mutate_full_strength(self, mock_rrandom: MagicMock) -> None:
        ArrayParam = parameter._array_parameter_str(symbols=('A', 'B'), length=3, sep='-')
        p = ArrayParam()
        mock_rrandom.choice.side_effect = ['A', 'B', 'A']

        with patch.object(ArrayParam, 'is_correct', return_value=True):
            p.mutate(strength=1.0)

        assert p.value == "A-B-A"
        assert mock_rrandom.choice.call_count == 3

    @patch('byron.grammar.parameter.rrandom')
    def test_mutate_partial_strength(self, mock_rrandom: MagicMock) -> None:
        ArrayParam = parameter._array_parameter_str(symbols=('A', 'B'), length=3, sep='-')
        p = ArrayParam()
        p._raw_value = ['A', 'A', 'A']

        mock_rrandom.boolean.side_effect = [True, False, True]
        mock_rrandom.choice.side_effect = ['B', 'B']

        with patch.object(ArrayParam, 'is_correct', return_value=True):
            p.mutate(strength=0.5)

        assert p._raw_value == ['B', 'A', 'B']
        assert p.value == "B-A-B"


class TestArrayParameterRouter:
    def test_array_parameter_with_range(self) -> None:
        ArrayParam = parameter.array_parameter(symbols=range(0, 5), length=4)

        assert ArrayParam.DIGITS == ('0', '1', '2', '3', '4')
        assert ArrayParam.LENGTH == 4
        assert ArrayParam.SEP == ' '

    def test_array_parameter_with_strings(self) -> None:
        ArrayParam = parameter.array_parameter(symbols=['B', 'A'], length=2)

        assert hasattr(ArrayParam, 'DIGITS')
        assert ArrayParam.DIGITS == ('A', 'B')
        assert ArrayParam.LENGTH == 2

    @pytest.mark.parametrize('sep', ['', ' ', 'a'])
    def test_array_parameter_with_word_symbols(self, sep: str) -> None:
        ArrayParam = parameter.array_parameter(symbols=['a', 'aa', 'mov'], length=5, sep=sep)
        p = ArrayParam()
        for _ in range(20):
            p.mutate(strength=0.5 if p.value is not None else 1.0)
            assert p.is_correct(p.value)
        assert p.is_correct(sep.join(['aa', 'a', 'mov', 'aa', 'a']))
        assert not p.is_correct(sep.join(['mov'] * 4))
        assert not p.is_correct(sep.join(['mov'] * 6))
        assert not p.is_correct(sep.join(['mov'] * 4 + ['mo']))

    def test_array_parameter_custom_sep(self) -> None:
        ArrayParam = parameter.array_parameter(symbols=range(0, 5), length=4, sep='-')
        assert ArrayParam.SEP == '-'


class TestCounterParameter:
    def test_is_correct(self) -> None:
        CounterParam = parameter.counter_parameter()
        p = CounterParam()

        assert p.is_correct(100) is True
        assert p.is_correct("anything") is True

    def test_mutate_keeps_the_number(self) -> None:
        p = parameter.counter_parameter()()

        p.mutate()
        number = p.value
        p.mutate()
        assert p.value == number

    def test_mutate_increments(self) -> None:
        CounterParam = parameter.counter_parameter(numbered_at_dump=False)

        CounterParam.COUNTER = 0

        p1 = CounterParam()

        p1.mutate()
        assert p1.value == 1

        p1.mutate()
        assert p1.value == 2

        p2 = CounterParam()
        p2.mutate()
        assert p2.value == 3


def test_choice_parameter_tells_types_apart() -> None:
    """Equal alternatives of different types give different classes.

    The untyped cache returned the class of `[1, 2]` for `[1.0, 2.0]`, and
    the values were written as `1` instead of `1.0`.
    """
    assert byron.g.choice_parameter([1, 2]) is byron.g.choice_parameter([2, 1])
    assert byron.g.choice_parameter([1, 2]) is not byron.g.choice_parameter([1.0, 2.0])
    assert byron.g.choice_parameter([0, 1]) is not byron.g.choice_parameter([False, True])
    assert byron.g.choice_parameter([1.0, 2.0]).ALTERNATIVES == (1.0, 2.0)
    assert all(isinstance(a, float) for a in byron.g.choice_parameter([1.0, 2.0]).ALTERNATIVES)


@pytest.mark.parametrize('bits', [16, 32, 64])
def test_ieee_float_stays_finite_and_representable(bits: int) -> None:
    FloatParam = parameter.ieee_float_parameter(bits)
    p = FloatParam()
    for end in (FloatParam.MIN, FloatParam.MAX, 0.0, -0.0):
        p.value = end
        for _ in range(200):
            p.mutate(0.99)
            assert math.isfinite(p.value) and FloatParam().is_correct(p.value)
        p.mutate(1)
        assert -1 <= p.value < 1


def test_ieee_float_small_mutations_step_over_values() -> None:
    p = parameter.ieee_float_parameter(32, initial_value=1e30)()
    p.mutate(1)
    p.mutate(1e-6)
    assert p.value != 1e30 and 1e29 < p.value < 1e31


@pytest.mark.parametrize('bits', [8, 128])
def test_ieee_float_rejects_bits(bits: int) -> None:
    with pytest.raises(AssertionError if __debug__ else KeyError):
        parameter.ieee_float_parameter(bits)


@pytest.mark.parametrize('factory', [parameter.float_parameter, parameter.ieee_float_parameter])
def test_float_initial_value(factory: Callable) -> None:
    args = (-10, 10) if factory is parameter.float_parameter else (64,)
    fixed, ranged = factory(*args, initial_value=3)(), factory(*args, initial_value=(2, 4))()
    for _ in range(100):
        fixed.mutate(1)
        ranged.mutate(1)
        assert fixed.value == 3.0 and 2 <= ranged.value < 4


def test_ieee_float_initial_value_is_rounded_and_told_apart() -> None:
    p = parameter.ieee_float_parameter(16, initial_value=0.1)()
    p.mutate(1)
    assert p.value == 0.0999755859375
    negative = parameter.ieee_float_parameter(16, initial_value=-0.0)
    assert negative is not parameter.ieee_float_parameter(16, initial_value=0.0)
    q = parameter.ieee_float_parameter(16, initial_value=(-1, 0))()
    for _ in range(100):
        q.mutate(1)
        assert -1 <= q.value < 0


@pytest.mark.skipif(not __debug__, reason="paranoia checks are off")
@pytest.mark.parametrize('initial', [math.inf, math.nan, 10, (2, 2), (0, 11)])
def test_float_initial_value_out_of_range(initial: float | tuple) -> None:
    with pytest.raises(AssertionError):
        parameter.float_parameter(-10, 10, initial_value=initial)


@pytest.mark.parametrize('value', [-0.0, sys.float_info.max, -sys.float_info.max, 5e-324])
def test_ieee_float_json_round_trip(value: float) -> None:
    p, q = (parameter.ieee_float_parameter(64)() for _ in range(2))
    p.mutate(1)
    p.value = value
    q.from_json(json.loads(json.dumps(p.to_json())))
    assert repr(q.value) == repr(value)
