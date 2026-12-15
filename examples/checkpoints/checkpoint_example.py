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

"""Saves and loads populations and individuals by hand.

It runs a short evolution, saving the three best individuals every five
generations from a callback; then saves the final population, compressed and
without phenotypes, and the five best individuals; finally, it loads them back
and uses them to seed a new run. Every file is JSON (see
`byron.classes.jsonable`), in the folder `output`.
"""

import json
import logging
from pathlib import Path

import byron

NUM_BITS = 32
OUTPUT = Path(__file__).resolve().parent / 'output'


@byron.fitness_function
def fitness(genotype: str) -> int:
    """Vanilla 1-max."""
    return genotype.count('1')


def main() -> None:
    byron.logger.setLevel(logging.WARNING)
    byron.rrandom.seed(42)
    OUTPUT.mkdir(exist_ok=True)
    macro = byron.f.macro('{v}', v=byron.f.array_parameter('01', NUM_BITS))
    top_frame = byron.f.sequence([macro])
    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True)

    def milestone(population: byron.C.Population, generation: int) -> None:
        """Saves the three best individuals every five generations."""
        if generation % 5 == 0:
            byron.ea.save_individuals(population, OUTPUT / f'best3_{generation}.json', top_n=3)

    # no automatic checkpoints here, only the files saved by hand
    population = byron.ea.simple_ea(
        top_frame,
        evaluator,
        max_generation=20,
        mu=20,
        lambda_=10,
        target_fitness=NUM_BITS,
        checkpoint_file=None,
        checkpoint_callback=milestone,
    )
    print(f"Generation {population.generation}: best fitness {population[0].fitness}")

    # the whole status of the run, as the EAs save it; '.gz' compresses it
    byron.ea.save_checkpoint(population, OUTPUT / 'final.json.gz', phenotypes=False)
    # only the five best individuals, with their phenotypes
    byron.ea.save_individuals(population, OUTPUT / 'best5.json', top_n=5)
    print(f"Saved: {sorted(f.name for f in OUTPUT.iterdir())}")

    # the files are plain JSON, readable without Byron
    data = json.loads((OUTPUT / 'best5.json').read_text())
    print(f"best5.json: generation {data['generation']}, phenotype of the best:")
    print(data['individuals'][0]['phenotype'])

    # load the five best and seed a new run with them; the grammar must be
    # built by the same code, and the random generator is left alone
    best = byron.ea.load_individuals(OUTPUT / 'best5.json', top_frame)
    seed = byron.C.Population(top_frame)
    seed += best
    print(f"Seeding a new run with {len(seed)} individuals: {[str(i.fitness) for i in best]}")
    population = byron.ea.simple_ea(
        top_frame,
        evaluator,
        max_generation=10,
        mu=20,
        lambda_=10,
        target_fitness=NUM_BITS,
        population=seed,
        checkpoint_file=None,
    )
    print(f"Generation {population.generation}: best fitness {population[0].fitness}")


if __name__ == '__main__':
    main()
