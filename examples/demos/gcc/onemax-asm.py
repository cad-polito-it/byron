#!/usr/bin/env python3
# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import argparse
import platform

import byron

if platform.machine() == "arm64":
    import library_arm64 as library
elif platform.machine() == "AMD64":
    import library_x86_64 as library
else:
    raise NotImplementedError(f"Unknown machine type: {platform.machine()}")

SCRIPT_NAME = {"Linux": "./evaluate-all.sh", "Darwin": "./evaluate-all.sh", "Windows": "evaluate-all.cmd"}


def main() -> None:
    """Runs the OneMax example on the assembly library."""
    top_frame = library.define_frame()

    evaluator = byron.evaluator.PopulationScriptEvaluator(
        SCRIPT_NAME[platform.system()], filename_format="individual{i:06}.s"
    )
    # evaluator = byron.evaluator.MakefileEvaluator(
    #     'onemax.s', required_files=['main.o'], timeout=5
    # )
    final_population = byron.ea.simple_ea(
        top_frame,
        evaluator,
        max_fitness=byron.fitness.make_fitness(64.0),
        population_extra_parameters={"_comment": library.COMMENT, '$dump_node_info': True},
        parameters={'max_generation': 100},
    )

    for i, ind in final_population:
        ind.as_lgp(f'final-individual_{ind.id}.png')
        with open(f'final-individual_{ind.id}.s', 'w') as out:
            out.write(final_population.dump_individual(i))
        print(ind.describe(max_recursion=None))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('-v', '--verbose', action='count', default=0, help='increase log verbosity')
    parser.add_argument(
        '-d', '--debug', action='store_const', dest='verbose', const=2, help='log debug messages (same as -vv)'
    )
    args = parser.parse_args()

    if args.verbose == 0:
        byron.logging.set_level(level=byron.logging.WARNING)
    elif args.verbose == 1:
        byron.logging.set_level(level=byron.logging.INFO)
    elif args.verbose == 2:
        byron.logging.set_level(level=byron.logging.DEBUG)

    main()
