###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a1 "Don Juan"         #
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
# v1 / January 2024 / Squillero (GX)

from byron.classes.fitness import FitnessABC


class MyFitness(FitnessABC):  # like previous ones it is a mock class
    def __init__(self, value):
        self.value = value

    def is_fitter(self, other):
        return self.value > other.value

    def is_distinguishable(self, other):
        return self.value != other.value


def test_fitness_equality():
    fitness1 = MyFitness(10)
    fitness2 = MyFitness(10)
    assert fitness1 == fitness2


def test_fitness_inequality():
    fitness1 = MyFitness(10)
    fitness2 = MyFitness(20)
    assert fitness1 != fitness2


def test_fitness_greater_than():
    fitness1 = MyFitness(20)
    fitness2 = MyFitness(10)
    assert fitness1 > fitness2


def test_fitness_less_than():
    fitness1 = MyFitness(10)
    fitness2 = MyFitness(20)
    assert fitness1 < fitness2


def test_fitness_dominance():
    fitness1 = MyFitness(20)
    fitness2 = MyFitness(10)
    assert fitness1 >> fitness2
    assert not (fitness1 << fitness2)


def test_fitness_not_dominant():
    fitness1 = MyFitness(10)
    fitness2 = MyFitness(10)
    assert not (fitness1 >> fitness2)
    assert not (fitness1 << fitness2)


def test_fitness_repr():
    fitness = MyFitness(10)
    expected_repr = f"<{fitness.__class__.__module__}.{fitness.__class__.__name__} @ {hex(id(fitness))}>"
    assert repr(fitness) == expected_repr


def test_fitness_str():
    fitness = MyFitness(10)
    expected_str = f"{fitness._decorate()}Ƒ"  # Assuming _decorate returns a string representation of fitness.value
    assert str(fitness) == expected_str


def test_fitness_distinguishability():
    fitness1 = MyFitness(10)
    fitness2 = MyFitness(20)
    fitness3 = MyFitness(10)
    assert fitness1.is_distinguishable(fitness2)
    assert not fitness1.is_distinguishable(fitness3)
