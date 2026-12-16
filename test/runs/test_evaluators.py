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

import itertools
import os

import pytest
from conftest import reset_operator_statistics

import byron as byron

NUM_BITS = 100


@byron.fitness_function
def fitness(genotype):
    """Vanilla 1-max"""
    return sum(b == '1' for b in genotype)


@pytest.mark.avoidable
@pytest.mark.filterwarnings("ignore:::byron")
def test_evaluators():
    assert os.path.exists('runs') or os.path.exists('test/runs')
    if os.path.exists('test/runs'):
        os.chdir('test/runs')
    elif os.path.exists('runs'):
        os.chdir('runs')

    macro = byron.f.macro('{v}', v=byron.f.array_parameter('01', NUM_BITS + 1))
    top_frame = byron.f.sequence([macro])

    evaluators = list()
    evaluators.append(byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True))
    evaluators.append(byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True, backend='thread_pool'))
    evaluators.append(byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True, backend='joblib'))
    evaluators.append(byron.evaluator.ScriptEvaluator('./onemax-shell.sh', args=['-f']))
    evaluators.append(byron.evaluator.MakefileEvaluator('genome.dat', required_files=['onemax-shell.sh']))

    populations = list()
    for e in evaluators:
        reset_operator_statistics()  # the Estimator reads them (known bug M12)
        byron.rrandom.seed(42)
        byron.logger.info("main: Using %s", e)
        populations.append(byron.ea.simple_ea(top_frame, e, max_generation=100, lambda_=20, mu=30))

    for p1, p2 in itertools.combinations(populations, 2):
        for i1, i2 in zip(populations[0], populations[1]):
            assert i1[1].fitness == i2[1].fitness
