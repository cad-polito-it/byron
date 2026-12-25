#!/usr/bin/env python3
# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Saves and loads populations by hand.

It runs a short evolution, saving the population every five generations from
a callback; then saves the final population, once with the phenotypes and
once compressed and without them; finally, it loads it back, leaving the
random generator alone, and seeds a new run with its five best individuals.
Every file is JSON (see `byron.classes.jsonable`), in the folder `output`.
"""

import json
from pathlib import Path

import byron

NUM_BITS = 32
OUTPUT = Path(__file__).resolve().parent / 'output'


@byron.fitness_function
def fitness(phenotype: str) -> int:
    """Vanilla 1-max."""
    return phenotype.count('1')


def main() -> None:
    """Runs the checkpointing example with a fixed seed."""
    byron.logging.set_level(byron.logging.WARNING)
    byron.rrandom.seed(42)
    OUTPUT.mkdir(exist_ok=True)
    macro = byron.g.macro('{v}', v=byron.g.array_parameter('01', NUM_BITS))
    top_frame = byron.g.sequence([macro])
    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True)

    def milestone(population: byron.C.Population, generation: int) -> None:
        """Saves the population every five generations."""
        if generation % 5 == 0:
            byron.ea.save_checkpoint(population, OUTPUT / f'milestone_{generation}.json')

    # no automatic checkpoints here, only the files saved by hand
    population = byron.ea.simple_ea(
        top_frame,
        evaluator,
        parameters={'mu': 20, 'lambda_': 10, 'max_generation': 20},
        max_fitness=NUM_BITS,
        checkpoint_file=None,
        checkpoint_callback=milestone,
    )
    print(f"Generation {population.generation}: best fitness {population[0].fitness}")

    # the whole status of the run, as the EAs save it; and again, compressed
    # ('.gz'), still complete
    byron.ea.save_checkpoint(population, OUTPUT / 'final.json')
    byron.ea.save_checkpoint(population, OUTPUT / 'final.json.gz')
    print(f"Saved: {sorted(f.name for f in OUTPUT.iterdir())}")

    # the files are plain JSON, readable without Byron
    data = json.loads((OUTPUT / 'final.json').read_text())
    print(f"final.json: generation {data['generation']}, phenotype of the best:")
    print(data['individuals'][0]['phenotype'])

    # load the population, leaving the random generator alone, and seed a new
    # run with its five best individuals; the grammar must be built by the
    # same code
    loaded = byron.ea.load_checkpoint(OUTPUT / 'final.json.gz', top_frame, restore_state=False)
    best = loaded.individuals[:5]
    seed = byron.C.Population(top_frame)
    seed += best
    print(f"Seeding a new run with {len(seed)} individuals: {[str(i.fitness) for i in best]}")
    population = byron.ea.simple_ea(
        top_frame,
        evaluator,
        parameters={'mu': 20, 'lambda_': 10, 'max_generation': 10},
        max_fitness=NUM_BITS,
        population=seed,
        checkpoint_file=None,
    )
    print(f"Generation {population.generation}: best fitness {population[0].fitness}")


if __name__ == '__main__':
    main()
