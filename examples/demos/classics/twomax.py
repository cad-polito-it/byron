#!/usr/bin/env python3 -O
# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import argparse

import byron
from byron import logging as byron_logging

NUM_BITS = 500


@byron.fitness_function
def fitness(phenotype: str) -> int:
    """2-max"""
    return max(sum(b == '1' for b in phenotype), sum(b == '0' for b in phenotype))


def main() -> None:
    """Runs the TwoMax example with the simple EA."""
    macro = byron.g.macro('{v}', v=byron.g.array_parameter('01', NUM_BITS + 1))
    top_frame = byron.g.sequence([macro])

    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True)

    byron_logging.info("main: Using %s", evaluator)
    byron.ea.simple_ea(
        top_frame,
        evaluator,
        parameters={'lambda_': 20, 'mu': 10, 'max_generation': 5_000},
        max_fitness=NUM_BITS,
    )

    byron.status.operators_log()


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
        '-q', '--quiet', action='store_const', dest='verbose', const=0, help='be quiet (only log warning messages)'
    )
    args = parser.parse_args()

    if args.verbose == 0:
        byron_logging.set_level(level=byron_logging.WARNING)
    elif args.verbose == 1:
        byron_logging.set_level(level=byron_logging.INFO)
    elif args.verbose == 2:
        byron_logging.set_level(level=byron_logging.DEBUG)

    main()
