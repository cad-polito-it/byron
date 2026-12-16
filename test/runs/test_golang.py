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

"""Smoke test for the Go example in `examples/golang`."""

import importlib.util
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import byron
from byron.operators.initializers import random_individual

EXAMPLE_DIR = Path(__file__).resolve().parents[2] / 'examples' / 'golang'
NUM_INDIVIDUALS = 20


@pytest.mark.avoidable
@pytest.mark.skipif(shutil.which('go') is None, reason="needs the Go toolchain")
@pytest.mark.filterwarnings("ignore:::byron")
def test_golang_individuals_compile(tmp_path: Path) -> None:
    """Random individuals of the Go grammar compile, and run.

    A program either prints a fitness, overflows its stack when a helper
    function recurses without end, or times out after 1 second: no other
    failure is expected. In some programs, helper functions call helper
    functions.
    """
    spec = importlib.util.spec_from_file_location('golang', EXAMPLE_DIR / 'golang.py')
    golang = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(golang)
    top_frame = golang.framework()
    shutil.copy(EXAMPLE_DIR / 'main.go', tmp_path / 'main.go')

    byron.rrandom.seed(42)
    programs = list()
    for k in range(NUM_INDIVIDUALS):
        programs.append(random_individual(top_frame=top_frame)[0].dump())
        (tmp_path / 'onemax.go').write_text(programs[-1])
        build = subprocess.run(
            ['go', 'build', '-o', 'onemax', 'onemax.go', 'main.go'], cwd=tmp_path, capture_output=True, text=True
        )
        assert build.returncode == 0, f"individual {k}: {build.stderr}"
        result = subprocess.run([tmp_path / 'onemax'], cwd=tmp_path, capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            assert 0 <= int(result.stdout) <= 64
        else:
            assert 'stack overflow' in result.stderr or 'timed out' in result.stderr, f"individual {k}: {result.stderr}"
    # 'foo = nNN(foo)' appears only in helper functions
    assert any(re.search(r'^\t+foo = n\d+\(foo\)$', p, re.M) for p in programs), "no call between helpers"


@pytest.mark.avoidable
@pytest.mark.skipif(shutil.which('go') is None, reason="needs the Go toolchain")
def test_golang_evolution_creates_subroutines(tmp_path: Path) -> None:
    """A short run of `onemax-go.py` creates at least two different subroutines.

    The calls reference their subroutines with `creative_zeal`, so the
    evolution must create new ones, each a separate tree of the genome.
    """
    result = subprocess.run(
        [sys.executable, EXAMPLE_DIR / 'onemax-go.py', '-g', '2', '--mu', '10', '--lambda', '5', '-o', tmp_path, '-q'],
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert result.returncode == 0, result.stderr
    programs = [f.read_text() for f in tmp_path.glob('final-individual_*.go')]
    assert len(programs) == 10
    # the body of each 'func nNN(foo uint64) uint64 { ... }' in each program
    subroutines = [set(re.findall(r'^func n\d+\(foo uint64\) uint64 \{\n(.*?)^\}', p, re.M | re.S)) for p in programs]
    assert max(len(s) for s in subroutines) >= 2, "no program has two different subroutines"
