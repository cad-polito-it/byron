# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

import byron as byron


class ExampleFitness(byron.classes.fitness.FitnessABC):
    def __init__(self, value: float) -> None:
        self.value = value

    def is_fitter(self, other: ExampleFitness) -> bool:
        return self.value > other.value

    def is_dominant(self, other: ExampleFitness) -> bool:
        return self.is_fitter(other)

    def is_distinguishable(self, other: ExampleFitness) -> bool:
        return self.value != other.value

    def _decorate(self) -> str:
        return str(self.value)


def test_is_fitter() -> None:
    fitness1 = ExampleFitness(5.0)
    fitness2 = ExampleFitness(3.0)
    assert fitness1.is_fitter(fitness2)
    assert not fitness2.is_fitter(fitness1)


def test_is_dominant() -> None:
    fitness1 = ExampleFitness(5.0)
    fitness2 = ExampleFitness(3.0)
    assert fitness1.is_dominant(fitness2)
    assert not fitness2.is_dominant(fitness1)


def test_is_distinguishable() -> None:
    fitness1 = ExampleFitness(5.0)
    fitness2 = ExampleFitness(3.0)
    fitness3 = ExampleFitness(5.0)
    assert fitness1.is_distinguishable(fitness2)
    assert not fitness1.is_distinguishable(fitness3)


def test_decorate() -> None:
    fitness = ExampleFitness(5.0)
    assert fitness._decorate() == "5.0"


def test_reverse_fitness() -> None:
    reversed_fitness = byron.fitness.reverse_fitness(ExampleFitness)
    reversed_fitness1 = reversed_fitness(5.0)
    reversed_fitness2 = reversed_fitness(3.0)

    assert reversed_fitness2.is_fitter(reversed_fitness1)
    assert not reversed_fitness1.is_fitter(reversed_fitness2)

    assert reversed_fitness1 != reversed_fitness2

    assert reversed_fitness1._decorate() == "ᴙ5.0"
    assert reversed_fitness2._decorate() == "ᴙ3.0"
