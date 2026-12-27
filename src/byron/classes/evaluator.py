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
# v1.1 / December 2026 / Claude Code (CC)

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = [
    'EvaluatorABC',
    'MakefileEvaluator',
    'ParallelScriptEvaluator',
    'PythonEvaluator',
    'ScriptEvaluator',
]

import os
import re
import statistics
import subprocess
import tempfile
import time
import warnings
from abc import ABC, abstractmethod
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any

from byron.global_symbols import joblib_available, scipy_available

if joblib_available:
    import joblib
if scipy_available:
    import numpy
    import scipy.stats

from rich import box
from rich.console import Console
from rich.table import Table

from byron import logging as byron_logging
from byron.classes.fitness import FitnessABC
from byron.classes.population import Population
from byron.fitness import make_fitness
from byron.global_symbols import (
    FITNESS_FUNCTION,
    PARANOIA_SYSTEM_ERROR,
    PARANOIA_TYPE_ERROR,
    joblib_available,
    scipy_available,
)
from byron.registry import get_byron_type
from byron.user_messages import check_value_range

# the header written by MacroZero (see its TEXT), whatever the comment token,
# the version and the date
_HEADER = re.compile(r'.*Automagically written by Byron v\S+ on \S+ at \S+\s*')

# the seed of the generator that bootstraps the evaluation times, see
# EvaluatorABC._time_interval; it is not Randy's, so that the statistics
# never change the run
_STATS_SEED = 42


def _format_seconds(seconds: float) -> str:
    """Formats a time with two decimals, in the unit that fits it.

    Parameters
    ----------
    seconds
        The time, in seconds

    Returns
    -------
    str
        E.g., ``'2.41 µs'``, ``'13.50 ms'``, ``'1.25 s'``, ``'3.00 min'``;
        the unit is the largest in which the time is at least one.
    """
    # NOTE[GX]: units chosen by magnitude, for the statistics tables
    # (21-dec-2026)
    for unit, size in (('h', 3600.0), ('min', 60.0), ('s', 1.0), ('ms', 1e-3), ('µs', 1e-6)):
        if abs(seconds) >= size:
            return f'{seconds / size:.2f} {unit}'
    return f'{seconds / 1e-9:.2f} ns'


def _fitness_value(fitness: FitnessABC) -> float | None:
    """The number that stands for a fitness in the statistics.

    Parameters
    ----------
    fitness
        The fitness of an evaluated individual

    Returns
    -------
    float | None
        The value of a numeric fitness; the first component (the most
        important one) of a vector, recursively; ``None`` if there is no
        number to take.
    """
    while not isinstance(fitness, (int, float)):
        # vectors are iterable, and their first component is the main goal
        first = next(iter(fitness), None) if hasattr(fitness, '__iter__') else None
        if first is None:
            return None
        fitness = first
    return float(fitness)


def _without_header(raw_dump: str) -> str:
    """Returns the dump without its first line, if it is the header."""
    first, _, rest = raw_dump.partition('\n')
    return rest if _HEADER.fullmatch(first) else raw_dump


@dataclass(kw_only=True, slots=True)
class DebugInfo:
    """Outcome of a single run of an external command.

    Attributes
    ----------
    cmdline
        The command line, as executed.
    stdout
        Captured standard output.
    stderr
        Captured standard error.
    returncode
        Exit code, `None` if the command timed out.
    cwd
        Working directory of the command. For the evaluators that run each
        individual in a temporary directory (`MakefileEvaluator` and
        `ParallelScriptEvaluator`), it no longer exists when the command is
        over.
    elapsed
        Wall-clock seconds taken by the command.
    """

    cmdline: str
    stdout: str
    stderr: str
    returncode: int | None  # None if the command timed out
    cwd: str
    elapsed: float = 0.0  # wall-clock seconds of the command


def _run(command: Sequence[str], *, cwd: str | None, timeout: int | None) -> DebugInfo:
    """Runs an external command and tells what it did.

    A non-zero exit status or a timeout is reported, never raised: the
    caller decides what a failed evaluation is worth (see `_failure`).
    """
    start = time.perf_counter()
    try:
        result = subprocess.run(
            list(command),
            cwd=cwd,
            shell=False,
            check=False,
            # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
            encoding='utf-8',
            errors='replace',
            timeout=timeout,
            capture_output=True,
        )
        returncode, stdout, stderr = result.returncode, result.stdout or '', result.stderr or ''
    except subprocess.TimeoutExpired:
        returncode, stdout, stderr = None, '', f"timed out after {timeout} seconds"
    return DebugInfo(
        cmdline=' '.join(command),
        stdout=stdout,
        stderr=stderr,
        returncode=returncode,
        cwd=cwd or os.getcwd(),
        elapsed=time.perf_counter() - start,
    )


def _failure(result: DebugInfo) -> str | None:
    """Why an external evaluation failed, or `None` if it did not."""
    if result.returncode is None:
        return result.stderr
    if result.returncode:
        return f"exit status {result.returncode}"
    if not result.stdout.strip():
        return "empty standard output"
    return None


class EvaluatorABC(ABC):
    r"""Base abstract class for Evaluator

    The `Evaluator` classes evaluate individuals in the population without a
    valid fitness value and update them.

    All *evaluators* implement the function `evaluate_population`, that
    evaluates all individuals without a valid fitness and updates them. The
    ``EvaluatorABC`` implements the ``__call__`` method, instances can be used
    as functions to execute the `evaluate_population`.

    >>> evaluator = byron.evaluator.PythonEvaluator(fitness)
    >>> evaluator(population)
    >>> print(evaluator.fitness_calls)

    *   **strip_phenotypes**: In all Evaluators, set option `strip_phenotypes`
        to reduce the phenotype to its bare lines: the header is removed;
        leading and trailing spaces in each line are removed; empty lines are
        ignored; the final newline is removed; the other newlines are kept.
        E.g.:

        | ``; Automagically written by Byron⏎``
        | ``000⏎``
        | ``⏎``
        | ``XX      ⏎``
        | ``111⏎``

        is transformed into the string ``'000\nXX\n111'``

    *   **max_workers**: If the Evaluator supports some form of parallelism, use
        option `max_workers` to set the maximum number of concurrent *workers*
        (threads, processes, or others). If set to ``None`` (the default), then
        a *reasonable* number is used, usually chosen considering the CPU cores
        or other characteristics of the system.

    *   **stats**: Evaluators that record their evaluations (for now,
        `PythonEvaluator` and `ParallelScriptEvaluator`) count them, with
        their failures, fitness values and times;
        ``evaluator.fitness_stats()`` and ``evaluator.time_stats()`` print them
        as tables, the latter with a bootstrap confidence interval of the mean
        time.

    Attributes
    ----------
    fitness_calls
        Number of fitness calls required so far.
    """

    _fitness_calls: int = 0
    _max_workers: int | None = None
    cook: Callable[[str], str]

    def __init__(self, strip_phenotypes: bool = False, max_workers: int | None = None) -> None:
        r"""
        Parameters
        ----------
        strip_phenotypes
            ``True`` to reduce the phenotypes to their bare lines
        max_workers
            Maximum number of concurrent workers (``None`` for a *reasonable*
            number)
        """
        if strip_phenotypes:
            self.cook = EvaluatorABC.strip_phenotypes
        else:
            self.cook = lambda g: g
        assert max_workers is None or check_value_range(max_workers, 1)
        self._max_workers = max_workers
        # statistics, per instance: see _record_evaluation and stats
        self._eval_times: list[float] = list()
        self._eval_failures: int = 0
        self._eval_fitness: list[float] = list()
        self._stats_rng = None

    @abstractmethod
    def evaluate_population(self, population: Population) -> None:
        r"""Evaluates the individuals without a fitness value"""
        raise NotImplementedError

    @property
    def fitness_calls(self) -> int:
        r"""Number of fitness evaluations so far"""
        return self._fitness_calls

    def __call__(self, population: Population) -> None:
        r"""Evaluates the individuals without a fitness value."""
        self.evaluate_population(population)

    def _record_evaluation(self, elapsed: float, failed: bool, fitness: FitnessABC | None = None) -> None:
        """Records one evaluation, its time, whether it failed and its fitness.

        Called by the subclasses, from the main thread only.

        Parameters
        ----------
        elapsed
            Wall-clock seconds of the evaluation
        failed
            ``True`` if the evaluation failed (see `_failure`)
        fitness
            The fitness of the individual, for the statistics of the fitness
            values; ``None`` for a failure, whose fitness is a default, not
            a result
        """
        self._eval_times.append(elapsed)
        self._eval_failures += failed
        if fitness is not None and not failed:
            value = _fitness_value(fitness)
            if value is not None:
                self._eval_fitness.append(value)

    def stats_to_json(self) -> dict:
        """The statistics of the evaluations, as JSON-able data.

        A checkpoint saves them, so that `byron time` and `byron fitness` can
        show the tables of a run that is over.
        """
        # NOTE[GX]: save the statistics of the evaluator in the checkpoint
        # (23-dec-2026)
        return {
            'name': str(self),
            # NOTE[GX]: save the fitness calls too (27-dec-2026)
            'calls': self._fitness_calls,
            'times': list(self._eval_times),
            'failures': self._eval_failures,
            'fitness': list(self._eval_fitness),
        }

    def stats_from_json(self, data: dict) -> None:
        """Restores the statistics saved by `stats_to_json`."""
        self._eval_times = list(data.get('times', ()))
        # an older checkpoint has only the times
        self._fitness_calls = int(data.get('calls', len(self._eval_times)))
        self._eval_failures = int(data.get('failures', 0))
        self._eval_fitness = list(data.get('fitness', ()))

    def _time_interval(self) -> tuple[float, float, float] | None:
        """The mean evaluation time and its 95% confidence interval.

        The interval is bootstrapped (BCa) with `scipy.stats.bootstrap`, on a
        NumPy generator of the evaluator, seeded with `_STATS_SEED` at the
        first call and kept afterwards: two calls resample differently, yet
        the whole sequence is reproducible, and Randy is never touched.

        Returns
        -------
        tuple[float, float, float] | None
            The mean, the lower and the upper bound, in seconds; ``None``
            with fewer than two evaluations, or without scipy.
        """
        if len(self._eval_times) < 2 or not scipy_available:
            return None
        mean = sum(self._eval_times) / len(self._eval_times)
        if min(self._eval_times) == max(self._eval_times):
            # degenerate data: scipy warns and returns NaN
            return mean, mean, mean
        if self._stats_rng is None:
            # NOTE[GX]: numpy.random here, not Randy: the draws only report,
            # and asking for statistics must not change the run (21-dec-2026)
            self._stats_rng = numpy.random.default_rng(_STATS_SEED)
        for method in ('BCa', 'percentile'):
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                ci = scipy.stats.bootstrap(
                    (self._eval_times,),
                    numpy.mean,
                    confidence_level=0.95,
                    method=method,
                    batch=1000,  # bounds the memory of the BCa jackknife
                    rng=self._stats_rng,
                ).confidence_interval
            if not (numpy.isnan(ci.low) or numpy.isnan(ci.high)):
                break
        return mean, float(ci.low), float(ci.high)

    def _fitness_table(self) -> Table:
        """The statistics of the fitness values, as a Rich table.

        One row, never wrapped, with the evaluations (total), the failures
        (red above 99% of the evaluations, dark yellow above 10%), and the
        minimum, the maximum, the mean and the median of the fitness values of
        the evaluations that did not fail (of the first component, for
        vectors).
        A missing value is a dash.

        Returns
        -------
        Table
            The table, for `fitness_stats`.
        """
        n = len(self._eval_times)
        table = Table(title=f'{self}: Fitness', title_style='bold', box=box.SQUARE)
        for header in ("Total", "Failed", "Min", "Max", "Mean", "Median"):
            table.add_column(header, justify='right', no_wrap=True)

        if n:
            fraction = self._eval_failures / n
            color = 'red' if fraction > 0.99 else '#b58900' if fraction > 0.1 else ''
            text = f'{self._eval_failures:,}'
            failed = f'[{color}]{text}[/]' if color else text
        else:
            failed = '–'
        values = self._eval_fitness
        if values:
            # min, max and median are values of the sample: shown as they are
            low, high, median = (f'{f(values):g}' for f in (min, max, statistics.median))
            mean = f'{statistics.fmean(values):.2f}'
        else:
            low = high = mean = median = '–'
        table.add_row(f'{n:,}' if n else '–', failed, low, high, mean, median, style=None if n else 'dim')
        return table

    def _time_table(self) -> Table:
        """The statistics of the evaluation times, as a Rich table.

        One row, never wrapped, with the total time, the mean, the median and
        the 95% confidence interval of the mean (see `_time_interval`), each
        with two decimals
        in the unit that fits it (see `_format_seconds`). A missing value is
        a dash; without scipy, the interval says it needs scipy.

        Returns
        -------
        Table
            The table, for `time_stats`.
        """
        n = len(self._eval_times)
        table = Table(title=f'{self}: Time', title_style='bold', box=box.SQUARE)
        for header in ("Total", "Mean", "Median", "95% CI"):
            table.add_column(header, justify='right', no_wrap=True)

        interval = self._time_interval()
        if interval is not None:
            mean, low, high = interval
            mean_text = _format_seconds(mean)
            ci_text = f'{_format_seconds(low)} – {_format_seconds(high)}'
        elif n:
            # one evaluation is its own mean; no interval without scipy
            mean_text = _format_seconds(sum(self._eval_times) / n)
            ci_text = '–' if scipy_available else '[dim]needs scipy[/]'
        else:
            mean_text, ci_text = '–', '–'
        total = _format_seconds(sum(self._eval_times)) if n else '–'
        median_text = _format_seconds(statistics.median(self._eval_times)) if n else '–'
        table.add_row(total, mean_text, median_text, ci_text, style=None if n else 'dim')
        return table

    def fitness_stats(self, console: Console | None = None) -> None:
        """Prints the statistics of the fitness values as a Rich table.

        See `_fitness_table`. It returns nothing, so that a notebook does not
        show the table twice, once printed and once as the value of the cell.

        Parameters
        ----------
        console : Console, optional
            The Rich console to print to; a new one on standard output if
            None.
        """
        # NOTE[GX]: split from stats, which printed both tables (21-dec-2026)
        (console or Console()).print(self._fitness_table())

    def time_stats(self, console: Console | None = None) -> None:
        """Prints the statistics of the evaluation times as a Rich table.

        See `_time_table`. It returns nothing, so that a notebook does not
        show the table twice, once printed and once as the value of the cell.

        Parameters
        ----------
        console : Console, optional
            The Rich console to print to; a new one on standard output if
            None.
        """
        (console or Console()).print(self._time_table())

    @staticmethod
    def strip_phenotypes(raw_dump: str) -> str:
        r"""Reduces the phenotype to its bare lines.

        The header written by `MacroZero` is removed, if the dump starts with
        it; leading and trailing spaces in each line are removed; empty lines
        are ignored; the final newline is removed; the other newlines are
        kept. See `tokenize` for a single line. E.g.:

        | ``; Automagically written by Byron⏎``
        | ``000⏎``
        | ``⏎``
        | ``XX      ⏎``
        | ``111⏎``

        is transformed into the string ``'000\nXX\n111'``
        """
        # NOTE[GX]: drop the first line only if it is the header, which
        # $dump_header and $stripped may omit (16-dec-2026)
        return '\n'.join(line.strip() for line in _without_header(raw_dump).split('\n') if line.strip())

    @staticmethod
    def tokenize(raw_dump: str) -> str:
        r"""Turns a dump into a single line of tokens, separated by one space.

        The header written by `MacroZero` is removed, if the dump starts with
        it; the rest is split on white space (spaces, tabs and newlines), and
        the tokens are joined with single spaces. E.g.:

        | ``; Automagically written by Byron⏎``
        | ``(  1⏎``
        | ``+⏎``
        | ``x )⏎``

        is transformed into the string ``'( 1 + x )'``
        """
        return ' '.join(_without_header(raw_dump).split())

    def _fallback(self, what: object, reason: str, result: DebugInfo) -> str:
        """The result of a failed external evaluation: `default_result`.

        Without a `default_result`, it raises `ValueError` instead, so a
        failure is never silently turned into a fitness.
        """
        default_result = getattr(self, '_default_result', '')
        details = f"command \"{result.cmdline}\" in {result.cwd}: {reason}\n---\n{result.stderr}\n---"
        if default_result:
            # NOTE[GX]: at DEBUG, not INFO: a tolerated failure is expected
            # (20-dec-2026)
            byron_logging.debug("%s: failed to evaluate %s (%s): using the default result", self, what, reason)
            byron_logging.debug("%s: %s", self, details)
            return default_result
        byron_logging.error("%s: failed to evaluate %s: %s", self, what, details)
        raise ValueError(
            f"{self} failed to evaluate {what} ({reason}): expected exit status 0 and a result"
            + " — set 'default_result' to tolerate failing evaluations"
        )


def _timed_call(function: Callable[[str], FitnessABC], phenotype: str) -> tuple[FitnessABC, float]:
    """Calls a fitness function and measures its wall-clock time.

    Module-level, so that `joblib` can pickle it.

    Parameters
    ----------
    function
        The fitness function
    phenotype
        Its only argument

    Returns
    -------
    tuple[FitnessABC, float]
        The fitness and the seconds the call took.
    """
    # NOTE[GX]: time each call in its own worker, for the statistics of the
    # PythonEvaluator (21-dec-2026)
    start = time.perf_counter()
    fitness = function(phenotype)
    return fitness, time.perf_counter() - start


class PythonEvaluator(EvaluatorABC):
    r"""An  `Evaluator` based on a Python function.

    The `PythonEvaluator` uses a Python function to calculate the fitness values
    of individuals. The phenotype is a string; it is passed as the only argument
    to the function. The function has been registered as fitness function using
    the decorator ``@byron.fitness``.

    `PythonEvaluators` allow a simplistic form of parallelism:

    *   thread-based (builtin): Multiple functions are evaluated in different
        threads. Threads are lightweight, but due to the GIL [1]_, this method
        is likely to be useful only if the fitness function accesses external
        resources (e.g., files, REST APIs, databases, external tools).

    *   process-based (based on `joblib` [2]_): Multiple functions are evaluated
        in different processes. Process-based parallelism does not suffer from
        the GIL limitation [1]_, but starting/stopping them introduces
        considerable overhead, thus this method is likely to be useful only when
        the fitness function is computationally intensive.

    The `backend` parameter selects the type of parallelism: ``None`` for
    sequential evaluation, ```thread_pool``` for threads, ``'joblib'`` for
    processes.

    Use option `strip_phenotypes` (see
    :py:class:`byron.classes.evaluator.EvaluatorABC`) to reduce the phenotype
    to its bare lines.

    Use option `max_workers` (see
    :py:class:`byron.classes.evaluator.EvaluatorABC`) to set the maximum number
    of concurrent threads or processes.

    Examples
    --------
    Use as many threads as reasonably possible, strip (cleanup) the phenotype
    before calling the function

    >>> byron.evaluator.PythonEvaluator(
    ...     fitness, backend='thread_pool', strip_phenotypes=True
    ... )

    Notes
    -----
    The fitness function must have been declared with the ``@fitness``
    decorator.

    References
    ----------
    .. [1] https://docs.python.org/3/glossary.html#term-global-interpreter-lock
    .. [2] https://joblib.readthedocs.io/en/stable/
    """

    _function: Callable
    _function_name: str

    def __init__(
        self,
        fitness_function: Callable[[str], FitnessABC],
        backend: str | None = None,
        **kwargs: Any,
    ) -> None:
        r"""
        Notes
        -----
        See :py:class:`byron.classes.evaluator.PythonEvaluator` for more
        information

        Parameters
        ----------
        fitness_function
            The Python function for calculating the fitness
        backend
            Parallelization backend. Possible values are ``None`` or
            `'thread_pool'` or `'joblib'`
        kwargs
            Extra parameters for :class:`byron.classes.evaluator.EvaluatorABC`
            (i.e., `strip_phenotypes`, `max_workers`)
        """

        super().__init__(**kwargs)
        assert get_byron_type(fitness_function) == FITNESS_FUNCTION, (
            f"{PARANOIA_TYPE_ERROR}: {fitness_function} is not a fitness function:"
            + " expected a function decorated with @byron.fitness_function"
        )

        if not backend or (self._max_workers is not None and self._max_workers < 2):
            backend = ''
            self._max_workers = 1

        self._fitness_function = fitness_function
        self._backend = backend
        self._fitness_function_name = fitness_function.__qualname__

    def __str__(self) -> str:
        if not self._backend:
            return f"{self.__class__.__name__}❬{self._fitness_function_name}❭"
        elif self._backend == 'thread_pool':
            return f"{self.__class__.__name__}/ThreadPool❬{self._fitness_function_name}❭"
        elif self._backend == 'joblib':
            return f"{self.__class__.__name__}/JobLib❬{self._fitness_function_name}❭"
        else:
            raise NotImplementedError

    def evaluate_population(self, population: Population) -> None:
        """Evaluates the individuals of the population without a fitness."""
        individuals = [
            (i, ind, self.cook(population.dump_individual(i))) for i, ind in population.individuals_without_fitness
        ]
        if not individuals:
            byron_logging.debug("PythonEvaluator: All individuals in the population have already been evaluated")
            return

        if self._max_workers == 1 or not self._backend:
            # Simple, sequential, Python evaluator
            for _, ind, P in individuals:
                self._fitness_calls += 1
                ind.fitness, elapsed = _timed_call(self._fitness_function, P)
                self._record_evaluation(elapsed, False, ind.fitness)
        elif self._backend == 'thread_pool':
            with ThreadPoolExecutor(
                max_workers=self._max_workers, thread_name_prefix=self._fitness_function_name
            ) as pool:
                for ind, (f, elapsed) in zip(
                    (ind for _, ind, _ in individuals),
                    pool.map(
                        lambda P: _timed_call(self._fitness_function, P),
                        (P for _, _, P in individuals),
                    ),
                ):
                    self._fitness_calls += 1
                    ind.fitness = f
                    self._record_evaluation(elapsed, False, f)
        elif self._backend == 'joblib':
            jobs = list(joblib.delayed(_timed_call)(self._fitness_function, P) for _, _, P in individuals)
            values = joblib.Parallel(n_jobs=self._max_workers if self._max_workers else -1, return_as="generator")(jobs)
            for ind, (f, elapsed) in zip((ind for _, ind, _ in individuals), values):
                self._fitness_calls += 1
                ind.fitness = f
                self._record_evaluation(elapsed, False, f)
        else:
            raise NotImplementedError(self._backend)


class MakefileEvaluator(EvaluatorABC):
    r"""A parallel `Evaluator` exploiting the good old `make` [1]_.

    The `MakefileEvaluator` simplifies the use of an external `make` command.
    For each individual to be evaluated: it creates a temporary directory; puts
    in the directory the `Makefile` and all other necessary files; dumps the
    phenotype of the individual; enters the directory (chdir) and calls `make`;
    gets the result from the standard output; and eventually destroys the
    temporary directory.

    Different individuals are evaluated in parallel by different threads. The
    GIL [2]_ creates no problem as each thread calls a `subprocess.run` and then
    waits for its completion.

    Most of the parameters can be configured:

    *   `filename`: The name of the phenotype. Usually also the prerequisite of
        some rule in the Makefile
    *   `required_files`: Additional files required to make the program that
        must be added to the temporary directory. The `makefile` is added by
        default. Files are added creating a symlink [3]_ (**note**: on Windows
        it may be necessary to give the user additional permission)
    *   `make_command`: How make should be invoked in the current system
    *   `make_flags`: Flags for make. Default is just ``'-s'`` (be quiet)
    *   `makefile`: Name of the Makefile itself
    *   `timeout`: Number of seconds to wait for make completion (default: 60,
        use ``None`` to wait indefinitely)
    *   `stdout_cleaner`: Callable function to clean the stdout, of the executed
        program, into an evaluable output if needed; without it, every
        whitespace-separated token is a `float`, as in the script evaluators,
        so the fitness is a `Scalar`, or a `Lexicographic` of floats
    *   `default_result`: The result used when make fails, times out, or
        writes nothing; without it, a failure raises `ValueError`

    Use option `strip_phenotypes` (see
    :py:class:`byron.classes.evaluator.EvaluatorABC`) to reduce the phenotype
    to its bare lines.

    Use option `max_workers` (see
    :py:class:`byron.classes.evaluator.EvaluatorABC`) to set the maximum number
    of concurrent threads or processes.

    References
    ----------
    .. [1] https://en.wikipedia.org/wiki/Make_%28software%29
    .. [2] https://docs.python.org/3/glossary.html#term-global-interpreter-lock
    .. [3] https://en.wikipedia.org/wiki/Symbolic_link

    """

    _filename: str
    _make_command: str
    _make_flags: tuple[str, ...]
    _makefile: str
    _required_files: tuple[str, ...]
    _stdout_cleaner: Callable[[str], Sequence[float] | float] | None
    _byron_base_dir: str
    _timeout: int | None

    def __init__(
        self,
        filename: str,
        *,
        required_files: Sequence[str] = (),
        make_command: str = 'make',
        make_flags: Sequence[str] = ('-s',),
        makefile: str = 'Makefile',
        stdout_cleaner: Callable[[str], Sequence[float] | float] | None = None,
        timeout: int | None = 60,
        default_result: str = '',
        **kwargs: Any,
    ) -> None:
        r"""
        Parameters
        ----------
        filename
            Name of the file containing the phenotype
        make_command
            Name of the make command.
        make_flags
            Flags for the make command
        makefile
            Name of the makefile
        required_files
            Files that need to be present for the makefile to work in addition
            to `makefile` and `filename`
        stdout_cleaner
            Callable function to clean the stdout
        timeout
            Seconds to wait for make completion (``None`` indefinitely)
        default_result
            Result of an evaluation that fails (``''``: raise instead)
        kwargs
            Extra parameters for :class:`byron.classes.evaluator.EvaluatorABC`
            (i.e., `strip_phenotypes`, `max_workers`)
        """
        super().__init__(**kwargs)
        self._filename = filename
        self._make_command = make_command
        self._make_flags = tuple(make_flags)
        self._makefile = makefile
        self._required_files = tuple(required_files)
        self._timeout = timeout
        self._byron_base_dir = os.getcwd()
        self._stdout_cleaner = stdout_cleaner
        self._default_result = default_result

        for f in self._required_files:
            if not os.path.exists(f):
                subprocess.run(
                    [self._make_command, *self._make_flags, f],
                    shell=False,
                    check=True,
                    # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
                    encoding='utf-8',
                    errors='replace',
                    timeout=self._timeout,
                    capture_output=True,
                )

    def __str__(self) -> str:
        return f"{self.__class__.__name__}❬{self._filename}❭"

    def _evaluate(self, phenotype: str) -> DebugInfo:
        """Runs the makefile on a phenotype, returns the debug info."""
        with tempfile.TemporaryDirectory(prefix="byron_", ignore_cleanup_errors=True) as tmp_dir:
            for f in [self._makefile, *self._required_files]:
                assert os.path.exists(f), (
                    f"{PARANOIA_SYSTEM_ERROR}: No such file or directory: '{f}' (cwd was '{self._byron_base_dir}')"
                )
                os.symlink(os.path.join(self._byron_base_dir, f), os.path.join(tmp_dir, f))
            # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
            with open(os.path.join(tmp_dir, self._filename), "w", encoding='utf-8') as dump:
                dump.write(phenotype)
            # failures are handled by evaluate_population, see _fallback
            return _run([self._make_command, *self._make_flags], cwd=tmp_dir, timeout=self._timeout)

    def evaluate_population(self, population: Population) -> None:
        """Evaluates the individuals of the population without a fitness."""
        indexes = list()
        phenotypes = list()
        for i, g in population:
            if not g.has_fitness:
                indexes.append(i)
                phenotypes.append(self.cook(population.dump_individual(i)))
        if not indexes:
            byron_logging.debug("MakefileEvaluator: All individuals in the population have already been evaluated")
            return

        with ThreadPoolExecutor(max_workers=self._max_workers, thread_name_prefix="byron$") as pool:
            for i, result in zip(indexes, pool.map(self._evaluate, phenotypes)):
                self._fitness_calls += 1
                reason = _failure(result)
                stdout = result.stdout if reason is None else self._fallback(population[i], reason, result)
                if self._stdout_cleaner is None:
                    value = [float(r) for r in stdout.split()]
                    if len(value) == 1:
                        value = value[0]
                else:
                    value = self._stdout_cleaner(stdout)
                population[i].fitness = make_fitness(value)


class ScriptEvaluator(EvaluatorABC):
    r"""An `Evaluator` calling a shell script.

    The `ScriptEvaluator` allows using an external script as an external
    evaluator. All individual phenotypes requiring evaluation are dumped in the
    current directory, then the script is called passing the filenames as
    arguments.

    *   `script_name`: The name of the script. Must be *executable* by a shell,
        thus it may require the ``+x`` permission on un*x/macos systems, and it
        may require the specification of the path (e.g., ``./fitness.sh``).
    *   `args`: Arguments required by the script before the filenames of the
        phenotypes.
    *   `filename_format`: F-string [1]_ with the filenames of the phenotypes.
        Variable ``i`` is number of the individual. Default is
        "phenotype_{i:x}.txt"
    *   `timeout`: Maximum number of seconds to wait for the script. Use
        ``None`` to disable timeout.
    *   `default_result`: The result of every individual when the script
        fails, times out, or writes the wrong number of lines; without it, a
        failure raises `ValueError`

    Use option `strip_phenotypes` (see
    :py:class:`byron.classes.evaluator.EvaluatorABC`) to reduce the phenotype
    to its bare lines.

    Use option `max_workers` (see
    :py:class:`byron.classes.evaluator.EvaluatorABC`) to set the maximum number
    of concurrent threads or processes.

    References
    ----------
    .. [1] https://docs.python.org/3/reference/lexical_analysis.html#f-strings

    """

    _file_name: str
    _script_name: str

    def __init__(
        self,
        script_name: str,
        args: Sequence[str] | None = None,
        *,
        filename_format: str = 'phenotype_{i:x}.txt',
        timeout: int | None = 60,
        default_result: str = '',
        **kwargs: Any,
    ) -> None:
        r"""
        Parameters
        ----------
        script_name
            Name of the script (e.g., ``'./fitness.sh'``)
        args
            Optional arguments before the list of files with phenotypes
        filename_format
            F-string for building phenotype file names
        timeout
            Seconds to wait for the script (``None`` indefinitely)
        default_result
            Result of every individual if the evaluation fails (``''``: raise
            instead)
        kwargs
            Extra parameters for :class:`byron.classes.evaluator.EvaluatorABC`
            (i.e., `strip_phenotypes`, `max_workers`)
        """
        super().__init__(**kwargs)
        self._script_name = script_name
        self._script_options = args if args else list()
        self._file_name = filename_format
        self._timeout = timeout
        self._default_result = default_result

    def __str__(self) -> str:
        return f"{self.__class__.__name__}❬{self._script_name}❭"

    def evaluate_population(self, population: Population) -> None:
        """Evaluates the individuals of the population without a fitness."""
        individuals = population.individuals_without_fitness
        if not individuals:
            byron_logging.debug("ScriptEvaluator: All individuals in the population have already been evaluated")
            return
        files = list()
        try:
            for idx, ind in individuals:
                self._fitness_calls += 1
                files.append(self._file_name.format(i=population.individuals[idx].id))
                # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
                with open(files[-1], "w", encoding='utf-8') as dump:
                    dump.write(self.cook(population.dump_individual(idx)))
            result = _run([self._script_name, *self._script_options, *files], cwd=None, timeout=self._timeout)
        finally:
            for f in files:
                if os.path.exists(f):
                    os.unlink(f)

        reason = _failure(result)
        results = [s for s in result.stdout.split("\n") if s] if reason is None else []
        if reason is None and len(results) != len(individuals):
            reason = f"{len(results)} lines of results for {len(individuals)} individuals"
        if reason is not None:
            # one call for all: there is no telling which evaluation failed
            results = [self._fallback(f"{len(individuals)} individuals", reason, result)] * len(individuals)
        for ind, line in zip(individuals, results):
            value = [float(r) for r in line.split()]
            if len(value) == 1:
                value = value[0]
            ind[1].fitness = make_fitness(value)


class ParallelScriptEvaluator(EvaluatorABC):
    r"""A parallel `Evaluator` based on an external script.

    The `ParallelScriptEvaluator` runs an external script on each individual,
    in parallel. For each individual to be evaluated: it creates a temporary
    directory; puts in the directory all other necessary files; dumps the
    phenotype of the individual; runs the script from that directory, passing
    the flags, the phenotype file name and the other required files as
    arguments; gets the result from the standard output; and eventually
    destroys the temporary directory.

    Different individuals are evaluated in parallel by different threads. The
    GIL [1]_ creates no problem as each thread calls a `subprocess.run` and
    then waits for its completion.

    Most of the parameters can be configured:

    *   `script`: The script to run
    *   `filename`: The name of the file holding the phenotype
    *   `other_required_files`: Additional files that must be added to the
        temporary directory. Files are added creating a symlink [2]_
        (**note**: on Windows it may be necessary to give the user additional
        permission)
    *   `flags`: Flags passed to the script before the file names
    *   `timeout`: Number of seconds to wait for the script to complete
        (default: 60, use ``None`` to wait indefinitely)
    *   `default_result`: The result used when the script fails, times out, or
        writes nothing; without it, a failure raises `ValueError`

    Use option `strip_phenotypes` (see
    :py:class:`byron.classes.evaluator.EvaluatorABC`) to reduce the phenotype
    to its bare lines.

    Use option `max_workers` (see
    :py:class:`byron.classes.evaluator.EvaluatorABC`) to set the maximum number
    of concurrent threads or processes.

    References
    ----------
    .. [1] https://docs.python.org/3/glossary.html#term-global-interpreter-lock
    .. [2] https://en.wikipedia.org/wiki/Symbolic_link

    """

    _script: str
    _filename: str
    _flags: tuple[str, ...]
    _other_required_files: tuple[str, ...]
    _byron_base_dir: str
    _timeout: int | None

    def __init__(
        self,
        script: str,
        filename: str,
        *,
        other_required_files: Sequence[str] = (),
        flags: Sequence[str] = tuple(),
        timeout: int | None = 60,
        default_result: str = '',
        **kwargs: Any,
    ) -> None:
        r"""
        Parameters
        ----------
        script
            Name of the script to run
        filename
            Name of the file containing the phenotype
        other_required_files
            Files that need to be present for the script to work, in addition
            to `filename`
        flags
            Flags for the script
        timeout
            Seconds to wait for the script to complete (``None`` indefinitely)
        default_result
            Result of an evaluation that fails (``''``: raise instead)
        kwargs
            Extra parameters for :class:`byron.classes.evaluator.EvaluatorABC`
            (i.e., `strip_phenotypes`, `max_workers`)
        """
        super().__init__(**kwargs)
        self._script = script
        self._filename = filename
        self._flags = tuple(flags)
        self._other_required_files = tuple(other_required_files)
        self._timeout = timeout
        self._default_result = default_result
        self._byron_base_dir = os.getcwd()

    def __str__(self) -> str:
        return f"{self.__class__.__name__}❬{self._filename}❭"

    def _evaluate(self, phenotype: str) -> DebugInfo:
        """Runs the script on a phenotype and returns the debug information."""
        with tempfile.TemporaryDirectory(prefix="byron_", ignore_cleanup_errors=True) as tmp_dir:
            for f in [*self._other_required_files]:
                assert os.path.exists(f), (
                    f"{PARANOIA_SYSTEM_ERROR}: No such file or directory: '{f}' (cwd was '{self._byron_base_dir}')"
                )
                os.symlink(os.path.join(self._byron_base_dir, f), os.path.join(tmp_dir, f))
            # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
            with open(os.path.join(tmp_dir, self._filename), "w", encoding='utf-8') as dump:
                dump.write(phenotype)
            # a timeout is a failure too, see _fallback
            return _run(
                [self._script, *self._flags, self._filename, *self._other_required_files],
                cwd=tmp_dir,
                timeout=self._timeout,
            )

    def evaluate_population(self, population: Population) -> None:
        """Evaluates the individuals of the population without a fitness."""
        indexes = list()
        phenotypes = list()
        for i, g in population:
            if not g.has_fitness:
                indexes.append(i)
                phenotypes.append(self.cook(population.dump_individual(i)))
        if not indexes:
            byron_logging.debug(
                "ParallelScriptEvaluator: All individuals in the population have already been evaluated"
            )
            return

        with ThreadPoolExecutor(max_workers=self._max_workers, thread_name_prefix="byron$") as pool:
            for i, result in zip(indexes, pool.map(self._evaluate, phenotypes)):
                self._fitness_calls += 1
                reason = _failure(result)
                if reason is not None:
                    self._record_evaluation(result.elapsed, True)
                    result.stdout = self._fallback(population[i], reason, result)
                value = [float(r) for r in result.stdout.split()]
                if len(value) == 1:
                    value = value[0]
                fitness = make_fitness(value)
                population[i].fitness = fitness
                if reason is None:
                    self._record_evaluation(result.elapsed, False, fitness)
