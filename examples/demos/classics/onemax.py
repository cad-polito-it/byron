#!/usr/bin/env python3 -OO
# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import argparse

import byron
from byron import logging as byron_logging

NUM_BITS = 1000


@byron.fitness_function
def fitness(phenotype: str) -> int:
    """Vanilla 1-max"""
    return sum(b == '1' for b in phenotype)


def main() -> None:
    """Runs the OneMax example with the simple EA."""
    byron.welcome(level='WARNING')

    macro = byron.g.macro('{v}', v=byron.g.array_parameter('01', NUM_BITS))
    top_frame = byron.g.sequence([macro])

    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True, backend=None)
    byron_logging.info("main: Using %s", evaluator)
    population = byron.ea.simple_ea(
        top_frame,
        evaluator,
        parameters={'λ': 50, 'μ': 50, 'max_generation': 2000},  # ie. {'lambda': 50, 'mu': 50, ...}
        max_fitness=NUM_BITS,
        checkpoint_file=None,
    )
    # print(population)
    # byron.status.operators_stats()
    # evaluator.fitness_stats()
    # evaluator.time_stats()
    population.picker_stats()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '-v',
        '--verbose',
        action='store_const',
        dest='verbose',
        const=2,
        default=1,
        help='use verbose logging (debug messages)',
    )
    parser.add_argument(
        '-q',
        '--quiet',
        action='store_const',
        dest='verbose',
        const=0,
        help='be quiet (only log warning messages)',
    )
    args = parser.parse_args()

    if args.verbose == 0:
        byron_logging.set_level(level=byron_logging.WARNING)
    elif args.verbose == 1:
        byron_logging.set_level(level=byron_logging.INFO)
    elif args.verbose == 2:
        byron_logging.set_level(level=byron_logging.DEBUG)

    main()
