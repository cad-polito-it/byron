# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for `byron.status`."""

from collections.abc import Callable

import pytest
from rich.console import Console

import byron


def test_operators_table() -> None:
    """One section per kind, headed by its label, one row per operator."""
    console = Console(record=True, width=200)
    assert byron.status.operators_stats(console) is None  # shown once in notebooks
    table = byron.status._operators_table()
    ops = byron.status.get_operators()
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
    assert 'Genetic Operators' in text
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
        table = byron.status._operators_table()
    finally:
        op.stats.from_json(saved)
    row = list(table.columns[0].cells).index(op.__name__)
    return [list(c.cells)[row] for c in table.columns], table.rows[row].style


def test_operators_table_percentages() -> None:
    """Rates in %, black unless a warning (yellow) or a problem (red)."""
    ops = byron.status.get_operators()
    mutation = next(o for o in ops if o.num_parents == 1)
    _, calls, aborts, offspring, successes, failures = _row(mutation, 1_000, 1_000, 0, 0, 0)
    assert (calls, offspring) == ('1,000', '0')
    # an operator that always aborts is grayed out, not red
    assert aborts == '100.0%'
    assert successes == failures == '–'
    assert _row_and_style(mutation, 1_000, 1_000, 0, 0, 0)[1] == 'dim italic'
    assert _row_and_style(mutation, 1_000, 999, 1, 0, 0)[1] is None
    _, _, aborts, _, _, _ = _row(mutation, 1_000, 995, 5, 0, 0)
    assert aborts == '[red]99.5%[/]'
    _, _, aborts, _, _, _ = _row(mutation, 100, 91, 9, 0, 0)
    assert aborts == '[#b58900]91.0%[/]'
    _, _, aborts, _, _, _ = _row(mutation, 100, 90, 10, 0, 0)
    assert aborts == '90.0%'
    _, _, _, _, _, failures = _row(mutation, 100, 0, 100, 0, 91)
    assert failures == '[#b58900]91.0%[/]'
    _, _, _, _, _, failures = _row(mutation, 100, 0, 100, 0, 90)
    assert failures == '90.0%'
    _, _, aborts, _, successes, failures = _row(mutation, 3, 0, 3, 2, 1)
    assert (aborts, successes, failures) == ('0.0%', '66.7%', '33.3%')
    _, _, aborts, _, successes, failures = _row(mutation, 100, 91, 10, 5, 0)
    assert (aborts, successes, failures) == ('[#b58900]91.0%[/]', '50.0%', '0.0%')
    _, _, _, _, successes, failures = _row(mutation, 100, 0, 100, 5, 95)
    assert (successes, failures) == ('[#b58900]5.0%[/]', '[#b58900]95.0%[/]')
    _, _, _, _, successes, failures = _row(mutation, 4, 0, 4, 0, 4)
    assert (successes, failures) == ('[red]0.0%[/]', '[red]100.0%[/]')
    initializer = next(o for o in ops if o.num_parents is None)
    _, _, _, _, successes, failures = _row(initializer, 10, 0, 10, 0, 0)
    assert successes == failures == ''


def test_operators_log_labels_any_number_of_parents(
    caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Known bug M24: operators with 0 or 3+ parents used to raise KeyError."""
    import byron
    from byron import status as byron_status

    class FakeOperator:
        """A stand-in for a genetic operator, with a name and its parents."""

        def __init__(self, name: str, num_parents: int | None) -> None:
            self.__name__, self.num_parents, self.stats = name, num_parents, 'stats'

    fakes = [FakeOperator('zero', 0), FakeOperator('three', 3), FakeOperator('init', None)]
    # a stub, not a registered operator: the EAs would draw it in later tests
    monkeypatch.setattr(byron_status, 'get_operators', lambda: fakes)
    byron.logging.set_level('INFO')
    caplog.set_level('INFO', logger='byron')
    byron_status.operators_log()
    text = '\n'.join(r.getMessage() for r in caplog.records)
    assert 'zero (0 parents)' in text and 'three (3 parents)' in text and 'init (init)' in text
