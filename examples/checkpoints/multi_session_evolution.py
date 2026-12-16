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
# v1 / June 2026 / Angione (FA)
# v2 / December 2026 / Claude Code (CC)

"""Runs one evolution across several sessions, through its checkpoints.

Each time the script runs, it evolves the population for a few more
generations: the first time from scratch, then resuming the checkpoint the
previous session left. At the end of each generation the EA saves the whole
status of the run in `checkpoints/checkpoint_{generation}.json`, and deletes
the file of the previous generation once the new one is saved, so the folder
always holds exactly one checkpoint: the latest.

    uv run python multi_session_evolution.py          # one more session
    uv run python multi_session_evolution.py --status # the latest checkpoint
    uv run python multi_session_evolution.py --reset  # delete it, to start over

A resumed run goes on exactly as an uninterrupted run would have.
"""

import argparse
import logging
from pathlib import Path

import byron

NUM_BITS = 32
CHECKPOINTS = Path(__file__).resolve().parent / 'checkpoints'
TEMPLATE = CHECKPOINTS / 'checkpoint_{generation}.json'


@byron.fitness_function
def fitness(genotype: str) -> int:
    """Vanilla 1-max."""
    return genotype.count('1')


def grammar() -> type:
    """Builds the grammar; it must be the same in every session."""
    macro = byron.f.macro('{v}', v=byron.f.array_parameter('01', NUM_BITS))
    return byron.f.sequence([macro])


def latest_generation(top_frame: type) -> int | None:
    """The generation of the latest checkpoint, or None if there is none."""
    if not any(CHECKPOINTS.glob('checkpoint_*.json')):
        return None
    # restore_state=False leaves the random generator alone
    return byron.ea.load_checkpoint(TEMPLATE, top_frame, restore_state=False).generation


def run_session(generations: int) -> None:
    """Runs a few more generations, resuming the previous session if any."""
    top_frame = grammar()
    start = latest_generation(top_frame)
    if start is None:
        print(f"No checkpoint in {CHECKPOINTS}: starting a new run")
        byron.rrandom.seed(42)
        start = 0
    else:
        print(f"Resuming from generation {start}")
    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True)
    population = byron.ea.simple_ea(
        top_frame,
        evaluator,
        max_generation=start + generations,
        mu=20,
        lambda_=10,
        target_fitness=NUM_BITS,
        checkpoint_file=TEMPLATE,
        resume=start > 0,
    )
    print(f"Generation {population.generation}: best fitness {population[0].fitness}")
    print(f"Checkpoint: {[f.name for f in CHECKPOINTS.glob('checkpoint_*.json')]}")


def show_status() -> None:
    """Describes the latest checkpoint, without running anything."""
    top_frame = grammar()
    if latest_generation(top_frame) is None:
        print(f"No checkpoint in {CHECKPOINTS}")
        return
    population = byron.ea.load_checkpoint(TEMPLATE, top_frame, restore_state=False)
    print(f"Generation {population.generation}, {len(population)} individuals")
    for _, individual in list(population)[:5]:
        print(f"  {individual.describe(include_fitness=True, include_structure=False, include_age=True)}")


def reset() -> None:
    """Deletes the checkpoints, so that the next session starts over."""
    for file in CHECKPOINTS.glob('checkpoint_*.json'):
        file.unlink()
        print(f"Deleted {file}")


def main() -> None:
    # Claude [15-dec-2026]: fix, with -OO the docstring is None
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0] if __doc__ else None)
    parser.add_argument('-g', '--generations', type=int, default=10, help="generations per session (default: 10)")
    parser.add_argument('--status', action='store_true', help="describe the latest checkpoint")
    parser.add_argument('--reset', action='store_true', help="delete the checkpoints")
    args = parser.parse_args()
    byron.logger.setLevel(logging.WARNING)
    if args.reset:
        reset()
    elif args.status:
        show_status()
    else:
        run_session(args.generations)


if __name__ == '__main__':
    main()
