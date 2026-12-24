#!/usr/bin/env python3
# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Evolves a Go function whose result has as many 1 bits as possible.

Each individual is a Go program (see `golang.py`); `onemax_main.go` calls its
`evolved_function` and prints the number of 1 bits in the result, which is
the fitness (at most 64). The `go` toolchain must be in the PATH.
"""

import argparse
import logging
import os
from pathlib import Path

import golang2 as golang

import byron

MAX_FITNESS = 64.0
OUTPUT = 'results'
CHECKPOINT = 'checkpoint_{generation}.json'


def run(args: argparse.Namespace) -> None:
    """Runs the evolution and saves the final population."""

    # the evaluator looks for 'main.go' in the current directory
    os.chdir(Path(__file__).resolve().parent)
    byron.rrandom.seed(args.seed)
    top_frame = golang.framework()

    # 'go run onemax.go onemax_main.go' in a temporary directory; a program
    # that does not compile, panics or times out gets a fitness of -1
    evaluator = byron.evaluator.ParallelScriptEvaluator(
        'go',
        'onemax.go',
        other_required_files=('onemax_main.go',),
        flags=('run',),
        timeout=300,
        default_result='-1',
    )
    # a checkpoint at each generation, in the output folder; the run stops if
    # one exists, unless --resume is given
    output = Path(args.output)
    output.mkdir(exist_ok=True)
    final_population = byron.ea.simple_ea(
        top_frame,
        evaluator,
        parameters={'mu': args.mu, 'lambda_': args.lambda_, 'max_generation': args.generations},
        max_fitness=MAX_FITNESS,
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

    byron.status.operators_log()
    byron.status.operators_stats()


def main() -> None:
    """Parses the command line and runs the evolution."""

    # NOTE[CC]: fix, with -OO the docstring is None (15-dec-2026)
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument(
        '-g', '--generations', type=int, default=20, help="maximum number of generations"
    )
    parser.add_argument('--mu', type=int, default=50, help="population size")
    parser.add_argument(
        '--lambda', dest='lambda_', type=int, default=50, help="offspring per generation"
    )
    parser.add_argument('-s', '--seed', type=int, default=42, help="seed of the random generator")
    parser.add_argument(
        '-o',
        '--output',
        default=OUTPUT,
        help=f"folder for the checkpoint and the final population (default: {OUTPUT})",
    )
    # the checkpoint that --resume would use, with the default output folder
    latest = byron.ea.Checkpointer(
        Path(__file__).resolve().parent / OUTPUT / CHECKPOINT, 'OneMaxGo'
    ).latest
    parser.add_argument(
        '--resume',
        nargs='?',
        const=True,
        metavar='CHECKPOINT',
        help="resume from the latest checkpoint in the output folder, or from the one given"
        + (f" ({latest.name})" if latest else ''),
    )
    parser.add_argument(
        '-v',
        '--verbose',
        action='store_const',
        dest='verbose',
        const=2,
        default=1,
        help="log debug messages",
    )
    parser.add_argument(
        '-q',
        '--quiet',
        action='store_const',
        dest='verbose',
        const=0,
        help="log only warning messages",
    )
    args = parser.parse_args()
    if isinstance(args.resume, str):
        # run() moves to the folder of the script
        args.resume = str(Path(args.resume).resolve())

    byron_logging.set_level(level=[byron_logging.WARNING, byron_logging.INFO, byron_logging.DEBUG][args.verbose])
    run(args)


if __name__ == '__main__':
    main()
