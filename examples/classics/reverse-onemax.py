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
# v1 / August 2023 / Squillero (GX)

import argparse
import logging

import byron

NUM_BITS = 50

FITNESS_TYPE = byron.fitness.reverse_fitness(byron.fitness.Scalar)


@byron.fitness_function(type_=FITNESS_TYPE)
def fitness(genotype):
    """Vanilla 1-max"""
    return sum(b == '1' for b in genotype)


class Stopper(byron.classes.StopperABC):
    def __init__(self):
        self._stop = False

    def stop(self, population):
        print(population)
        return self._stop


def main():
    byron.welcome()

    macro = byron.f.macro('{v}', v=byron.f.array_parameter('01', NUM_BITS + 1))
    top_frame = byron.f.sequence([macro])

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

    byron.logger.info("main: Using %s", evaluator)
    population = byron.ea.simple_ea(
        top_frame,
        evaluator,
        max_generation=5_000,
        lambda_=20,
        mu=30,
        max_fitness=FITNESS_TYPE(0),
        stopper=Stopper(),
    )

    print()

    byron.sys.log_operators()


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
        byron.logger.setLevel(level=logging.WARNING)
    elif args.verbose == 1:
        byron.logger.setLevel(level=logging.INFO)
    elif args.verbose == 2:
        byron.logger.setLevel(level=logging.DEBUG)

    main()
