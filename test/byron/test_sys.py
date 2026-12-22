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
    kinds = ('Initializers', 'Mutations', 'Crossovers')
    cells = list(table.columns[0].cells)
    # the text of a label (e.g., the parents) is free: only the kind matters
    labels = [c for c in cells if c.startswith(kinds)]
    assert [c.split()[0] for c in labels] == list(kinds)
    names = [c.strip() for c in cells if c not in labels]
    assert sorted(names) == sorted(o.__name__ for o in ops)
    assert table.row_count == len(ops) + len(labels)
    # each group ends with a section line
    assert sum(r.end_section for r in table.rows) == len(labels)
    text = console.export_text()
    assert "Genetic Operators" in text
    assert all(n in text for n in names)


def _row(op: Callable, calls: int, aborts: int, offspring: int, successes: int, failures: int) -> list[str]:
    """The cells of the row of `op` in the table, with the given counters."""
    return _row_and_style(op, calls, aborts, offspring, successes, failures)[0]


def _row_and_style(
    op: Callable, calls: int, aborts: int, offspring: int, successes: int, failures: int
) -> tuple[list[str], str | None]:
    """The cells and the style of the row of `op`, with the given counters."""
    data = {'calls': calls, 'aborts': aborts, 'offspring': offspring, 'successes': successes, 'failures': failures}
    saved = op.stats.to_json()
    try:
        op.stats.from_json(data)
        table = byron.sys._operators_table()
    finally:
        op.stats.from_json(saved)
    row = list(table.columns[0].cells).index(op.__name__)
    return [list(c.cells)[row] for c in table.columns], table.rows[row].style


def test_operators_table_percentages() -> None:
    """Rates in %, black unless a warning (yellow) or a problem (red)."""
    ops = byron.sys.get_operators()
    mutation = next(o for o in ops if o.num_parents == 1)
    _, calls, aborts, offspring, successes, failures = _row(mutation, 1_000, 1_000, 0, 0, 0)
    assert (calls, offspring) == ('1,000', '0')
    # an operator that always aborts is grayed out, not red
    assert aborts == '100.0%'
    assert successes == failures == '–'
    assert _row_and_style(mutation, 1_000, 1_000, 0, 0, 0)[1] == 'dim'
    assert _row_and_style(mutation, 1_000, 999, 1, 0, 0)[1] is None
    _, _, aborts, _, _, _ = _row(mutation, 1_000, 995, 5, 0, 0)
    assert aborts == '[red]99.5%[/]'
    _, _, aborts, _, _, _ = _row(mutation, 100, 11, 89, 0, 0)
    assert aborts == '[#b58900]11.0%[/]'
    _, _, aborts, _, _, _ = _row(mutation, 100, 10, 90, 0, 0)
    assert aborts == '10.0%'
    _, _, _, _, _, failures = _row(mutation, 100, 0, 100, 0, 11)
    assert failures == '[#b58900]11.0%[/]'
    _, _, _, _, _, failures = _row(mutation, 100, 0, 100, 0, 10)
    assert failures == '10.0%'
    _, _, aborts, _, successes, failures = _row(mutation, 3, 0, 3, 2, 1)
    assert (aborts, successes, failures) == ('0.0%', '66.7%', '[#b58900]33.3%[/]')
    _, _, aborts, _, successes, failures = _row(mutation, 100, 91, 10, 5, 0)
    assert (aborts, successes, failures) == ('[#b58900]91.0%[/]', '50.0%', '0.0%')
    _, _, _, _, successes, failures = _row(mutation, 100, 0, 100, 5, 95)
    assert (successes, failures) == ('[#b58900]5.0%[/]', '[#b58900]95.0%[/]')
    _, _, _, _, successes, failures = _row(mutation, 4, 0, 4, 0, 4)
    assert (successes, failures) == ('[red]0.0%[/]', '[red]100.0%[/]')
    initializer = next(o for o in ops if o.num_parents is None)
    _, _, _, _, successes, failures = _row(initializer, 10, 0, 10, 0, 0)
    assert successes == failures == ''
