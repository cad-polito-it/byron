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

"""Tests for `byron.sys`."""

from collections.abc import Callable

from rich.console import Console

import byron


def test_operators_table() -> None:
    """One section per kind, headed by its label, one row per operator."""
    console = Console(record=True, width=200)
    table = byron.sys.operators_table(console)
    ops = byron.sys.get_operators()
    labels = ['Initializers', 'Mutations', 'Crossovers']
    cells = list(table.columns[0].cells)
    assert [c for c in cells if c in labels] == labels
    names = [c.strip() for c in cells if c not in labels]
    assert sorted(names) == sorted(o.__name__ for o in ops)
    assert table.row_count == len(ops) + len(labels)
    # each group ends with a section line
    assert sum(r.end_section for r in table.rows) == len(labels)
    notes = list(table.columns[-1].cells)
    assert all(n in ('', '😱') for n in notes)
    text = console.export_text()
    assert "Genetic Operators" in text
    assert all(n in text for n in names)


def _row(op: Callable, calls: int, aborts: int, offspring: int, successes: int, failures: int) -> list[str]:
    """The cells of the row of `op` in the table, with the given counters."""
    data = {'calls': calls, 'aborts': aborts, 'offspring': offspring, 'successes': successes, 'failures': failures}
    saved = op.stats.to_json()
    try:
        op.stats.from_json(data)
        table = byron.sys.operators_table(Console(record=True, width=200))
    finally:
        op.stats.from_json(saved)
    row = list(table.columns[0].cells).index(op.__name__)
    return [list(c.cells)[row] for c in table.columns]


def test_operators_table_notes() -> None:
    """😱 if every call aborted, nothing otherwise."""
    ops = byron.sys.get_operators()
    mutation = next(o for o in ops if o.num_parents == 1)
    assert _row(mutation, 10, 10, 0, 0, 0)[-1] == '😱'
    assert _row(mutation, 10, 0, 10, 0, 10)[-1] == ''
    assert _row(mutation, 0, 0, 0, 0, 0)[-1] == ''


def test_operators_table_percentages() -> None:
    """Rates in %, red at worst; successes are full green at 50%."""
    ops = byron.sys.get_operators()
    mutation = next(o for o in ops if o.num_parents == 1)
    _, calls, aborts, offspring, successes, failures, _ = _row(mutation, 1_000, 1_000, 0, 0, 0)
    assert (calls, offspring) == ('1,000', '0')
    assert aborts == '[#d90000]100.0%[/]'
    assert successes == failures == '–'
    _, _, aborts, _, successes, failures, _ = _row(mutation, 3, 0, 3, 2, 1)
    assert aborts == '[#00d900]0.0%[/]'
    assert successes == '[#00d900]66.7%[/]'
    assert failures.endswith(']33.3%[/]')
    _, _, _, _, successes, failures, _ = _row(mutation, 4, 0, 4, 0, 4)
    assert (successes, failures) == ('[#d90000]0.0%[/]', '[#d90000]100.0%[/]')
    initializer = next(o for o in ops if o.num_parents is None)
    _, _, _, _, successes, failures, _ = _row(initializer, 10, 0, 10, 0, 0)
    assert successes == failures == ''
