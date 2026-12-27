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
# v1 / December 2026 / Claude Code (CC)

"""The problems of the evaluations: the individuals that caused them, saved.

When an evaluation fails, or looks suspicious, the evaluators record the
individual in a `ProblemLog`, if they were given one with the option
`problems`, together with what is needed to reproduce the problem. The log can
also keep the slowest individuals. It is saved in a single JSON file, usually
compressed, that ``byron problems`` lists, shows and exports.
"""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['PROBLEMS_FORMAT', 'ProblemLog']

import heapq
import math
import re
import statistics
from collections.abc import Callable, Sequence
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from byron import logging as byron_logging
from byron.classes.fitness import FitnessABC
from byron.classes.frame import FrameABC
from byron.classes.individual import Individual
from byron.classes.jsonable import Jsonable, SerializationError
from byron.global_symbols import PARANOIA_VALUE_ERROR, __version__
from byron.user_messages import check_value_range, runtime_warning

if TYPE_CHECKING:
    from byron.classes.evaluator import DebugInfo

PROBLEMS_FORMAT = 'byron-problems/1'

# the longest text saved for a standard output, a standard error or a
# traceback, in characters
_MAX_TEXT = 100_000

# fewer times than these say nothing about what is unusual
_MIN_TIMES = 10


def _clip(text: str) -> str:
    """The text, cut if it is too long to be saved."""
    if len(text) <= _MAX_TEXT:
        return text
    return text[:_MAX_TEXT] + f"\n[... {len(text) - _MAX_TEXT} more characters]"


def _outlier_threshold(times: Sequence[float]) -> float | None:
    """The time above which an evaluation is unusually slow.

    It is the median plus three standard deviations of the logarithm of the
    times, where the standard deviation is estimated from the median absolute
    deviation (MAD): times are skewed, and the few huge ones that matter would
    inflate a plain standard deviation until it hides them.

    Parameters
    ----------
    times
        The times of all the evaluations, in seconds

    Returns
    -------
    float | None
        The threshold in seconds; ``None`` with fewer than `_MIN_TIMES`
        times, or if the MAD is zero, as when almost all are equal.
    """
    # NOTE[GX]: not the 95% confidence interval, which is about the mean and
    # shrinks as the evaluations grow (27-dec-2026)
    if len(times) < _MIN_TIMES:
        return None
    logs = [math.log(max(t, 1e-9)) for t in times]
    median = statistics.median(logs)
    mad = statistics.median(abs(v - median) for v in logs)
    # 1.4826 turns the MAD of a normal distribution into its deviation
    return math.exp(median + 3 * 1.4826 * mad) if mad > 0 else None


class ProblemLog(Jsonable):
    r"""The individuals that caused problems, and the slowest ones.

    Give it to an evaluator with the option `problems`. The evaluator records
    in it each evaluation that failed (`exception`, `worker-crash`, `crash`,
    `exit-status`, `timeout`, `no-output`, `bad-output`) or that gave a
    fitness, yet a suspicious one (`nan`, and on request `stderr` and the
    names returned by `check`).

    The file is saved at the end of every call of the evaluator that added
    something, also when the call raises. An existing file is never replaced: a
    number is added to the name, e.g. ``problems-1.json.gz``.

    Only the `slowest` individuals seen so far are kept, not all of them: a
    faster one can not be among the slowest at the end, so the result is the
    same. Those that are outliers are marked when the file is saved, from the
    times of all the evaluations.

    Examples
    --------
    >>> log = byron.evaluator.ProblemLog('problems.json.gz', slowest=20)
    >>> evaluator = byron.evaluator.PythonEvaluator(
    ...     fitness, default_result=0, problems=log
    ... )

    Attributes
    ----------
    entries
        The problems recorded, as JSON-able data.
    counts
        How many times each kind of problem occurred, including those not
        recorded because they were duplicates or beyond `max_per_kind`.
    comment
        The symbol of the comments in the programs, set by the evaluator;
        `None` if not known.
    """

    DEFAULT_FILENAME = 'problems.json.gz'

    def __init__(
        self,
        filename: str | Path | None = None,
        *,
        slowest: int = 0,
        stderr: bool = False,
        check: Callable[[str, FitnessABC, DebugInfo | None], str | None] | None = None,
        max_per_kind: int | None = 100,
    ) -> None:
        r"""
        Parameters
        ----------
        filename
            Name of the file, compressed if it ends with ``.gz``
            (``None`` for ``problems.json.gz``)
        slowest
            How many of the slowest individuals to keep
        stderr
            ``True`` to record the external evaluations that succeed, but
            write something on the standard error
        check
            Function called on each successful evaluation, with the phenotype,
            the fitness, and the outcome of the external command (``None`` in
            a `PythonEvaluator`); it returns the name of a problem, or
            ``None``
        max_per_kind
            Maximum number of problems recorded for each kind (``None`` for no
            limit)
        """
        assert check_value_range(slowest, 0)
        assert max_per_kind is None or check_value_range(max_per_kind, 1)
        # absolute, as the program may change its directory
        self._path = Path(self.DEFAULT_FILENAME if filename is None else filename).absolute()
        self._is_path_free = False  # not checked yet, see path
        self.slowest = slowest
        self.stderr = stderr
        self.check = check
        self.max_per_kind = max_per_kind
        self.entries: list[dict] = list()
        self.counts: dict[str, int] = dict()
        # NOTE[GX]: for the comments that `byron problems` writes in the
        # exported programs (27-dec-2026)
        self.comment: str | None = None
        self._index: dict[tuple, dict] = dict()  # to find the duplicates
        self._recorded: dict[str, int] = dict()  # as counts, only the entries
        self._times: list[float] = list()
        self._heap: list[tuple[float, int, dict]] = list()  # the slowest
        self._top_frame: type[FrameABC] | None = None  # of the first individual
        self._has_news = False

    def __str__(self) -> str:
        return f"{self.__class__.__name__}❬{self._path.name}❭"

    @property
    def path(self) -> Path:
        """The file of the log, which did not exist before it."""
        if not self._is_path_free:
            wanted, number = self._path, 0
            suffix = re.search(r'(\.[^.]+)?(\.gz)?$', wanted.name)
            suffix = suffix[0] if suffix else ''
            stem = wanted.name.removesuffix(suffix)
            while self._path.exists():
                number += 1
                self._path = wanted.with_name(f'{stem}-{number}{suffix}')
            if number:
                byron_logging.info("%s: %s already exists, saving to %s", self, wanted.name, self._path)
            self._is_path_free = True
        return self._path

    def _describe(self, individual: Individual, phenotype: str, filename: str) -> dict:
        """The data saved for an individual: genotype, phenotype and file."""
        if self._top_frame is None:
            self._top_frame = individual.top_frame
        data = {'id': individual.id}
        # the nodes are described by the grammar, and the file holds only one
        if individual.top_frame is self._top_frame:
            try:
                data = individual.to_json()
            except SerializationError as problem:
                byron_logging.debug("%s: no genotype for %s: %s", self, individual, problem)
        return data | {'phenotype': phenotype, 'file': filename}

    def record(
        self,
        kind: str,
        reason: str,
        individuals: Sequence[tuple[Individual, str, str]],
        *,
        evaluator: object = '',
        generation: int | None = None,
        result: DebugInfo | None = None,
        seconds: float | None = None,
        traceback: str = '',
    ) -> None:
        """Records a problem, unless it is a duplicate or there are too many.

        Parameters
        ----------
        kind
            The kind of problem, e.g. ``'timeout'``
        reason
            What happened, for the user
        individuals
            The individuals involved, usually one, as (individual, phenotype,
            name of the file with the phenotype)
        evaluator
            The evaluator, whose description is saved
        generation
            The generation of the population
        result
            The outcome of the external command, if any
        seconds
            The time of the evaluation, unless it is in `result`
        traceback
            The traceback of the exception, if any
        """
        from byron.classes.evaluator import _without_header

        self._has_news = True
        self.counts[kind] = self.counts.get(kind, 0) + 1
        # the header holds the time of the dump
        key = (kind, *(_without_header(phenotype) for _, phenotype, _ in individuals))
        if key in self._index:
            self._index[key]['count'] += 1
            return
        recorded = self._recorded.get(kind, 0)
        if self.max_per_kind is not None and recorded >= self.max_per_kind:
            if recorded == self.max_per_kind:
                # one more than the limit, so that this is logged only once
                self._recorded[kind] = recorded + 1
                byron_logging.warning(
                    "%s: %d problems of kind '%s' recorded, the next ones are only counted", self, recorded, kind
                )
            return
        self._recorded[kind] = recorded + 1
        entry: dict[str, Any] = {
            'kind': kind,
            'reason': reason,
            'count': 1,
            'evaluator': str(evaluator),
            'generation': generation,
            'seconds': seconds if result is None else result.elapsed,
        }
        if result is not None:
            entry |= {
                'command': result.cmdline,
                'returncode': result.returncode,
                'stdout': _clip(result.stdout),
                'stderr': _clip(result.stderr),
            }
        if traceback:
            entry['traceback'] = _clip(traceback)
        entry['individuals'] = [self._describe(*i) for i in individuals]
        self.entries.append(entry)
        self._index[key] = entry
        log = byron_logging.debug if recorded else byron_logging.warning
        log("%s: Problem '%s' (%s): saving the individual to %s", evaluator, kind, reason, self.path)

    def record_time(self, seconds: float, individual: Individual, phenotype: str, filename: str) -> None:
        """Records the time of an evaluation, and the individual if slow."""
        self._times.append(seconds)
        if not self.slowest:
            return
        self._has_news = True
        if len(self._heap) < self.slowest or seconds > self._heap[0][0]:
            # the number of the evaluation breaks the ties: the first wins
            item = (seconds, -len(self._times), self._describe(individual, phenotype, filename))
            (heapq.heappush if len(self._heap) < self.slowest else heapq.heapreplace)(self._heap, item)

    def save(self) -> None:
        """Saves the file, if there is something new.

        A failure produces a warning, and the run goes on.
        """
        if not self._has_news:
            return
        try:
            self.save_json(self.path)
        except (OSError, TypeError, ValueError) as problem:
            byron_logging.error("%s: Failed to save the problems: %s", self, problem)
            runtime_warning(f"{self}: Failed to save the problems: {problem} — the run continues without them")
            return
        self._has_news = False

    def to_json(self) -> dict:
        """The problems and the slowest individuals, as JSON-able data."""
        from byron.grammar.signature import signature

        threshold = _outlier_threshold(self._times)
        return {
            'format': PROBLEMS_FORMAT,
            'byron_version': __version__,
            'date': datetime.now().isoformat(timespec='seconds'),
            'grammar': None if self._top_frame is None else signature(self._top_frame).description,
            'comment': self.comment,
            'counts': self.counts,
            'problems': self.entries,
            'outlier_threshold': threshold,
            'outliers': 0 if threshold is None else sum(t > threshold for t in self._times),
            'slowest': [
                {'seconds': t, 'outlier': threshold is not None and t > threshold, 'individual': i}
                for t, _, i in sorted(self._heap, key=lambda item: item[:2], reverse=True)
            ],
            'times': self._times,
        }


def _make_log(problems: ProblemLog | str | Path | bool | None) -> ProblemLog | None:
    """The log meant by the option `problems` of an evaluator."""
    if problems is None or problems is False:
        return None
    if isinstance(problems, ProblemLog):
        return problems
    assert problems is True or isinstance(problems, (str, Path)), (
        f"{PARANOIA_VALUE_ERROR}: invalid problems {problems!r}: expected True, a file name or a ProblemLog"
    )
    return ProblemLog(None if problems is True else problems)
