# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import itertools
import os

import pytest
from conftest import reset_operator_statistics

import byron as byron
from byron import logging as byron_logging

NUM_BITS = 100


@byron.fitness_function
def fitness(phenotype: str) -> int:
    """Vanilla 1-max"""
    return sum(b == '1' for b in phenotype)


@pytest.mark.avoidable
@pytest.mark.filterwarnings("ignore:::byron")
def test_evaluators() -> None:
    assert os.path.exists('runs') or os.path.exists('test/runs')
    if os.path.exists('test/runs'):
        os.chdir('test/runs')
    elif os.path.exists('runs'):
        os.chdir('runs')

    macro = byron.g.macro('{v}', v=byron.g.array_parameter('01', NUM_BITS + 1))
    top_frame = byron.g.sequence([macro])

    evaluators = list()
    evaluators.append(byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True))
    evaluators.append(byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True, backend='thread_pool'))
    evaluators.append(byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True, backend='joblib'))
    evaluators.append(byron.evaluator.PopulationScriptEvaluator('./onemax-shell.sh', args=['-f']))
    evaluators.append(byron.evaluator.MakefileEvaluator('genome.dat', required_files=['onemax-shell.sh']))

    populations = list()
    for e in evaluators:
        reset_operator_statistics()  # the OperatorPicker reads them (known bug M12)
        byron.rrandom.seed(42)
        byron_logging.info("main: Using %s", e)
        populations.append(
            byron.ea.simple_ea(top_frame, e, parameters={'lambda_': 20, 'mu': 30, 'max_generation': 100})
        )

    for p1, p2 in itertools.combinations(populations, 2):
        for i1, i2 in zip(populations[0], populations[1]):
            assert i1[1].fitness == i2[1].fitness
