###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a2 "Don Juan"         #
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
# v1 / August 2023 / Squillero (GX)
# v1.1 / December 2026 / Claude Code (CC)

__all__ = [
    'array_parameter',
    'choice_parameter',
    'counter_parameter',
    'float_array_parameter',
    'float_parameter',
    'integer_parameter',
]

import math
from collections.abc import Collection, Hashable
from functools import cache, lru_cache
from numbers import Number
from typing import Any, SupportsInt

from byron.classes.jsonable import SerializationError
from byron.classes.parameter import *
from byron.global_symbols import PARANOIA_TYPE_ERROR, PARANOIA_VALUE_ERROR
from byron.randy import rrandom
from byron.user_messages import *

# the smallest standard deviation of a float mutation, as a fraction of the
# width of the range, and the draws of a normal step before clipping
_SIGMA_MIN_FRACTION = 1e-12
_NORMAL_STEP_TRIES = 10


# NOTE[CC]: `_numeric` was split in `_integer` and `_float`: integers creep,
# floats mutate as in an evolution strategy (22-dec-2026)
@cache
def _integer(min_: int, max_: int) -> type[ParameterIntegerABC]:
    class T(ParameterIntegerABC):
        """An integer parameter in a half-open range [MIN, MAX)."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        TYPE = int
        MIN = min_
        MAX = max_

        def __init__(self) -> None:
            super().__init__()

        def run_paranoia_checks(self) -> bool:
            assert self.is_correct(self.value), f"{PARANOIA_TYPE_ERROR}: not an int in range {min_}-{max_}"
            return super().run_paranoia_checks()

        def is_correct(self, obj: Any) -> bool:
            return isinstance(obj, int) and min_ <= obj < max_

        def mutate(self, strength: float = 1.0) -> None:
            if strength == 1.0 or self._value is None:
                self.value = rrandom.random_int(min_, max_)
                return
            # NOTE[CC]: creep mutation, a push of ±1, repeated while a draw
            # is below the strength; at a bound, the push points inward, and
            # the creep stops at the bound (22-dec-2026)
            can_go_up, can_go_down = self._value + 1 < max_, self._value - 1 >= min_
            if not (can_go_up or can_go_down):
                return  # a range of a single value: nothing to change
            if can_go_up and can_go_down:
                push = 1 if rrandom.boolean() else -1
            else:
                push = 1 if can_go_up else -1
            value = self._value + push
            while min_ <= value + push < max_ and rrandom.random_float() < strength:
                value += push
            self.value = value

    if min_ == 0 and any(max_ == 2**n for n in range(4, 128 + 1)):
        p = next(n for n in range(4, 128 + 1) if max_ == 2**n)
        T._patch_info(name=f'Int[{p}bit]')
    else:
        T._patch_info(name=f'Int[{min_}..{max_ - 1}]')
    return T


@cache
def _float(min_: float, max_: float, sigma: float) -> type[ParameterFloatABC]:
    class T(ParameterFloatABC):
        """A float parameter in a half-open range [MIN, MAX)."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        TYPE = float
        MIN = min_
        MAX = max_
        SIGMA = sigma

        def __init__(self) -> None:
            super().__init__()
            self._sigma = sigma

        def run_paranoia_checks(self) -> bool:
            assert self.is_correct(self.value), f"{PARANOIA_TYPE_ERROR}: not a float in range {min_}-{max_}"
            assert self._sigma > 0, f"{PARANOIA_VALUE_ERROR}: invalid sigma {self._sigma}: expected a value > 0"
            return super().run_paranoia_checks()

        def is_correct(self, obj: Any) -> bool:
            return isinstance(obj, float) and min_ <= obj < max_

        def mutate(self, strength: float = 1.0) -> None:
            if strength == 1.0 or self._value is None:
                self._sigma = sigma
                self.value = rrandom.random_float(min_, max_)
            else:
                # NOTE[CC]: ES-like mutation, first sigma adapts itself, then
                # the value takes a normal step of that sigma (22-dec-2026)
                self._sigma = _adapt_sigma(self._sigma, strength, max_ - min_)
                self.value = _normal_step(self._value, self._sigma, min_, max_)

    T._patch_info(name=f'Float[{min_}–{max_})')
    return T


def _adapt_sigma(sigma: float, strength: float, width: float) -> float:
    """Changes a standard deviation by a log-normal factor.

    The new value is `sigma · exp(strength · N(0, 1))`, the self-adaptation
    of an evolution strategy with the strength as learning rate, clamped to
    `[width · _SIGMA_MIN_FRACTION, width]`: sigma can neither vanish nor
    exceed the width of the range.

    Parameters
    ----------
    sigma : float
        The current standard deviation.
    strength : float
        The learning rate, in [0, 1).
    width : float
        The width of the range of the values.

    Returns
    -------
    float
        The new standard deviation.
    """
    new_sigma = sigma * math.exp(strength * rrandom.normal())
    return min(width, max(width * _SIGMA_MIN_FRACTION, new_sigma))


def _normal_step(loc: float, sigma: float, min_: float, max_: float) -> float:
    """Draws a value near `loc` from a normal distribution truncated to a range.

    Draws `N(loc, sigma)` until the value falls in `[min_, max_)`, at most
    `_NORMAL_STEP_TRIES` times; then clips the last draw to the range.

    Parameters
    ----------
    loc : float
        The current value, the mean of the distribution.
    sigma : float
        The standard deviation.
    min_ : float
        The lower bound, included.
    max_ : float
        The upper bound, excluded.

    Returns
    -------
    float
        The new value, in `[min_, max_)`.
    """
    value = loc
    for _ in range(_NORMAL_STEP_TRIES):
        value = rrandom.normal(loc, sigma)
        if min_ <= value < max_:
            return value
    return min(max(value, min_), math.nextafter(max_, min_))


def integer_parameter(min_: int, max_: int) -> type[ParameterABC]:
    r"""An Int parameter: an integer in the half-open range [min_, max_)."""

    def check_range() -> bool:
        if max_ - min_ == 1:
            syntax_warning_hint(
                f"Parameter ranges are half-open: the value can only be {min_:,}"
                + f" — did you mean '({min_}, {max_ + 1})'?",
                stacklevel_offset=1,
            )
        elif any(max_ - min_ + 1 == 10**n for n in range(1, 10)):
            syntax_warning_hint(
                f"Parameter ranges are half-open: the maximum value is {max_ - 1}"
                + f" (i.e., a range of {max_ - min_:,} possible values)",
                stacklevel_offset=1,
            )
        elif any(max_ - min_ == 2**n - 1 for n in range(6, 128 + 1)):
            p = next(n for n in range(128 + 1) if max_ - min_ == 2**n - 1)
            syntax_warning_hint(
                f"Parameter ranges are half-open: the maximum value is {max_ - 1:,}"
                + f" (i.e., a range of 2**{p}-1 possible values)",
                stacklevel_offset=1,
            )
        elif any(max_ - min_ == 2**n + 1 for n in range(6, 128 + 1)):
            p = next(n for n in range(128 + 1) if max_ - min_ == 2**n + 1)
            syntax_warning_hint(
                f"Parameter ranges are half-open: the maximum value is {max_:,}"
                + f" (i.e., a range of 2**{p}+1 possible values)",
                stacklevel_offset=1,
            )
        return True

    assert check_valid_type(min_, int)
    assert check_valid_type(max_, int)
    assert check_range()

    return _integer(int(min_), int(max_))


def float_parameter(min_: float, max_: float, *, sigma: float = 0.8) -> type[ParameterABC]:
    r"""A Float parameter: a float in the half-open range [min_, max_).

    It mutates as in an evolution strategy: each instance has its own
    standard deviation, `sigma` when the value is drawn, that adapts itself
    at each mutation (see `_adapt_sigma`).
    """
    assert check_valid_type(min_, Number)
    assert check_valid_type(max_, Number)
    assert check_valid_type(sigma, Number)
    assert check_value_range(sigma, min_=math.ulp(0.0))  # (i.e., sigma > 0)
    return _float(float(min_), float(max_), float(sigma))


# NOTE[CC]: fix, @cache gave the class of [1, 2] for [1.0, 2.0]: `types` is in
# the key, as `typed` does not look inside the tuple (17-dec-2026)
@lru_cache(maxsize=None, typed=True)
def _choice_parameter(alternatives: tuple[Hashable], types: tuple[type, ...]) -> type[ParameterChoiceABC]:
    class T(ParameterChoiceABC):  # NOTE[CC]: was ParameterABC (22-dec-2026)
        __slots__ = []  # Preventing the automatic creation of __dict__

        ALTERNATIVES: tuple[Hashable] = alternatives
        NUM_ALTERNATIVES: int = len(alternatives)

        def __init__(self) -> None:
            super().__init__()

        def to_json(self) -> dict:
            """The index of the value, as alternatives may be any hashable."""
            return {'index': None if self.value is None else alternatives.index(self.value)}

        def from_json(self, data: dict) -> None:
            try:
                self.value = None if data['index'] is None else alternatives[data['index']]
            except (KeyError, IndexError, TypeError) as problem:
                raise SerializationError(f"{T!r}: invalid index: {problem}") from problem

        def is_correct(self, obj: Any) -> bool:
            return obj in alternatives

        def run_paranoia_checks(self) -> bool:
            assert self.is_correct(self.value), (
                f"{PARANOIA_VALUE_ERROR}: {self.value} not in alternative list: {alternatives}"
            )
            return super().run_paranoia_checks()

        def mutate(self, strength: float = 1.0) -> None:
            if strength == 1.0:
                self.value = rrandom.choice(alternatives)
            else:
                self.value = rrandom.choice(alternatives, loc=alternatives.index(self._value), strength=strength)

    # NOTE[GX]: alternative symbol: – (not a minus!)
    T._patch_info(name='Choice[' + '┊'.join(str(a) for a in alternatives) + ']')
    return T


def choice_parameter(alternatives: Collection[Hashable]) -> type[ParameterChoiceABC]:
    r"""A Choice parameter: an element from a fixed list of alternatives."""

    def check_size() -> bool:
        if len(alternatives) > 999:
            syntax_warning_hint(
                "Choice parameters with many alternatives impair performances"
                + f" — why not using an integer parameter [0-{len(alternatives):})?",
                stacklevel_offset=1,
            )
        return True

    assert check_valid_type(alternatives, Collection)
    # NOTE[CC]: fix L11, the first alternative was read by indexing, which
    # fails for a set; a tuple keeps the items of any collection (18-dec-2026)
    alternatives = tuple(alternatives)
    assert check_valid_length(alternatives, 1)
    assert all(check_valid_type(e, Hashable) for e in alternatives)
    assert check_no_duplicates(alternatives)
    assert all(check_valid_type(e, type(alternatives[0])) for e in alternatives)
    assert check_size()

    try:
        alternatives_sorted = sorted(alternatives)
    except TypeError:
        # Yeuch, can't sort it directly
        alternatives_sorted = sorted(alternatives, key=lambda e: str(e))

    return _choice_parameter(tuple(alternatives_sorted), tuple(type(a) for a in alternatives_sorted))


@cache
def _array_parameter_str(symbols: tuple[str], length: int, sep: str) -> type[ParameterABC]:
    class T(ParameterArrayABC):
        __slots__ = []  # Preventing the automatic creation of __dict__

        DIGITS = tuple(symbols)
        LENGTH = length
        SEP = sep

        def __init__(self) -> None:
            super().__init__()
            self._raw_value = None

        def is_correct(self, obj: Any) -> bool:
            # NOTE[CC]: fix M5, the separators made it always false
            # (17-dec-2026)
            items = obj.split(sep) if sep else obj
            if len(items) != length:
                return False
            return all(e in set(symbols) for e in items)

        def run_paranoia_checks(self) -> bool:
            # TODO: improve message
            assert self.is_correct(self.value), f"{PARANOIA_VALUE_ERROR}: {self.value} not a valid array"
            return super().run_paranoia_checks()

        def mutate(self, strength: float = 1.0) -> None:
            if strength == 1:
                self._raw_value = [rrandom.choice(symbols) for _ in range(length)]
            else:
                self._raw_value = [
                    rrandom.choice(symbols) if rrandom.boolean(strength) else old for old in self._raw_value
                ]
            self.value = sep.join(self._raw_value)

    T._patch_info(name="Array[" + "".join(str(a) for a in symbols) + f"ｘ{length}]")
    return T


@cache
def _array_parameter_range(min_: int, max_: int, length: int, sep: str) -> type[ParameterABC]:
    class T(ParameterArrayABC):
        __slots__ = []  # Preventing the automatic creation of __dict__

        RANGE = (min_, max_)
        LENGTH = length
        SEP = sep

        def __init__(self) -> None:
            super().__init__()
            self._raw_value = None

        def is_correct(self, obj: Any) -> bool:
            return all(min_ <= int(e) < max_ for e in obj.split(sep))

        def run_paranoia_checks(self) -> bool:
            # TODO: improve message
            assert self.is_correct(self.value), f"{PARANOIA_VALUE_ERROR}: {self.value} not a valid array"
            return super().run_paranoia_checks()

        def mutate(self, strength: float = 1.0) -> None:
            if strength == 1:
                self._raw_value = [rrandom.random_int(min_, max_) for _ in range(length)]
            else:
                self._raw_value = [
                    rrandom.random_int(min_, max_) if rrandom.boolean(strength) else old for old in self._raw_value
                ]
                self.value = sep.join(str(_) for _ in self._raw_value)
            self.value = sep.join(str(_) for _ in self._raw_value)

    T._patch_info(name=f"Array[range({min_}, {max_})]ｘ{length}]")
    return T


def array_parameter(
    symbols: Collection[str] | range, length: SupportsInt, sep: str | None = None
) -> type[ParameterABC]:
    r"""An Array parameter: a fixed-length array of symbols."""

    assert check_valid_type(length, SupportsInt)
    assert check_value_range(int(length), 1)
    if isinstance(symbols, range):
        assert check_value_range(symbols.stop - symbols.start, min_=1)
        if sep is None:
            sep = ' '
        return _array_parameter_range(symbols.start, symbols.stop, int(length), sep=sep)
    else:
        assert check_valid_type(symbols, Collection)
        assert check_valid_length(symbols, 1)
        assert all(check_valid_type(d, str) for d in symbols)
        assert check_no_duplicates(symbols)
        assert all(check_valid_length(d, 1, 2) for d in symbols)
        if sep is None:
            sep = ''
        return _array_parameter_str(tuple(sorted(symbols)), int(length), sep=sep)


@cache
def _float_array_parameter(
    min_: float, max_: float, length: int, sep: str, sigma: float
) -> type[ParameterFloatArrayABC]:
    class T(ParameterFloatArrayABC):
        __slots__ = []  # Preventing the automatic creation of __dict__

        RANGE = (min_, max_)
        LENGTH = length
        SEP = sep
        SIGMA = sigma

        def __init__(self) -> None:
            super().__init__()
            self._raw_value = None
            self._sigma = sigma

        def is_correct(self, obj: Any) -> bool:
            if not isinstance(obj, str):
                return False
            items = obj.split(sep)
            if len(items) != length:
                return False
            try:
                return all(min_ <= float(e) < max_ for e in items)
            except ValueError:
                return False

        def run_paranoia_checks(self) -> bool:
            assert self.is_correct(self.value), (
                f"{PARANOIA_VALUE_ERROR}: {self.value!r} not {length} floats in range {min_}-{max_}"
            )
            assert self._sigma > 0, f"{PARANOIA_VALUE_ERROR}: invalid sigma {self._sigma}: expected a value > 0"
            return super().run_paranoia_checks()

        def mutate(self, strength: float = 1.0) -> None:
            if strength == 1.0 or self._raw_value is None:
                self._sigma = sigma
                self._raw_value = [rrandom.random_float(min_, max_) for _ in range(length)]
            else:
                # NOTE[CC]: ES-like mutation, as `_float`, with one sigma for
                # all the elements, which all take a step (22-dec-2026)
                self._sigma = _adapt_sigma(self._sigma, strength, max_ - min_)
                self._raw_value = [_normal_step(e, self._sigma, min_, max_) for e in self._raw_value]
            self.value = sep.join(str(e) for e in self._raw_value)

    T._patch_info(name=f'FloatArray[{min_}–{max_})ｘ{length}]')
    return T


def float_array_parameter(
    min_: float, max_: float, length: SupportsInt, *, sep: str = ' ', sigma: float = 0.8
) -> type[ParameterFloatArrayABC]:
    r"""A FloatArray parameter: a fixed-length array of floats in [min_, max_).

    The value is the string of the floats, joined by `sep`. It mutates as a
    float parameter, with a single standard deviation for all the elements,
    `sigma` when the array is drawn (see `float_parameter`).
    """
    assert check_valid_type(min_, Number)
    assert check_valid_type(max_, Number)
    assert check_value_range(float(max_) - float(min_), min_=math.ulp(0.0))  # (i.e., min_ < max_)
    assert check_valid_type(length, SupportsInt)
    assert check_value_range(int(length), 1)
    assert check_valid_type(sep, str)
    assert check_valid_length(sep, 1)
    assert check_valid_type(sigma, Number)
    assert check_value_range(sigma, min_=math.ulp(0.0))  # (i.e., sigma > 0)
    return _float_array_parameter(float(min_), float(max_), int(length), sep, float(sigma))


@cache
def counter_parameter() -> type[ParameterABC]:
    r"""A simple counter, increments at each mutation"""

    class T(ParameterABC):
        __slots__ = []  # Preventing the automatic creation of __dict__
        COUNTER = 0

        def __init__(self) -> None:
            super().__init__()

        def is_correct(self, obj: Any) -> bool:
            return True

        def mutate(self, strength: float = 1.0) -> None:
            T.COUNTER += 1
            self.value = T.COUNTER

    T._patch_info(name='Counter[]')
    return T
