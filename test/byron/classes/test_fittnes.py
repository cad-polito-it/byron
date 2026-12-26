# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

from byron.classes.fitness import FitnessABC


class MyFitness(FitnessABC):  # like previous ones it is a mock class
    def __init__(self, value: int) -> None:
        self.value = value

    def is_fitter(self, other: MyFitness) -> bool:
        return self.value > other.value

    def is_distinguishable(self, other: MyFitness) -> bool:
        return self.value != other.value


def test_fitness_equality() -> None:
    fitness1 = MyFitness(10)
    fitness2 = MyFitness(10)
    assert fitness1 == fitness2


def test_fitness_inequality() -> None:
    fitness1 = MyFitness(10)
    fitness2 = MyFitness(20)
    assert fitness1 != fitness2


def test_fitness_greater_than() -> None:
    fitness1 = MyFitness(20)
    fitness2 = MyFitness(10)
    assert fitness1 > fitness2


def test_fitness_less_than() -> None:
    fitness1 = MyFitness(10)
    fitness2 = MyFitness(20)
    assert fitness1 < fitness2


def test_fitness_dominance() -> None:
    fitness1 = MyFitness(20)
    fitness2 = MyFitness(10)
    assert fitness1 >> fitness2
    assert not (fitness1 << fitness2)


def test_fitness_not_dominant() -> None:
    fitness1 = MyFitness(10)
    fitness2 = MyFitness(10)
    assert not (fitness1 >> fitness2)
    assert not (fitness1 << fitness2)


def test_fitness_repr() -> None:
    fitness = MyFitness(10)
    expected_repr = f"<{fitness.__class__.__module__}.{fitness.__class__.__name__} @ {hex(id(fitness))}>"
    assert repr(fitness) == expected_repr


def test_fitness_str() -> None:
    fitness = MyFitness(10)
    expected_str = f"{fitness._decorate()}Ƒ"  # Assuming _decorate returns a string representation of fitness.value
    assert str(fitness) == expected_str


def test_fitness_distinguishability() -> None:
    fitness1 = MyFitness(10)
    fitness2 = MyFitness(20)
    fitness3 = MyFitness(10)
    assert fitness1.is_distinguishable(fitness2)
    assert not fitness1.is_distinguishable(fitness3)
