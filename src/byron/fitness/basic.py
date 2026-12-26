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

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ["Float", "Integer", "Lexicographic", "Scalar", "Vector", "fitness_from_json", "fitness_like", "make_fitness"]

import numbers
from collections.abc import Iterator, Sequence
from math import isclose
from typing import Any, Self

import byron.global_symbols  # noqa: F401
from byron.classes.fitness import FitnessABC
from byron.classes.jsonable import SerializationError
from byron.global_symbols import PARANOIA_TYPE_ERROR, PARANOIA_VALUE_ERROR
from byron.user_messages import check_valid_types, syntax_warning_hint


class Float(FitnessABC, float):
    """A single numeric value -- Larger is better."""

    __slots__ = []  # Preventing the automatic creation of __dict__

    def __new__(cls, *args: Any, **kw: Any) -> Self:
        # NOTE[GX]: fix L29, the hint was also shown with -O (26-dec-2026)
        assert syntax_warning_hint(
            "'Float' fitness values suffer from Floating Point Arithmetic issues and limitations"
            + " (e.g., .1+.1+.1 != .3) — consider using 'Scalar'"
        )
        return float.__new__(cls, *args, **kw)

    def _decorate(self) -> str:
        """The fitness, as a decorated string."""
        return "ℝ" + str(float(self))

    def to_json(self) -> dict:
        """The fitness, as JSON-able data (see `fitness_from_json`)."""
        _check_serializable(self, Float)
        return {'type': 'Float', 'value': float(self)}


class Integer(FitnessABC, int):
    """A single numeric value -- Larger is better."""

    __slots__ = []  # Preventing the automatic creation of __dict__

    def __new__(cls, *args: Any, **kw: Any) -> Self:
        return int.__new__(cls, *args, **kw)

    def _decorate(self) -> str:
        """The fitness, as a decorated string."""
        return str(int(self))

    def to_json(self) -> dict:
        """The fitness, as JSON-able data (see `fitness_from_json`)."""
        _check_serializable(self, Integer)
        return {'type': 'Integer', 'value': int(self)}


class Scalar(FitnessABC, float):
    """A floating-point value with approximate equality -- Larger is better."""

    __slots__ = ['_abs_tol', '_rel_tol']  # Preventing the automatic creation of __dict__

    def __new__(cls, *args: Any, **kw: Any) -> Self:
        return float.__new__(cls, *args, **kw)

    def __init__(self, argument: float, rel_tol: float = 1e-09, abs_tol: float = 0) -> None:
        """See the documentation of math.isclose() and PEP485."""
        # super(Scalar, self).__init__()
        self._rel_tol = rel_tol
        self._abs_tol = abs_tol

    def _decorate(self) -> str:
        """The fitness, as a decorated string."""
        return format(self, "g")

    def to_json(self) -> dict:
        """The fitness, as JSON-able data (see `fitness_from_json`)."""
        _check_serializable(self, Scalar)
        return {'type': 'Scalar', 'value': float(self), 'rel_tol': self._rel_tol, 'abs_tol': self._abs_tol}

    def is_distinguishable(self, other: FitnessABC) -> bool:
        """Tells whether the two fitnesses differ beyond the tolerances."""
        assert self.check_comparable(other)
        return not isclose(float(self), float(other), rel_tol=self._rel_tol, abs_tol=self._abs_tol)

    def is_fitter(self, other: FitnessABC) -> bool:
        """Tells whether `self` is greater than `other` (maximization)."""
        assert self.check_comparable(other)
        return self != other and float(self) > float(other)

    def check_comparable(self, other: Scalar) -> bool:
        """Checks that the fitnesses are of the same type and tolerances."""
        assert super().check_comparable(other)
        assert not isinstance(other, self.__class__) or self._abs_tol == other._abs_tol, (
            f"{PARANOIA_VALUE_ERROR}: Different absolute tolerance:"
            + f" {float(self)}±{self._abs_tol} vs. {float(other)}±{other._abs_tol}"
        )
        assert not isinstance(other, self.__class__) or self._rel_tol == other._rel_tol, (
            f"{PARANOIA_VALUE_ERROR}: Different relative tolerance:"
            + f" {float(self)}±{self._rel_tol}r vs. {float(other)}±{other._rel_tol}r"
        )
        return True


# VECTORS


class Vector(FitnessABC):
    """A vector of fitness values"""

    __slots__ = ['_values']  # Preventing the automatic creation of __dict__

    def __init__(self, values: Sequence[FitnessABC]) -> None:
        self._values = tuple(values)

    # NOTE[GX]: fix L10, the method was misspelled `cheeck_comparable` and never
    # overrode `check_comparable`, so the sizes were not compared (24-dec-2026)
    def check_comparable(self, other: Vector) -> bool:
        """Checks that the vectors have the same size and comparable items."""
        assert super().check_comparable(other)
        assert len(self._values) == len(other._values), (
            f"{PARANOIA_VALUE_ERROR}: can't compare fitness vectors of different sizes ({self} vs. {other})"
        )
        assert all(v1.check_comparable(v2) for v1, v2 in zip(self, other))
        return True

    def is_distinguishable(self, other: Vector) -> bool:
        """Tells whether any item differs from the corresponding one."""
        assert self.check_comparable(other)
        return any(v1.is_distinguishable(v2) for v1, v2 in zip(self, other))

    def is_fitter(self, other: Vector) -> bool:
        """Tells whether `self` is greater than `other` (maximization)."""
        self.check_comparable(other)
        return list(self) > list(other)

    # def is_dominant(self, other: 'Vector') -> bool:
    #    self.check_comparable(other)
    #    return all(v1 >> v2 for v1, v2 in zip(self, other))

    def _decorate(self) -> str:
        """The fitness, as a decorated string."""
        return "(" + ", ".join(e._decorate() for e in self) + ")"

    def __iter__(self) -> Iterator[FitnessABC]:
        return iter(self._values)

    def to_json(self) -> dict:
        """The fitness, as JSON-able data (see `fitness_from_json`)."""
        name = 'Lexicographic' if isinstance(self, Lexicographic) else 'Vector'
        _check_serializable(self, Lexicographic if isinstance(self, Lexicographic) else Vector)
        return {'type': name, 'values': [v.to_json() for v in self._values]}

    def __hash__(self) -> int:
        return hash(self._values)

    def __mul__(self, other: float) -> Vector:
        assert isinstance(other, (int, float)), f"{PARANOIA_TYPE_ERROR}: Can't multiply Vector by {type(other)}"
        scaled_values = [v * other for v in self._values]
        return scaled_values


class Lexicographic(Vector):
    """A vector of plain values, compared in lexicographic order.

    Each value is converted by `type_`, by default `Scalar`, with its default
    tolerances. For other tolerances, use a `Vector` of `Scalar`.

    Parameters
    ----------
    values : Sequence[Any]
        The values, from the most important; at least one.
    type_ : type[FitnessABC]
        The type of all the items of the vector.

    Examples
    --------
    >>> Lexicographic([23, 10]) > Lexicographic([23, 9.99])
    True
    >>> f1 = Vector([Scalar(23, abs_tol=0.1), Scalar(10, abs_tol=0.1)])
    >>> f2 = Vector([Scalar(23, abs_tol=0.1), Scalar(9.99, abs_tol=0.1)])
    >>> f1 > f2
    False
    """

    __slots__ = []  # Preventing the automatic creation of __dict__

    def __init__(self, values: Sequence[Any], type_: type[FitnessABC] = Scalar) -> None:
        assert check_valid_types(values, Sequence)
        assert values, f"{PARANOIA_VALUE_ERROR}: Can't convert empty sequence {values} to Lexicographic Fitness"
        fitness_values = [type_(v) for v in values]
        super().__init__(fitness_values)


def make_fitness(data: Any) -> FitnessABC:
    """Converts the value returned by a fitness function into a fitness.

    An integer becomes an `Integer`, a real number a `Scalar`, a sequence of
    them a `Lexicographic`. NumPy scalars and arrays are converted to Python
    numbers and lists first.

    Raises
    ------
    TypeError
        If the value is of any other type, strings included.
    """
    if hasattr(data, 'tolist') and not isinstance(data, (int, float)):
        data = data.tolist()
    if isinstance(data, numbers.Integral):
        return Integer(int(data))
    if isinstance(data, numbers.Real):
        return Scalar(float(data))
    if isinstance(data, Sequence) and not isinstance(data, (str, bytes)):
        return Lexicographic(data)
    raise TypeError(
        f"Can't convert {data!r} ({type(data).__name__}) to a fitness: expected an integer, a real number,"
        + " or a sequence of them — check the value returned by the fitness function"
    )


def fitness_like(value: Any, sample: FitnessABC) -> FitnessABC:
    """Converts a value into a fitness of the same type as a sample.

    The result can be compared with the sample: a `Scalar` keeps its
    tolerances, a reversed fitness stays reversed, and the items of a
    `Vector` are converted like the items of the sample. Used, e.g., to
    turn the target fitness of an EA into the type the fitness function
    returns (known bug M2).

    Raises
    ------
    TypeError
        If the value cannot be converted.
    """
    cls: Any = type(sample)  # a subclass, whose constructor takes the arguments
    try:
        if isinstance(sample, Scalar):
            result = cls(value, rel_tol=sample._rel_tol, abs_tol=sample._abs_tol)
        elif isinstance(sample, Lexicographic):
            result = cls(list(value), type_=type(sample._values[0]))
        elif isinstance(sample, Vector):
            result = cls([fitness_like(v, s) for v, s in zip(value, sample._values, strict=True)])
        else:
            result = cls(value)
    except (TypeError, ValueError) as problem:
        raise TypeError(
            f"Can't convert {value!r} to a fitness like {sample!r} ({cls.__name__}): {problem}"
            + " — give a fitness of that type, or a value it can be built from"
        ) from problem
    assert result.check_comparable(sample)
    return result


def fitness_from_json(data: dict | None) -> FitnessABC | None:
    """Builds a fitness from the data saved by its `to_json`.

    Fitness values are immutable, so they are built anew rather than
    deserialized into an existing object.

    Raises
    ------
    SerializationError
        If the type of the fitness is unknown.
    """
    from byron.fitness.reverse import reverse_fitness  # avoids a circular import

    if data is None:
        return None
    types = {'Float': Float, 'Integer': Integer, 'Scalar': Scalar, 'Vector': Vector, 'Lexicographic': Lexicographic}
    if data.get('type') not in types:
        raise SerializationError(f"Unknown fitness type {data.get('type')!r}: expected one of {', '.join(types)}")
    cls = reverse_fitness(types[data['type']]) if data.get('reversed') else types[data['type']]
    if 'values' in data:
        fitness = cls.__new__(cls)
        Vector.__init__(fitness, [fitness_from_json(v) for v in data['values']])
        return fitness
    if 'rel_tol' in data:
        return cls(data['value'], rel_tol=data['rel_tol'], abs_tol=data['abs_tol'])
    return cls(data['value'])


def _check_serializable(fitness: FitnessABC, cls: type) -> None:
    """Checks that a fitness is of a built-in class, possibly reversed.

    A subclass would be saved, and loaded, as its built-in parent.
    """
    exact = type(fitness) is cls
    reversed_ = 'reverse_fitness' in type(fitness).__qualname__ and type(fitness).__mro__[1] is cls
    if not (exact or reversed_):
        raise SerializationError(
            f"Can't serialize a fitness of type {type(fitness).__qualname__}: expected a built-in fitness"
            + " — define 'to_json', and build it in 'fitness_from_json'"
        )
