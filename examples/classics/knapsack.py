#!/usr/bin/env python3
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
# v1 / October 2023 / Sacchet (MS)

import logging

import byron

# data from: https://en.wikipedia.org/wiki/Knapsack_problem
# MAX_WEIGHT = 15
# WEIGHTS = [1, 1, 12, 2, 4]
# VALUES = [1, 2, 4, 2, 10]


MAX_WEIGHT = 50
WEIGHTS = [31, 10, 20, 19, 4, 3, 6]
VALUES = [70, 20, 39, 37, 7, 5, 10]


# max value: 107


@byron.fitness_function
def fitness(genotype):
    """Knapsack value"""
    fitness = [0, 0]
    max_v = 0
    gen = genotype.replace('\n', '')
    for b in gen:
        ib = int(b) - 1
        fitness[0] += VALUES[ib]
        fitness[1] -= WEIGHTS[ib]
        if VALUES[ib] > max_v:
            max_v = VALUES[ib]
    if fitness[1] < -MAX_WEIGHT:
        fitness[0] -= max_v * (-MAX_WEIGHT - fitness[1])
    return fitness


def main():
    macro1 = byron.f.macro('{v}', v=byron.f.integer_parameter(1, 3))
    macro2 = byron.f.macro('{v}', v=byron.f.integer_parameter(3, 6))
    macro3 = byron.f.macro('{v}', v=byron.f.integer_parameter(6, 8))

    top_frame = byron.f.bunch([macro1, macro2, macro3], (1, 181))

    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True)
    # evaluator = byron.evaluator.PythonEvaluator(
    #     fitness, strip_phenotypes=True, backend='thread_pool'
    # )
    # evaluator = byron.evaluator.PythonEvaluator(
    #     fitness, strip_phenotypes=True, backend='joblib'
    # )

    byron.logger.info("main: Using %s", evaluator)

    population = byron.ea.simple_ea(
        top_frame, evaluator, max_generation=500, lambda_=20, mu=10, num_heroes=1, lifespan=2
    )

    byron.sys.log_operators()


byron.logger.setLevel(level=logging.INFO)

main()
