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
# v1 / December 2026 / Claude Code (CC)

"""Resuming a run from a JSON checkpoint in a new process."""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = '''
import hashlib, logging, sys, warnings
warnings.simplefilter('ignore')
import byron
byron.logger.setLevel(logging.CRITICAL)
name, mode, path = sys.argv[1:4]
num = byron.f.macro('int {v}', v=byron.f.integer_parameter(0, 256))
bits = byron.f.macro('bits {b}', b=byron.f.array_parameter('01', 8))
sub = byron.f.sequence([byron.f.bunch([bits, num], size=(1, 4))])
top = byron.f.sequence([byron.f.bunch([bits, num], size=(3, 10)), byron.f.bunch([sub], size=(1, 4))])
@byron.fitness_function
def ones(text): return float(text.count('1'))
evaluator = byron.evaluator.PythonEvaluator(ones)
target = {'max_fitness': 999.0} if name == 'vanilla_ea' else {'target_fitness': 999.0}
ea = getattr(byron.ea, name)
byron.rrandom.seed(42)
if mode == 'full':
    population = ea(top, evaluator, max_generation=10, mu=6, lambda_=4, checkpoint_file=None, **target)
elif mode == 'save' and name == 'vanilla_ea':
    population = ea(top, evaluator, max_generation=5, mu=6, lambda_=4, checkpoint_file=path, **target)
elif mode == 'save':
    stopper = lambda p: p.generation >= 5
    population = ea(top, evaluator, max_generation=10, mu=6, lambda_=4, stopper=stopper, checkpoint_file=path,
                    **target)
else:
    population = ea(top, evaluator, max_generation=10, mu=6, lambda_=4, checkpoint_file=path, resume=True, **target)
texts = ''.join(i.dump().split('\\n', 1)[1] + str(i.fitness) for i in population.individuals)
print(population.generation, hashlib.sha256(texts.encode()).hexdigest())
'''


def run(script: Path, *args: str) -> str:
    """Runs the script in a new process, and returns its last line."""
    result = subprocess.run([sys.executable, script, *args], capture_output=True, text=True, timeout=600)
    assert result.returncode == 0, result.stderr
    return result.stdout.strip().splitlines()[-1]


@pytest.mark.avoidable
# not strict: about one run in five differs, only across processes
@pytest.mark.xfail(strict=False, reason="known bug M13 (see extras/known-bugs.md)")
@pytest.mark.parametrize('name', ['vanilla_ea', 'simple_ea', 'topk_tournament_ea'])
def test_resume_in_a_new_process(name: str, tmp_path: Path) -> None:
    """A run saved at generation 5 and resumed elsewhere ends as before."""
    script = tmp_path / 'evolve.py'
    script.write_text(SCRIPT)
    checkpoint = tmp_path / 'checkpoint.json'
    uninterrupted = run(script, name, 'full', '')
    # seeded runs are the same in every process (class ids contain a UUID)
    assert run(script, name, 'full', '') == uninterrupted
    run(script, name, 'save', str(checkpoint))
    assert run(script, name, 'resume', str(checkpoint)) == uninterrupted
    assert uninterrupted.startswith('10 ')
