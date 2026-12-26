# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Resuming a run from a JSON checkpoint in a new process."""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = '''
import hashlib, logging, sys, warnings
warnings.simplefilter('ignore')
import byron
byron.logging.set_level(byron.logging.CRITICAL)
name, mode, path = sys.argv[1:4]
num = byron.g.macro('int {v}', v=byron.g.integer_parameter(0, 256))
bits = byron.g.macro('bits {b}', b=byron.g.array_parameter('01', 8))
sub = byron.g.sequence([byron.g.bunch([bits, num], size=(1, 4))])
top = byron.g.sequence([byron.g.bunch([bits, num], size=(3, 10)), byron.g.bunch([sub], size=(1, 4))])
@byron.fitness_function
def ones(text): return float(text.count('1'))
evaluator = byron.evaluator.PythonEvaluator(ones, strip_phenotypes=True)
target = {'max_fitness': 999.0}
ea = getattr(byron.ea, name)
byron.rrandom.seed(42)
if mode == 'full':
    population = ea(
        top, evaluator, parameters={'max_generation': 10, 'mu': 6, 'lambda_': 4}, checkpoint_file=None, **target
    )
elif mode == 'save':
    stopper = lambda p: p.generation >= 5
    population = ea(
        top,
        evaluator,
        parameters={'max_generation': 10, 'mu': 6, 'lambda_': 4},
        stopper=stopper,
        checkpoint_file=path,
        **target,
    )
else:
    population = ea(
        top,
        evaluator,
        parameters={'max_generation': 10, 'mu': 6, 'lambda_': 4},
        checkpoint_file=path,
        resume=True,
        **target,
    )
texts = ''.join(i.create_phenotype().split('\\n', 1)[1] + str(i.fitness) for i in population.individuals)
print(population.generation, hashlib.sha256(texts.encode()).hexdigest())
'''


def run(script: Path, *args: str) -> str:
    """Runs the script in a new process, and returns its last line."""
    result = subprocess.run([sys.executable, script, *args], capture_output=True, encoding='utf-8', timeout=600)
    assert result.returncode == 0, result.stderr
    return result.stdout.strip().splitlines()[-1]


@pytest.mark.avoidable
# not strict: about one run in five differs, only across processes
@pytest.mark.xfail(strict=False, reason="known bug M13 (see extras/known-bugs.md)")
@pytest.mark.parametrize('name', ['simple_ea'])
def test_resume_in_a_new_process(name: str, tmp_path: Path) -> None:
    """A run saved at generation 5 and resumed elsewhere ends as before."""
    script = tmp_path / 'evolve.py'
    script.write_text(SCRIPT, encoding='utf-8')
    checkpoint = tmp_path / 'checkpoint.json'
    uninterrupted = run(script, name, 'full', '')
    # seeded runs are the same in every process (class ids contain a UUID)
    assert run(script, name, 'full', '') == uninterrupted
    run(script, name, 'save', str(checkpoint))
    assert run(script, name, 'resume', str(checkpoint)) == uninterrupted
    assert uninterrupted.startswith('10 ')
