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

"""Seeded runs give the same results in every process (former M13)."""

import subprocess
import sys
from pathlib import Path

import pytest

# The child process: it builds a grammar with bunches, a global reference
# (which creates a subroutine on demand) and a frame parameter (a packed
# tree), runs `simple_ea` with a seed, and prints the generation and a digest
# of the dump and the fitness of every individual.
CHILD = r'''
import gc, hashlib, logging, sys, warnings
warnings.simplefilter('ignore')
import byron
byron.logger.setLevel(logging.CRITICAL)
seed, warmup = int(sys.argv[1]), sys.argv[2] == 'warmup'
if warmup:
    # shifts the addresses of the objects, which hash by id(), in this process
    junk = [[object() for _ in range(k % 7)] for k in range(5000)]
    del junk
    gc.collect()
bits = byron.f.macro('bits {b}', b=byron.f.array_parameter('01', 8))
num = byron.f.macro('int {v}', v=byron.f.integer_parameter(0, 256))
subroutine = byron.f.sequence([byron.f.macro('proc_{_node}:', _label=''), byron.f.bunch([bits, num], size=(1, 4))],
                              name='proc_seeded')
call = byron.f.macro('call {p}', p=byron.f.global_reference('proc_seeded', creative_zeal=0.5, first_macro=True))
packed = byron.f.sequence([byron.f.bunch([bits, num], size=(1, 3))])
tree = byron.f.macro('tree {t}', t=byron.f.frame_parameter(packed, creative_zeal=0.5))
top = byron.f.sequence([byron.f.bunch([bits, num, call, tree], size=(3, 10))])
@byron.fitness_function
def ones(text): return float(text.count('1'))
evaluator = byron.evaluator.PythonEvaluator(ones, strip_phenotypes=True)
byron.rrandom.seed(seed)
population = byron.ea.simple_ea(top, evaluator, max_generation=8, mu=6, lambda_=4, checkpoint_file=None,
                                max_fitness=999.0)
# the header holds the time of the dump, so it is left out
texts = ''.join(i.dump({'$dump_header': False}) + '\n' + str(i.fitness) + '\n' for i in population.individuals)
print(population.generation, hashlib.sha256(texts.encode()).hexdigest())
'''

HASH_SEEDS = ('0', '1', '2', '3')


def digest(script: Path, seed: int, warmup: str, hash_seed: str) -> str:
    """Runs the child in a new process, and returns its last line."""
    result = subprocess.run(
        [sys.executable, script, str(seed), warmup],
        capture_output=True,
        text=True,
        timeout=600,
        env={'PYTHONHASHSEED': hash_seed, 'PATH': ''} | _passthrough(),
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip().splitlines()[-1]


def _passthrough() -> dict:
    """The environment variables that the child needs to find Byron."""
    import os

    keep = ('HOME', 'PATH', 'VIRTUAL_ENV', 'PYTHONPATH', 'LANG', 'SYSTEMROOT', 'TMPDIR')
    return {k: v for k, v in os.environ.items() if k in keep}


@pytest.mark.avoidable
@pytest.mark.parametrize('seed', [42, 7])
def test_same_seed_same_run_in_every_process(seed: int, tmp_path: Path) -> None:
    """A seeded run ends the same, whatever the hash seed and the addresses."""
    script = tmp_path / 'child.py'
    script.write_text(CHILD)
    results = {
        (warmup, hash_seed): digest(script, seed, warmup, hash_seed)
        for warmup in ('plain', 'warmup')
        for hash_seed in HASH_SEEDS
    }
    generations = {r.split()[0] for r in results.values()}
    assert generations == {'8'}, f"runs stopped at other generations: {results}"
    digests = {r.split()[1] for r in results.values()}
    assert len(digests) == 1, f"seed {seed}: the runs differ: {results}"
