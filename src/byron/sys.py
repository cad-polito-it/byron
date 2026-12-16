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
# v1 / August 2023 / Squillero (GX)

"""Information about the current system.
Mostly useful in interactive environments such as a Jupyter Notebook.
"""

__all__ = ['SYSINFO', 'get_operators', 'log_operators', 'operators_table']

import inspect
from collections.abc import Callable
from colorsys import hsv_to_rgb
from itertools import groupby
from pprint import pformat

from rich.console import Console
from rich.table import Table

from byron import logging as byron_logging

# NOTE: get_operators() scans this module globals, star-imports are deliberate
from byron.global_symbols import *
from byron.operators import *


class View:
    def __init__(self, data: dict):
        try:
            self._data = dict(sorted(data.items()))
        except TypeError:
            self._data = dict(sorted(data.items(), key=lambda k: str(k)))

    def __iter__(self):
        return iter(self._data)

    def __getitem__(self, item):
        if item not in self._data:
            raise KeyError(item)
        return self._data[item]

    def __repr__(self):
        return "⟦" + pformat(self._data)[1:-1] + "⟧"

    def __str__(self):
        return "⟦" + ", ".join(k for k in self._data.keys()) + "⟧"

    def items(self):
        return tuple(self._data.items())

    def keys(self):
        return tuple(self._data.keys())

    def values(self):
        return tuple(self._data.values())


class SysInfo:
    def __init__(self):
        pass

    @property
    def genetic_operators(self):
        """Shows all genetic operators available in the current namespace"""
        ops = dict()
        snapshot = inspect.currentframe().f_globals
        for k, v in snapshot.items():
            if hasattr(v, '_byron_') and v.type == GENETIC_OPERATOR:
                ops[k] = v
        return View(ops)

    @property
    def fitness_functions(self):
        """Shows all fitness functions available in the current namespace"""
        ops = dict()
        snapshot = inspect.currentframe().f_globals
        for k, v in snapshot.items():
            if hasattr(v, '_byron_') and v.type == FITNESS_FUNCTION:
                ops[k] = v
        return View(ops)

    def show(self, object):
        """Gives some information about a byron object.

        The name (string) can be used instead of the object.
        """

        if isinstance(object, str):
            if object not in inspect.currentframe().f_globals:
                raise KeyError(object)
            object = inspect.currentframe().f_globals[object]

        if hasattr(object, '_byron_') and object.type == GENETIC_OPERATOR:
            print(f"Genetic operator: {object}")
            print(f"  {object.stats}")
        else:
            print(f"Python object: {type(object)}")


def get_operators():
    snapshot = inspect.currentframe().f_globals
    return [o for o in snapshot.values() if hasattr(o, '_byron_') and o.type == GENETIC_OPERATOR]


def log_operators():
    all_ops = sorted(get_operators(), key=lambda o: (o.num_parents if o.num_parents is not None else -1, o.__name__))

    descr = {None: 'init', 1: 'mut', 2: 'xover'}

    byron_logging.info("[b]GENETIC OPERATORS[/b]")
    for op in all_ops:
        name = f'{op.__name__} ({descr[op.num_parents]})'
        byron_logging.info("[blue]*[/blue] %s: %s", format(name, '.<50s'), op.stats)


def operators_table(console: Console | None = None) -> Table:
    """Prints the genetic operators and their statistics as a Rich table.

    The alternative to `log_operators`: one section per kind of operator
    (initializers, mutations, crossovers), each headed by its label and
    sorted by name. Rows of operators never called are dimmed. Aborts are a
    percentage of the calls, successes and failures of the offspring, each
    colored from red to green: red is 100% aborts or failures, or no
    successes; green is no aborts or failures, or 50% successes and more.
    Initializers have no parents to beat, so their successes and failures are
    blank. A percentage of nothing is a dash. The note is 😱 when every call
    aborted.

    Parameters
    ----------
    console : Console, optional
        The Rich console to print to; a new one on standard output if None.

    Returns
    -------
    Table
        The table printed.
    """
    all_ops = sorted(get_operators(), key=lambda o: (o.num_parents if o.num_parents is not None else -1, o.__name__))
    descr = {None: "Initializers", 1: "Mutations", 2: "Crossovers"}

    def note(op: Callable) -> str:
        s = op.stats
        return '😱' if s.calls and s.calls == s.aborts else ''

    def percent(part: int, whole: int, best: float) -> str:
        # best: the fraction shown full green; 0 for aborts and failures
        if not whole:
            return '–'
        fraction = part / whole
        # how good the fraction is, 0 (red) to 1 (green), clamped
        score = min(fraction / best, 1.0) if best else 1.0 - fraction
        # hue from 0° (red) through yellow to 120° (green); not too bright,
        # so yellow stays readable on light backgrounds
        r, g, b = (round(255 * c) for c in hsv_to_rgb(score / 3, 1.0, 0.85))
        return f'[#{r:02x}{g:02x}{b:02x}]{100 * fraction:.1f}%[/]'

    # no outer border, so that the table fits in 80 columns
    table = Table(title="Genetic Operators", title_style='bold', show_edge=False)
    # names stay whole: the numeric columns shrink on narrow terminals instead
    width = max((len(o.__name__) for o in all_ops), default=0)
    table.add_column("Operator", no_wrap=True, min_width=width)
    for header in ("Calls", "Aborts", "Offspring", "Successes", "Failures"):
        # percentages are never cut: '100.0%' is 6 characters
        table.add_column(
            header, justify='right', min_width=6 if header in ("Aborts", "Successes", "Failures") else None
        )
    table.add_column("Note", justify='center', no_wrap=True)

    # all_ops is sorted by number of parents, so each kind is one run
    for num_parents, group in groupby(all_ops, key=lambda o: o.num_parents):
        # unknown arities get a generic label instead of a KeyError
        label = descr.get(num_parents, f"{num_parents}-parent operators")
        table.add_row(label, style='bold blue')
        for op in group:
            s = op.stats
            initializer = op.num_parents is None
            table.add_row(
                op.__name__,
                f'{s.calls:,}',
                percent(s.aborts, s.calls, 0),
                f'{s.offspring:,}',
                '' if initializer else percent(s.successes, s.offspring, 0.5),
                '' if initializer else percent(s.failures, s.offspring, 0),
                note(op),
                style=None if s.calls else 'dim',
            )
        table.add_section()

    (console or Console()).print(table)
    return table


assert "SYSINFO" not in globals(), f"{PARANOIA_SYSTEM_ERROR}: SYSINFO already initialized."
SYSINFO = SysInfo()
assert "SYSINFO" in globals(), f"{PARANOIA_SYSTEM_ERROR}: SYSINFO not initialized."
