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
# v1.2 / December 2026 / Claude Code (CC)

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = [
    'array_parameter',
    'as_parameter',
    'choice_parameter',
    'counter_parameter',
    'float_array_parameter',
    'float_parameter',
    'ieee_float_parameter',
    'integer_parameter',
]

import math
import struct
import sys
from collections.abc import Collection, Hashable, Iterable
from functools import cache, lru_cache
from numbers import Number
from typing import Any, SupportsInt

from byron.classes.jsonable import SerializationError
from byron.classes.parameter import (
    ParameterABC,
    ParameterAlternative,
    ParameterArrayABC,
    ParameterChoiceABC,
    ParameterFloatABC,
    ParameterFloatArrayABC,
    ParameterFrameABC,
    ParameterIntegerABC,
    ParameterSharedABC,
)
from byron.global_symbols import PARANOIA_TYPE_ERROR, PARANOIA_VALUE_ERROR
from byron.randy import rrandom
from byron.user_messages import (
    ByronOperatorFailure,
    check_no_duplicates,
    check_valid_length,
    check_valid_type,
    check_value_range,
    syntax_warning_hint,
)

# the smallest standard deviation of a float mutation, as a fraction of the
# width of the range, and the draws of a normal step before clipping
_SIGMA_MIN_FRACTION = 1e-12
_NORMAL_STEP_TRIES = 10

# by number of bits of an IEEE 754 format: the `struct` codes of the value and
# of its bit pattern, and the number of bits of the mantissa
_IEEE_FORMATS = {16: ('e', 'H', 10), 32: ('f', 'I', 23), 64: ('d', 'Q', 52)}


# NOTE[GX]: `_numeric` was split in `_integer` and `_float`: integers creep,
# floats mutate as in an evolution strategy (22-dec-2026)
@cache
def _integer(min_: int, max_: int) -> type[ParameterIntegerABC]:
    """Returns an integer parameter class in the range [`min_`, `max_`)."""

    class T(ParameterIntegerABC):
        """An integer parameter in a half-open range [MIN, MAX)."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        TYPE = int
        MIN = min_
        MAX = max_

        def __init__(self) -> None:
            super().__init__()

        def run_paranoia_checks(self) -> bool:
            """Checks that the value is an integer in the range."""
            assert self.is_correct(self.value), f"{PARANOIA_TYPE_ERROR}: not an int in range {min_}-{max_}"
            return super().run_paranoia_checks()

        def is_correct(self, obj: Any) -> bool:
            """Tells whether `obj` is an integer in the range."""
            return isinstance(obj, int) and min_ <= obj < max_

        def mutate(self, strength: float = 1.0) -> None:
            """Mutates the value: random if `strength` is 1, else a creep."""
            if strength == 1.0 or self._value is None:
                self.value = rrandom.random_int(min_, max_)
                return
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


# NOTE[GX]: `key` is the repr of the initial value: the cache would not tell
# -0.0 from 0.0 (26-dec-2026)
@cache
def _float(
    min_: float, max_: float, sigma: float, initial: float | tuple[float, float] | None = None, key: str = 'None'
) -> type[ParameterFloatABC]:
    """Returns a float parameter class in the range [`min_`, `max_`)."""

    class T(ParameterFloatABC):
        """A float parameter in a half-open range [MIN, MAX)."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        TYPE = float
        MIN = min_
        MAX = max_
        SIGMA = sigma
        INITIAL = initial

        def __init__(self) -> None:
            super().__init__()
            self._sigma = sigma

        def run_paranoia_checks(self) -> bool:
            """Checks that the value is a float in the range and sigma is
            positive.
            """
            assert self.is_correct(self.value), f"{PARANOIA_TYPE_ERROR}: not a float in range {min_}-{max_}"
            assert self._sigma > 0, f"{PARANOIA_VALUE_ERROR}: invalid sigma {self._sigma}: expected a value > 0"
            return super().run_paranoia_checks()

        def is_correct(self, obj: Any) -> bool:
            """Tells whether `obj` is a float in the range."""
            return isinstance(obj, float) and min_ <= obj < max_

        def mutate(self, strength: float = 1.0) -> None:
            """Mutates the value: drawn anew if `strength` is 1, else a step."""
            if strength == 1.0 or self._value is None:
                self._sigma = sigma
                if initial is None:
                    self.value = rrandom.random_float(min_, max_)
                elif isinstance(initial, tuple):
                    self.value = rrandom.random_float(*initial)
                else:
                    self.value = initial
            else:
                # NOTE[GX]: ES-like mutation, first sigma adapts itself, then
                # the value takes a normal step of that sigma (22-dec-2026)
                self._sigma = _adapt_sigma(self._sigma, strength, max_ - min_)
                self.value = _normal_step(self._value, self._sigma, min_, max_)

    T._patch_info(name=f'Float[{min_}–{max_})')
    return T


def _ieee_round(value: float, bits: int) -> float:
    """Rounds a value to the nearest one of an IEEE 754 format."""
    code = '<' + _IEEE_FORMATS[bits][0]
    return struct.unpack(code, struct.pack(code, value))[0]


def _ieee_to_ordinal(value: float, bits: int) -> int:
    """Returns the position of a value among those of its format.

    Consecutive values have consecutive positions; 0.0 is at 0, -0.0 at -1.
    """
    code, raw_code, _ = _IEEE_FORMATS[bits]
    raw = struct.unpack('<' + raw_code, struct.pack('<' + code, value))[0]
    sign = 1 << (bits - 1)
    return sign - raw - 1 if raw & sign else raw


def _ieee_from_ordinal(ordinal: int, bits: int) -> float:
    """Returns the value at a position, the inverse of `_ieee_to_ordinal`."""
    code, raw_code, _ = _IEEE_FORMATS[bits]
    raw = ordinal if ordinal >= 0 else (1 << (bits - 1)) - ordinal - 1
    return struct.unpack('<' + code, struct.pack('<' + raw_code, raw))[0]


def _ieee_bounds(min_: float, max_: float, bits: int) -> tuple[float, float]:
    """Returns the first and the last value of a format in [`min_`, `max_`)."""
    first, last = _ieee_round(min_, bits), _ieee_round(max_, bits)
    if first < min_:
        first = _ieee_from_ordinal(_ieee_to_ordinal(first, bits) + 1, bits)
    while last >= max_:  # twice for a zero, as -0.0 is not below 0.0
        last = _ieee_from_ordinal(_ieee_to_ordinal(last, bits) - 1, bits)
    return first, last


# NOTE[GX]: a small mutation steps over representable values, so it is relative
# to the magnitude: a step in the value would be lost among 600 orders of
# magnitude (26-dec-2026)
@cache
def _ieee_float(bits: int, initial: float | tuple[float, float], key: str) -> type[ParameterFloatABC]:
    """Returns the class of a finite float of an IEEE 754 format."""
    mantissa = _IEEE_FORMATS[bits][2]
    largest = (2 - 2**-mantissa) * 2.0 ** (2 ** (bits - mantissa - 2) - 1)
    top = _ieee_to_ordinal(largest, bits)
    # a step of one binade, i.e., a factor of about 2
    sigma = float(2**mantissa)

    class T(ParameterFloatABC):
        """A finite float of an IEEE 754 format, both ends included."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        TYPE = float
        BITS = bits
        MIN = -largest
        MAX = largest
        SIGMA = sigma
        INITIAL = initial
        DEFAULT_INITIAL = (-1.0, 1.0)

        def __init__(self) -> None:
            super().__init__()
            self._sigma = sigma

        def run_paranoia_checks(self) -> bool:
            """Checks that the value belongs to the format and sigma is
            positive.
            """
            assert self.is_correct(self.value), f"{PARANOIA_TYPE_ERROR}: not a finite float of {bits} bits"
            assert self._sigma > 0, f"{PARANOIA_VALUE_ERROR}: invalid sigma {self._sigma}: expected a value > 0"
            return super().run_paranoia_checks()

        def is_correct(self, obj: Any) -> bool:
            """Tells whether `obj` is a finite float of the format."""
            return isinstance(obj, float) and -largest <= obj <= largest and _ieee_round(obj, bits) == obj

        def mutate(self, strength: float = 1.0) -> None:
            """Mutates the value: drawn anew if `strength` is 1, else a step."""
            if strength == 1.0 or self._value is None:
                self._sigma = sigma
                if isinstance(initial, tuple):
                    # a weighted mean, as `max - min` may overflow
                    r = rrandom.random_float(0, 1)
                    first, last = _ieee_bounds(*initial, bits)
                    self.value = min(max(_ieee_round(initial[0] * (1 - r) + initial[1] * r, bits), first), last)
                else:
                    self.value = initial
            else:
                self._sigma = max(1.0, _adapt_sigma(self._sigma, strength, 2.0**bits))
                ordinal = _ieee_to_ordinal(self._value, bits) + round(rrandom.normal(0, self._sigma))
                self.value = _ieee_from_ordinal(min(max(ordinal, -top - 1), top), bits)

    T._patch_info(name=f'Float{bits}[]')
    return T


def _check_initial_value(initial_value: Any, min_: float, max_: float, *, closed: bool) -> bool:
    """Checks a number, or a tuple `(min, max)`, against the range of a float.

    A number must be finite and in [`min_`, `max_`), or in [`min_`, `max_`] if
    `closed`; a tuple must be a non-empty range within `min_` and `max_`.
    """
    if isinstance(initial_value, Number):
        assert math.isfinite(initial_value) and (min_ <= initial_value < max_ or (closed and initial_value == max_)), (
            f"{PARANOIA_VALUE_ERROR}: invalid initial value {initial_value}: expected a value in {min_}–{max_}"
        )
        return True
    assert check_valid_type(initial_value, tuple)
    assert check_valid_length(initial_value, 2, 3)
    low, high = initial_value
    assert check_valid_type(low, Number)
    assert check_valid_type(high, Number)
    assert math.isfinite(low) and math.isfinite(high) and min_ <= low < high <= max_, (
        f"{PARANOIA_VALUE_ERROR}: invalid initial range {initial_value}: expected min < max within {min_}–{max_}"
    )
    return True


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
        """Warns when the range holds a single value."""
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
            # NOTE[GX]: fix L29, the hint reported `max_` (26-dec-2026)
            syntax_warning_hint(
                f"Parameter ranges are half-open: the maximum value is {max_ - 1:,}"
                + f" (i.e., a range of 2**{p}+1 possible values)",
                stacklevel_offset=1,
            )
        return True

    assert check_valid_type(min_, int)
    assert check_valid_type(max_, int)
    assert check_range()

    return _integer(int(min_), int(max_))


def float_parameter(
    min_: float, max_: float, *, sigma: float = 0.8, initial_value: float | tuple[float, float] | None = None
) -> type[ParameterABC]:
    r"""A Float parameter: a float in the half-open range [min_, max_).

    It mutates as in an evolution strategy: each instance has its own
    standard deviation, `sigma` when the value is drawn, that adapts itself
    at each mutation (see `_adapt_sigma`).

    A value is drawn when it is new and at each mutation of strength 1: it is
    `initial_value`, if a number, or a uniform draw in it, if a tuple
    `(min, max)`, or in the whole range, if `None`.
    """
    assert check_valid_type(min_, Number)
    assert check_valid_type(max_, Number)
    assert check_valid_type(sigma, Number)
    assert check_value_range(sigma, min_=math.ulp(0.0))  # (i.e., sigma > 0)
    if initial_value is None:
        return _float(float(min_), float(max_), float(sigma))
    assert _check_initial_value(initial_value, min_, max_, closed=False)
    if isinstance(initial_value, tuple):
        initial = (float(initial_value[0]), float(initial_value[1]))
    else:
        initial = float(initial_value)
    return _float(float(min_), float(max_), float(sigma), initial, repr(initial))


def ieee_float_parameter(bits: int, *, initial_value: float | tuple[float, float] = (-1, 1)) -> type[ParameterABC]:
    r"""An IEEE 754 parameter: any finite float of the format of `bits` bits.

    Parameters
    ----------
    bits : int
        The size of the format: 16, 32 or 64.
    initial_value : float | tuple[float, float]
        The value drawn when it is new and at each mutation of strength 1: a
        number, rounded to the format, or a uniform draw in the range
        `(min, max)`. Smaller mutations move over the whole format.

    Returns
    -------
    type[ParameterABC]
        The parameter class, the same for equal arguments.
    """
    assert check_valid_type(bits, int)
    assert bits in _IEEE_FORMATS, (
        f"{PARANOIA_VALUE_ERROR}: invalid number of bits {bits}: expected 16, 32 or 64 — Python has no binary128"
    )
    largest = {16: 65504.0, 32: float.fromhex('0x1.fffffep127'), 64: sys.float_info.max}[bits]
    assert _check_initial_value(initial_value, -largest, largest, closed=True)
    if isinstance(initial_value, tuple):
        initial = (float(initial_value[0]), float(initial_value[1]))
        assert _ieee_bounds(*initial, bits)[0] < initial[1], (
            f"{PARANOIA_VALUE_ERROR}: empty initial range {initial}: expected a value of {bits} bits in it"
        )
    else:
        initial = _ieee_round(initial_value, bits)
    return _ieee_float(bits, initial, repr(initial))


@lru_cache(maxsize=None, typed=True)
def _choice_parameter(alternatives: tuple[Hashable], types: tuple[type, ...]) -> type[ParameterChoiceABC]:
    """Returns a parameter class that holds one of the alternatives."""

    class T(ParameterChoiceABC):  # NOTE[GX]: was ParameterABC (22-dec-2026)
        """The choice parameter class built by `_choice_parameter`."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        ALTERNATIVES: tuple[Hashable] = alternatives
        NUM_ALTERNATIVES: int = len(alternatives)

        def __init__(self) -> None:
            super().__init__()

        def to_json(self) -> dict:
            """The index of the value, as alternatives may be any hashable."""
            return {'index': None if self.value is None else alternatives.index(self.value)}

        def from_json(self, data: dict) -> None:
            """Restores the value from the index of the alternative."""
            try:
                self.value = None if data['index'] is None else alternatives[data['index']]
            except (KeyError, IndexError, TypeError) as problem:
                raise SerializationError(f"{T!r}: invalid index: {problem}") from problem

        def is_correct(self, obj: Any) -> bool:
            """Tells whether `obj` is one of the alternatives."""
            return obj in alternatives

        def run_paranoia_checks(self) -> bool:
            """Checks that the value is one of the alternatives."""
            assert self.is_correct(self.value), (
                f"{PARANOIA_VALUE_ERROR}: {self.value} not in alternative list: {alternatives}"
            )
            return super().run_paranoia_checks()

        def mutate(self, strength: float = 1.0) -> None:
            """Mutates the value: random if `strength` is 1, a nearby one
            otherwise.
            """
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
        """Warns when the alternatives are too many."""
        if len(alternatives) > 999:
            syntax_warning_hint(
                "Choice parameters with many alternatives impair performances"
                + f" — why not using an integer parameter [0-{len(alternatives):})?",
                stacklevel_offset=1,
            )
        return True

    assert check_valid_type(alternatives, Collection)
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
    """Returns an array-of-symbols parameter class."""
    valid, sizes = frozenset(symbols), frozenset(len(s) for s in symbols)

    class T(ParameterArrayABC):
        """The array parameter class built by `_array_parameter_str`."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        DIGITS = tuple(symbols)
        LENGTH = length
        SEP = sep

        def __init__(self) -> None:
            super().__init__()
            self._raw_value = None

        def is_correct(self, obj: Any) -> bool:
            """Tells whether `obj` is `length` symbols joined by `sep`."""
            # NOTE[GX]: fix, match the symbols one after the other, as `obj`
            # cannot be split reliably, e.g. with no separator (26-dec-2026)
            ends = {0}  # where the symbols read so far may end in `obj`
            for n in range(length):
                glue = sep if n else ''
                starts = [end + len(glue) for end in ends if obj.startswith(glue, end)]
                ends = {i + k for i in starts for k in sizes if obj[i : i + k] in valid}
            return len(obj) in ends

        def run_paranoia_checks(self) -> bool:
            """Checks that the value is a valid array."""
            # TODO: improve message
            assert self.is_correct(self.value), f"{PARANOIA_VALUE_ERROR}: {self.value} not a valid array"
            return super().run_paranoia_checks()

        def mutate(self, strength: float = 1.0) -> None:
            """Mutates the symbols, each with probability `strength`."""
            if strength == 1:
                self._raw_value = [rrandom.choice(symbols) for _ in range(length)]
            else:
                self._raw_value = [
                    rrandom.choice(symbols) if rrandom.boolean(strength) else old for old in self._raw_value
                ]
            self.value = sep.join(self._raw_value)

    glue = '┊' if max(sizes) > 1 else sep  # words would run into each other
    dots = '┊…┊' if max(sizes) > 1 else '…'
    shown = glue.join(symbols) if len(symbols) <= 5 else f"{symbols[0]}{dots}{symbols[-1]}"
    T._patch_info(name=f"Array[{shown}ｘ{length}]")
    return T


def array_parameter(symbols: Iterable[Any], length: SupportsInt, sep: str | None = None) -> type[ParameterABC]:
    r"""An Array parameter: a fixed-length array of symbols.

    `symbols` is any iterable, e.g. a string, a list, a generator or a
    `range`; its items are converted to strings.
    """

    assert check_valid_type(length, SupportsInt)
    assert check_value_range(int(length), 1)
    assert check_valid_type(symbols, Iterable)
    # NOTE[GX]: any iterable is accepted, ranges included, and they no longer
    # need a class of their own, which ignored the length (26-dec-2026)
    items = list(symbols)  # a generator can be read only once
    assert check_valid_length(items, 1)
    if sep is None:
        sep = '' if all(isinstance(s, str) for s in items) else ' '
    digits = tuple(str(s) for s in sorted(items))  # sorted first: numeric order
    assert check_no_duplicates(digits)
    return _array_parameter_str(digits, int(length), sep=sep)


@cache
def _float_array_parameter(
    min_: float, max_: float, length: int, sep: str, sigma: float
) -> type[ParameterFloatArrayABC]:
    """Returns an array-of-floats parameter class."""

    class T(ParameterFloatArrayABC):
        """The array parameter class built by `_float_array_parameter`."""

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
            """Tells whether `obj` is the right number of floats in range."""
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
            """Checks that the value is a valid array and sigma is positive."""
            assert self.is_correct(self.value), (
                f"{PARANOIA_VALUE_ERROR}: {self.value!r} not {length} floats in range {min_}-{max_}"
            )
            assert self._sigma > 0, f"{PARANOIA_VALUE_ERROR}: invalid sigma {self._sigma}: expected a value > 0"
            return super().run_paranoia_checks()

        def mutate(self, strength: float = 1.0) -> None:
            """Mutates the floats: random if `strength` is 1, else a step."""
            if strength == 1.0 or self._raw_value is None:
                self._sigma = sigma
                self._raw_value = [rrandom.random_float(min_, max_) for _ in range(length)]
            else:
                # NOTE[GX]: ES-like mutation, as `_float`, with one sigma for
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


# NOTE[GX]: the dump numbers the counters, so that they grow from top to bottom
# whatever the history of the run; before, a mutation took the next number,
# as `numbered_at_dump=False` still does (26-dec-2026)
def counter_parameter(numbered_at_dump: bool = True) -> type[ParameterABC]:
    r"""A Counter parameter: an increasing integer.

    Parameters
    ----------
    numbered_at_dump : bool
        If true, each dump numbers the counters 1, 2, 3, ... in the order in
        which they appear in the text. If false, a counter keeps its number
        and takes a new one, never used before, at each mutation.

    Returns
    -------
    type[ParameterABC]
        The parameter class, the same for equal arguments.
    """
    assert check_valid_type(numbered_at_dump, bool)
    return _counter(numbered_at_dump)


@cache
def _counter(numbered_at_dump: bool) -> type[ParameterABC]:
    """Returns a counter parameter class."""

    class T(ParameterABC):
        """The counter parameter class built by `_counter`."""

        __slots__ = []  # Preventing the automatic creation of __dict__
        COUNTER = 0
        NUMBERED_AT_DUMP = numbered_at_dump

        def __init__(self) -> None:
            super().__init__()

        def is_correct(self, obj: Any) -> bool:
            """Tells whether `obj` is correct (always)."""
            return True

        def mutate(self, strength: float = 1.0) -> None:
            """Takes the next integer of the counter; if the dump numbers the
            parameter, only when it has no value yet.
            """
            if numbered_at_dump and self._value is not None:
                return
            T.COUNTER += 1
            self.value = T.COUNTER

    T._patch_info(name='Counter[]')
    return T


def as_parameter(element: type[ParameterABC] | str) -> type[ParameterABC]:
    """Casts a string to a fixed parameter; returns a parameter as it is.

    A string becomes a choice parameter with that string as its only
    alternative. Equal strings give the same class.

    Parameters
    ----------
    element : type[ParameterABC] | str
        A parameter class or a string.

    Returns
    -------
    type[ParameterABC]
        The parameter class.
    """
    if isinstance(element, str):
        return choice_parameter([element])
    assert check_valid_type(element, ParameterABC, subclass=True)
    return element


# NOTE[GX]: not cached, as the frames: the operators `|` mark the class they
# build, and two equal alternatives would share the mark (25-dec-2026)
def _parameter_alternative(alternatives: tuple[type[ParameterABC], ...]) -> type[ParameterAlternative]:
    """Returns the class of a parameter that takes one of several forms.

    A form may be a local or a global reference. Frame parameters and shared
    parameters are looked for only among the parameters of the macros, so
    they cannot be a form; a whole alternative without references can be
    shared.
    """
    # NOTE[GX]: local and global references are accepted (25-dec-2026)
    assert not any(issubclass(a, (ParameterFrameABC, ParameterSharedABC)) for a in alternatives), (
        f"{PARANOIA_TYPE_ERROR}: frame or shared parameter in the alternative {alternatives!r}:"
        + " expected plain parameters, local references or global references"
        + " — write an alternative of macros, each with its parameter"
    )

    class T(ParameterAlternative):
        """The alternative of parameters built by `_parameter_alternative`."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        ALTERNATIVES = alternatives

        def _set_random_form(self, form: type[ParameterABC]) -> None:
            """Replaces the form with a new one, with a random value."""
            if self.reference is not None:
                self.reference.value = None  # removes the edge to the target
            self._form = form()
            if self._node_reference is not None:
                self._form.fasten(self._node_reference)
            self._form.mutate(1.0)

        def mutate(self, strength: float = 1.0) -> None:
            """Draws a form with probability `strength`; if it is not a new
            one, mutates the current form.
            """
            current = self._form
            if current is None or rrandom.boolean(strength):
                form = rrandom.choice(alternatives)
                if current is None or form is not type(current):
                    self._set_random_form(form)
                    return
            current.mutate(strength)

        def change_form(self) -> None:
            """Gives the parameter another form, with a random value."""
            others = [a for a in alternatives if a is not type(self._form)]
            if not others:
                raise ByronOperatorFailure("No other form for an alternative of parameters")
            self._set_random_form(rrandom.choice(others))

    T._patch_info(name='Alternative[' + ' | '.join(str(a) for a in alternatives) + ']')
    return T
