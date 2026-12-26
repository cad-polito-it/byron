###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a2 "Don Juan"         #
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

"""The status of Byron: registered operators, fitness functions and run state.

Mostly useful in interactive environments such as a Jupyter Notebook.
"""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = [
    'REGISTERED',
    'get_operators',
    'operators_log',
    'operators_stats',
    'state_from_json',
    'state_to_json',
]

from collections.abc import Callable, Iterable, Iterator
from itertools import groupby
from pprint import pformat
from typing import Any

from rich import box
from rich.console import Console
from rich.table import Table

import byron.operators  # noqa: F401
from byron import logging as byron_logging
from byron import registry
from byron.classes.ids import IDS

# NOTE: get_operators() scans this module globals, star-imports are deliberate
from byron.global_symbols import GENETIC_OPERATOR, PARANOIA_SYSTEM_ERROR
from byron.randy import rrandom


class View:
    """A read-only, sorted view of a dictionary."""

    def __init__(self, data: dict) -> None:
        try:
            self._data = dict(sorted(data.items()))
        except TypeError:
            self._data = dict(sorted(data.items(), key=lambda k: str(k)))

    def __iter__(self) -> Iterator[Any]:
        return iter(self._data)

    def __getitem__(self, item: Any) -> Any:
        if item not in self._data:
            raise KeyError(item)
        return self._data[item]

    def __repr__(self) -> str:
        return "⟦" + pformat(self._data)[1:-1] + "⟧"

    def __str__(self) -> str:
        return "⟦" + ", ".join(k for k in self._data.keys()) + "⟧"

    def items(self) -> tuple[tuple[Any, Any], ...]:
        """The pairs (key, value) of the view."""
        return tuple(self._data.items())

    def keys(self) -> tuple[Any, ...]:
        """The keys of the view."""
        return tuple(self._data.keys())

    def values(self) -> tuple[Any, ...]:
        """The values of the view."""
        return tuple(self._data.values())


class Registered:
    """The genetic operators and fitness functions registered in Byron."""

    def __init__(self) -> None:
        pass

    @property
    def genetic_operators(self) -> View:
        """Shows all the genetic operators, built-in and registered."""
        return View({op.__name__: op for op in get_operators()})

    @property
    def fitness_functions(self) -> View:
        """Shows all the registered fitness functions."""
        return View({f.__name__: f for f in registry.FITNESS_FUNCTIONS.values()})

    def show(self, target: Any) -> None:
        """Gives some information about a byron object.

        The name (string) of a genetic operator or of a fitness function can
        be used instead of the target.
        """

        if isinstance(target, str):
            known = {o.__name__: o for o in [*get_operators(), *registry.FITNESS_FUNCTIONS.values()]}
            if target not in known:
                raise KeyError(target)
            target = known[target]

        if hasattr(target, '_byron_') and target.type == GENETIC_OPERATOR:
            print(f"Genetic operator: {target}")
            print(f"  {target.stats}")
        else:
            print(f"Python object: {type(target)}")


def get_operators() -> list:
    """Lists the genetic operators, in the order of their registration.

    The built-in operators come first, in the order they are defined, which
    the EAs draw from, so their order must not change (it would change seeded
    results). Then come the operators registered with `genetic_operator`
    elsewhere, e.g., in a user script. The order does not depend on the
    `__all__` of the modules, which are sorted.
    """
    # NOTE[GX]: list the operators in the order of registration, not of the
    # star imports, so that the `__all__` can be sorted (22-dec-2026)
    return list(registry.GENETIC_OPERATORS.values())


def state_to_json() -> dict:
    """The state of the process, as JSON-able data, to resume a run.

    It holds the random generator, the counters of the ids (`IDS`), and the
    statistics of the operators. Nothing in it belongs to a population: a
    checkpoint saves it with the population, under `state`.
    """
    # NOTE[GX]: the state of the process in one place, not in Population
    # (17-dec-2026)
    return {
        'rrandom': rrandom.to_json(),
        'counters': IDS.to_json(),
        'operators': {registry.operator_key(op): op.stats.to_json() for op in get_operators()},
    }


def state_from_json(state: dict, *, nodes: Iterable[int] = (), individuals: Iterable[int] = ()) -> None:
    """Restores the state of the process saved by `state_to_json`.

    The counters of the ids always move past the saved values and past the
    ids already in use, `nodes` and `individuals`, so that new ids never
    collide with the loaded ones; they never move back. The random generator
    and the statistics of the operators are restored only if `state` holds
    them.

    Parameters
    ----------
    state
        The data saved by `state_to_json`, possibly partial.
    nodes
        The ids of the nodes in use, e.g. those of the loaded individuals.
    individuals
        The ids of the individuals in use.
    """
    IDS.from_json(state.get('counters', dict()))
    IDS.advance('node', max(nodes, default=0))
    IDS.advance('individual', max(individuals, default=0))
    if 'rrandom' in state:
        rrandom.from_json(state['rrandom'])
    saved = state.get('operators', dict())
    for key, op in registry.match_operators(saved, get_operators()).items():
        op.stats.from_json(saved[key])


def operators_log() -> None:
    """Logs the statistics of the genetic operators."""
    all_ops = sorted(
        get_operators(),
        key=lambda o: (o.num_parents if o.num_parents is not None else -1, o.__name__),
    )

    descr = {None: 'init', 1: 'mut', 2: 'xover'}

    byron_logging.info("[b]GENETIC OPERATORS[/b]")
    for op in all_ops:
        # NOTE[GX]: fix M24, operators with 0 or 3+ parents have no label
        # (24-dec-2026)
        name = f'{op.__name__} ({descr.get(op.num_parents, f"{op.num_parents} parents")})'
        byron_logging.info("[blue]*[/blue] %s: %s", format(name, '.<50s'), op.stats)


def operators_stats(console: Console | None = None) -> None:
    """Prints the genetic operators and their statistics as a Rich table.

    It returns nothing, so that a notebook does not show the table twice,
    once printed and once as the value of the cell.

    Parameters
    ----------
    console : Console, optional
        The Rich console to print to; a new one on standard output if None.
    """
    # NOTE[GX]: was operators_table, which returned the table too, shown twice
    # in a notebook (20-dec-2026)
    (console or Console()).print(_operators_table())


def _operators_table() -> Table:
    """The genetic operators and their statistics, as a Rich table.

    The alternative to `operators_log`: one section per kind of operator
    (initializers, mutations, crossovers), each headed by its label and
    sorted by name. Rows of operators never called, or that always aborted, are
    grayed out and in italics. Aborts are a percentage of the calls, successes
    and failures of the offspring. All is black, except warnings (dark yellow)
    and problems (red): aborts and failures are red above 99% and yellow above
    90%, successes red below 1% and yellow below 10%.
    Initializers have no parents to beat, so their successes and failures are
    blank. A percentage of nothing is a dash.

    Returns
    -------
    Table
        The table, for `operators_stats`.
    """
    all_ops = sorted(
        get_operators(),
        key=lambda o: (o.num_parents if o.num_parents is not None else -1, o.__name__),
    )
    descr = {
        None: "Initializers (0 parents)",
        1: "Mutations (1 parent)",
        2: "Crossovers (2+ parents)",
    }

    def percent(
        part: int, whole: int, red: Callable[[float], bool], yellow: Callable[[float], bool], gray: bool = False
    ) -> str:
        """Formats a percentage, colored when it is a problem or a warning."""
        # black unless a problem (red) or a warning (dark yellow); no color
        # on a grayed row, which is dimmed as a whole
        if not whole:
            return '–'
        fraction = part / whole
        color = '' if gray else 'red' if red(fraction) else '#b58900' if yellow(fraction) else ''
        text = f'{100 * fraction:.1f}%'
        return f'[{color}]{text}[/]' if color else text

    table = Table(title="Genetic Operators", title_style='bold', box=box.SQUARE)
    # names stay whole: the numeric columns shrink on narrow terminals instead
    width = max((len(o.__name__) for o in all_ops), default=0)
    table.add_column("Operator", no_wrap=True, min_width=width)
    for header in ("Calls", "Aborts", "Offspring", "Successes", "Failures"):
        # percentages are never cut: '100.0%' is 6 characters
        table.add_column(
            header,
            justify='right',
            min_width=6 if header in ("Aborts", "Successes", "Failures") else None,
        )

    # all_ops is sorted by number of parents, so each kind is one run
    for num_parents, group in groupby(all_ops, key=lambda o: o.num_parents):
        # unknown arities get a generic label instead of a KeyError
        label = descr.get(num_parents, f"{num_parents}-parent operators")
        table.add_row(label, style='bold')
        for op in group:
            s = op.stats
            initializer = op.num_parents is None
            # NOTE[GX]: gray out, in italics, the operators that never gave
            # offspring, and warn from 90% of aborts or failures (22-dec-2026)
            always_aborts = s.calls > 0 and s.aborts == s.calls
            table.add_row(
                op.__name__,
                f'{s.calls:,}',
                percent(s.aborts, s.calls, lambda f: f > 0.99, lambda f: f > 0.9, always_aborts),
                f'{s.offspring:,}',
                '' if initializer else percent(s.successes, s.offspring, lambda f: f < 0.01, lambda f: f < 0.1),
                '' if initializer else percent(s.failures, s.offspring, lambda f: f > 0.99, lambda f: f > 0.9),
                style=None if s.calls and not always_aborts else 'dim italic',
            )
        table.add_section()

    return table


assert "REGISTERED" not in globals(), f"{PARANOIA_SYSTEM_ERROR}: REGISTERED already initialized."
REGISTERED = Registered()
assert "REGISTERED" in globals(), f"{PARANOIA_SYSTEM_ERROR}: REGISTERED not initialized."
