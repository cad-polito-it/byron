#!/usr/bin/env python3
# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import argparse

import byron
from byron import logging as byron_logging

NUM_BITS = 50

FITNESS_TYPE = byron.fitness.reverse_fitness(byron.fitness.Scalar)


@byron.fitness_function(type_=FITNESS_TYPE)
def fitness(phenotype: str) -> int:
    """Vanilla 1-max"""
    return sum(b == '1' for b in phenotype)


class Stopper(byron.classes.StopperABC):
    """Stops the EA once its flag is set."""

    def __init__(self) -> None:
        self._stop = False

    def stop(self, population: byron.classes.Population) -> bool:
        """Prints the population and returns whether to stop."""
        print(population)
        return self._stop


def main() -> None:
    """Runs the reverse OneMax example with the simple EA."""
    byron.welcome()

    macro = byron.g.macro('{v}', v=byron.g.array_parameter('01', NUM_BITS + 1))
    top_frame = byron.g.sequence([macro])

    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True)
    # evaluators.append(
    #     byron.evaluator.PythonEvaluator(
    #         fitness, strip_phenotypes=True, backend='thread_pool'
    #     )
    # )
    # evaluators.append(
    #     byron.evaluator.PythonEvaluator(
    #         fitness, strip_phenotypes=True, backend='joblib'
    #     )
    # )
    # evaluators.append(
    #     byron.evaluator.ScriptEvaluator('./onemax-shell.sh', args=['-f'])
    # )
    # evaluators.append(
    #     byron.evaluator.MakefileEvaluator(
    #         'genome.dat', required_files=['onemax-shell.sh']
    #     )
    # )

    byron_logging.info("main: Using %s", evaluator)
    byron.ea.simple_ea(
        top_frame,
        evaluator,
        parameters={'lambda_': 20, 'mu': 30, 'max_generation': 5_000},
        max_fitness=FITNESS_TYPE(0),
        stopper=Stopper(),
    )

    print()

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
