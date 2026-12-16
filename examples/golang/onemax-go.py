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
# v2 / December 2026 / Claude Code (CC)

"""Evolves a Go function whose result has as many 1 bits as possible.

Each individual is a Go program (see `golang.py`); `main.go` calls its
`evolved_function` and prints the number of 1 bits in the result, which is
the fitness (at most 64). The `go` toolchain must be in the PATH.
"""

import argparse
import logging
import os
from pathlib import Path

import golang

import byron

MAX_FITNESS = 64.0
OUTPUT = 'results'
CHECKPOINT = 'checkpoint_{generation}.json'


def main(args: argparse.Namespace) -> None:
    """Runs the evolution and saves the final population."""

    # the evaluator looks for 'main.go' in the current directory
    os.chdir(Path(__file__).resolve().parent)
    byron.rrandom.seed(args.seed)
    top_frame = golang.framework()

    # 'go run onemax.go main.go' in a temporary directory; a program that does
    # not compile, panics or times out gets a fitness of -1
    evaluator = byron.evaluator.ParallelScriptEvaluator(
        'go', 'onemax.go', other_required_files=('main.go',), flags=('run',), timeout=300, default_result='-1'
    )
    # a checkpoint at each generation, in the output folder; the run stops if
    # one exists, unless --resume is given
    output = Path(args.output)
    output.mkdir(exist_ok=True)
    final_population = byron.ea.simple_ea(
        top_frame,
        evaluator,
        max_generation=args.generations,
        mu=args.mu,
        lambda_=args.lambda_,
        target_fitness=MAX_FITNESS,
        checkpoint_file=output / CHECKPOINT,
        resume=args.resume or False,
    )

    for i, individual in final_population:
        with open(output / f'final-individual_{individual.id}.go', 'w') as out:
            out.write(final_population.dump_individual(i))
        if byron.global_symbols.matplotlib_available:
            individual.as_lgp(str(output / f'final-individual_{individual.id}-lgp.png'))
            individual.as_forest(str(output / f'final-individual_{individual.id}-structure.png'))
        byron.logger.info("OneMaxGo: %s", individual.describe(max_recursion=None))
    byron.logger.info("OneMaxGo: final population saved in '%s'", output)

    byron.sys.log_operators()
    byron.sys.operators_table()


if __name__ == '__main__':
    # Claude [15-dec-2026]: fix, with -OO the docstring is None
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument('-g', '--generations', type=int, default=100, help="maximum number of generations")
    parser.add_argument('--mu', type=int, default=50, help="population size")
    parser.add_argument('--lambda', dest='lambda_', type=int, default=20, help="offspring per generation")
    parser.add_argument('-s', '--seed', type=int, default=42, help="seed of the random generator")
    parser.add_argument(
        '-o', '--output', default=OUTPUT, help=f"folder for the checkpoint and the final population (default: {OUTPUT})"
    )
    # the checkpoint that --resume would use, with the default output folder
    latest = byron.ea.Checkpointer(Path(__file__).resolve().parent / OUTPUT / CHECKPOINT, 'OneMaxGo').latest
    parser.add_argument(
        '--resume',
        nargs='?',
        const=True,
        metavar='CHECKPOINT',
        help="resume from the latest checkpoint in the output folder, or from the one given"
        + (f" ({latest.name})" if latest else ''),
    )
    parser.add_argument(
        '-v', '--verbose', action='store_const', dest='verbose', const=2, default=1, help="log debug messages"
    )
    parser.add_argument(
        '-q', '--quiet', action='store_const', dest='verbose', const=0, help="log only warning messages"
    )
    args = parser.parse_args()
    if isinstance(args.resume, str):
        # main() moves to the folder of the script
        args.resume = str(Path(args.resume).resolve())

    byron.logger.setLevel(level=[logging.WARNING, logging.INFO, logging.DEBUG][args.verbose])
    main(args)
