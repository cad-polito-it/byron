#!/usr/bin/env python3
# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import logging

import byron

NUM_BITS = 500


@byron.fitness_function
def fitness(phenotype):
    """Parametric 1-max"""
    return sum(b == '1' for b in phenotype)


def main():
    macro = byron.g.macro('{v}', v=byron.g.array_parameter('01', NUM_BITS + 1))
    top_frame = byron.g.sequence([macro])

    # evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True)
    # evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True, backend='thread_pool')
    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True, backend='joblib')

    byron.logger.info("main: Using %s", evaluator)

    population = byron.ea.simple_ea(
        top_frame, evaluator, max_generation=5000, lambda_=20, mu=10, target_fitness=NUM_BITS, top_n=5, lifespan=100
    )

    print()

    byron.sys.log_operators()


byron.logger.setLevel(level=logging.INFO)

main()
