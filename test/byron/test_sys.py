# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for `byron.sys`."""

from collections.abc import Callable

from rich.console import Console

import byron


def test_operators_table() -> None:
    """One section per kind, headed by its label, one row per operator."""
    console = Console(record=True, width=200)
    assert byron.sys.operators_stats(console) is None  # shown once in notebooks
    table = byron.sys._operators_table()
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
        table = byron.sys._operators_table()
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
