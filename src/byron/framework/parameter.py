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

__all__ = ['array_parameter', 'choice_parameter', 'counter_parameter', 'float_parameter', 'integer_parameter']

from collections.abc import Collection, Hashable
from functools import cache, lru_cache
from numbers import Number
from typing import Any, SupportsInt

from byron.classes.jsonable import SerializationError
from byron.classes.parameter import *
from byron.global_symbols import PARANOIA_TYPE_ERROR, PARANOIA_VALUE_ERROR
from byron.randy import rrandom
from byron.user_messages import *


@cache
# (Any: min_ and max_ are int or float, by type_)
def _numeric(*, type_: type, min_: Any, max_: Any) -> type[ParameterNumericABC]:
    class T(ParameterNumericABC):
        """A numeric parameter in a half-open range [MIN, MAX)."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        TYPE = type_
        MIN = min_
        MAX = max_

        def __init__(self) -> None:
            super().__init__()

        def run_paranoia_checks(self) -> bool:
            assert self.is_correct(self.value), f"{PARANOIA_TYPE_ERROR}: not a {type_} in range {min_}-{max_}"
            return super().run_paranoia_checks()

        def is_correct(self, obj: Any) -> bool:
            return isinstance(obj, type_) and min_ <= obj < max_

        if type_ is int:

            def mutate(self, strength: float = 1.0) -> None:
                self.value = rrandom.random_int(min_, max_, loc=self._value, strength=strength)

        elif type_ is float:

            def mutate(self, strength: float = 1.0) -> None:
                self.value = rrandom.random_float(min_, max_, loc=self._value, strength=strength)

    if type_ is int and min_ == 0 and any(max_ == 2**n for n in range(4, 128 + 1)):
        p = next(n for n in range(4, 128 + 1) if max_ == 2**n)
        T._patch_info(name=f'{type_.__name__.title()}[{p}bit]')
    elif type_ is int:
        T._patch_info(name=f'{type_.__name__.title()}[{min_}..{max_ - 1}]')
    else:
        T._patch_info(name=f'{type_.__name__.title()}[{min_}–{max_})')
    return T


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

    return _numeric(type_=int, min_=int(min_), max_=int(max_))


def float_parameter(min_: float, max_: float) -> type[ParameterABC]:
    r"""A Float parameter: a float in the half-open range [min_, max_)."""
    assert check_valid_type(min_, Number)
    assert check_valid_type(max_, Number)
    return _numeric(type_=float, min_=float(min_), max_=float(max_))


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
