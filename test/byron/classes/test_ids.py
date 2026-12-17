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

"""Tests for `IdCounters`, the counters of the ids of the process."""

import re
import subprocess
import sys
import threading

import pytest

import byron
from byron.classes.ids import IDS, IdCounters
from byron.classes.jsonable import SerializationError


def test_keys_are_independent() -> None:
    counters = IdCounters()
    assert [counters.next('node'), counters.next('node'), counters.next('individual')] == [1, 2, 1]
    assert (counters.last('node'), counters.last('individual'), counters.last('parameter')) == (2, 1, 0)


def test_advance_never_goes_back() -> None:
    counters = IdCounters()
    counters.advance('node', 10)
    counters.advance('node', 3)
    assert counters.last('node') == 10
    assert counters.next('node') == 11


def test_json_holds_only_the_persistent_keys() -> None:
    counters = IdCounters()
    for key in ['node', 'parameter', 'individual', 'selement', 'name:Frame#']:
        counters.next(key)
    assert counters.to_json() == {'node': 1, 'parameter': 1, 'individual': 1}
    restored = IdCounters()
    restored.advance('node', 5)
    restored.from_json({'node': 2, 'individual': 7, 'unknown': 99})
    assert restored.to_json() == {'node': 5, 'parameter': 0, 'individual': 7}
    with pytest.raises(SerializationError):
        restored.from_json({'node': 'many'})


def test_threads_get_unique_ids() -> None:
    counters = IdCounters()
    ids: list[int] = list()

    def draw() -> None:
        ids.extend(counters.next('node') for _ in range(1_000))

    threads = [threading.Thread(target=draw) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert sorted(ids) == list(range(1, 8_001))


def test_ids_come_from_the_process_counters() -> None:
    node, key, individual = IDS.last('node'), IDS.last('parameter'), IDS.last('individual')
    assert byron.classes.node.Node() == node + 1
    assert byron.f.integer_parameter(0, 10)().key == key + 1
    frame = byron.f.sequence([byron.f.macro('nop')])
    assert byron.classes.individual.Individual(frame).id == individual + 1
    first, second = byron.f.sequence([byron.f.macro('a')]), byron.f.sequence([byron.f.macro('b')])
    assert re.fullmatch(r'⎨\w+\$\d+⎬', first.BYRON_CLASS_ID) and first.BYRON_CLASS_ID != second.BYRON_CLASS_ID


GRAMMAR = """
import byron
f = byron.f
var = f.macro('{v}', v=f.choice_parameter(['x', 'y']))
top = f.sequence([f.bunch([var, f.macro('nop')], size=(1, 4))])
print(top.BYRON_CLASS_ID, top.BYRON_CLASS_NAME, var.BYRON_CLASS_ID)
"""


def test_class_ids_are_the_same_in_every_process() -> None:
    runs = [
        subprocess.run([sys.executable, '-c', GRAMMAR], capture_output=True, text=True, check=True) for _ in range(2)
    ]
    lines = [r.stdout.strip().splitlines()[-1] for r in runs]
    assert lines[0] == lines[1]
    assert 'uuid' not in lines[0] and re.search(r'\$\d+⎬', lines[0])
