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

import pytest
from conftest import reset_operator_statistics

import byron as byron


@byron.fitness_function
def fitness(genotype: str):
    """Vanilla 1-max"""
    return sum(b == '1' for b in genotype)


@pytest.mark.filterwarnings("ignore:::byron")
def test_onemax():
    macro = byron.f.macro('{v}', v=byron.f.array_parameter('01', 50))
    frame = byron.f.sequence([macro])

    # sequential evaluator
    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True)

    # seed 42
    reset_operator_statistics()  # the Estimator reads them (known bug M12)
    byron.rrandom.seed(42)
    reference_population = byron.ea.simple_ea(frame, evaluator, mu=10, max_generation=10)

    # seed not 42 (result should be !=)
    reset_operator_statistics()  # the Estimator reads them (known bug M12)
    other_population = byron.ea.simple_ea(frame, evaluator, mu=10, max_generation=10)
    assert any(r[1].fitness != o[1].fitness for r, o in zip(reference_population, other_population))

    # seed 42 again (result should be ==)
    reset_operator_statistics()  # the Estimator reads them (known bug M12)
    byron.rrandom.seed(42)
    other_population = byron.ea.simple_ea(frame, evaluator, mu=10, max_generation=10)
    assert all(r[1].fitness == o[1].fitness for r, o in zip(reference_population, other_population))

    # multi-thread parallel evaluator & seed 42 (result should be ==)
    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True, max_workers=None, backend='thread_pool')
    reset_operator_statistics()  # the Estimator reads them (known bug M12)
    byron.rrandom.seed(42)
    other_population = byron.ea.simple_ea(frame, evaluator, mu=10, max_generation=10)
    assert all(r[1].fitness == o[1].fitness for r, o in zip(reference_population, other_population))

    # multi-process parallel evaluator & seed 42 (result should be ==)
    evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True, max_workers=None, backend='joblib')
    reset_operator_statistics()  # the Estimator reads them (known bug M12)
    byron.rrandom.seed(42)
    other_population = byron.ea.simple_ea(frame, evaluator, mu=10, max_generation=10)
    assert all(r[1].fitness == o[1].fitness for r, o in zip(reference_population, other_population))
