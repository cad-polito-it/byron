#!/usr/bin/env python3 -OO
# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import argparse

import byron

DEFAULT_NUM_BITS = 1000


@byron.fitness_function
def one_max(phenotype: str) -> int:
    """Vanilla 1-max"""
    return sum(b == '1' for b in phenotype)


@byron.fitness_function
def two_max(phenotype: str) -> int:
    """2-max"""
    return max(phenotype.count('0'), phenotype.count('1'))


def main(num_bits: int = DEFAULT_NUM_BITS, use_two_max: bool = False) -> None:
    """Runs the OneMax (or TwoMax) example with the simple EA."""

    fitness = two_max if use_two_max else one_max
    macro = byron.g.macro('{v}', v=byron.g.array_parameter('01', num_bits))
    top_frame = byron.g.sequence([macro])

    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True, backend=None)
    byron.logging.info("main: Using %s", evaluator)
    population = byron.ea.simple_ea(
        top_frame,
        evaluator,
        parameters={'λ': 50, 'μ': 50, 'max_generation': 2000},  # ie. {'lambda': 50, 'mu': 50, ...}
        max_fitness=num_bits,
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
    parser.add_argument(
        '-b',
        '--bits',
        type=int,
        default=DEFAULT_NUM_BITS,
        help='number of bits (default: %(default)s)',
    )
    parser.add_argument(
        '-2',
        '--two-max',
        action='store_true',
        help='solve two-max instead of one-max',
    )
    args = parser.parse_args()

    if args.verbose == 0:
        byron.logging.set_level(level=byron.logging.WARNING)
    elif args.verbose == 1:
        byron.logging.set_level(level=byron.logging.INFO)
    elif args.verbose == 2:
        byron.logging.set_level(level=byron.logging.DEBUG)

    main(args.bits, args.two_max)
