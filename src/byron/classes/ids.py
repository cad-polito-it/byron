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

"""The ids of the process: one counter per kind of object.

`IDS` is the only source of ids in Byron: nodes (`'node'`), parameter keys
(`'parameter'`), individuals (`'individual'`), syntactic element classes
(`'selement'`), and the number of the automatic names of the classes, such as
`FrameSequence#3` (`'name:<base name>'`). Each key counts on its own, from 1,
and never goes back, so the ids of a kind are unique within the process and
grow in order of creation.

The ids of nodes, parameters and individuals end up in checkpoints: `to_json`
saves their counters, and `from_json` moves them past the saved values, so a
resumed run never reuses an id. The class ids and the names are never saved,
as each process rebuilds its classes.

Examples
--------
>>> from byron.classes.ids import IdCounters
>>> counters = IdCounters()
>>> counters.next('node'), counters.next('node'), counters.next('individual')
(1, 2, 1)
>>> counters.to_json()
{'node': 2, 'parameter': 0, 'individual': 1}
"""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['IDS', 'IdCounters']

import threading
from collections import defaultdict

from byron.classes.jsonable import Jsonable, SerializationError


class IdCounters(Jsonable):
    """Counters of ids, one per key.

    Attributes
    ----------
    PERSISTENT : tuple[str, ...]
        The keys whose ids are saved in checkpoints, and thus their counters.
    """

    PERSISTENT = ('node', 'parameter', 'individual')

    def __init__(self) -> None:
        self._counters: defaultdict[str, int] = defaultdict(int)
        # evaluators run threads, and a += on a dict entry is not atomic
        self._lock = threading.Lock()

    def next(self, key: str) -> int:
        """Returns a new id for `key`: the last one given, plus one."""
        with self._lock:
            self._counters[key] += 1
            return self._counters[key]

    def last(self, key: str) -> int:
        """Returns the last id given for `key`, 0 if none."""
        return self._counters.get(key, 0)

    def advance(self, key: str, value: int) -> None:
        """Moves the counter of `key` to at least `value`, never back."""
        with self._lock:
            self._counters[key] = max(self._counters[key], int(value))

    def to_json(self) -> dict:
        """The counters of the persistent keys, as JSON-able data."""
        return {key: self.last(key) for key in IdCounters.PERSISTENT}

    def from_json(self, data: dict) -> None:
        """Moves each counter past the value saved in `data`.

        Unknown keys are ignored, and missing ones are left as they are.
        """
        try:
            for key in IdCounters.PERSISTENT:
                if key in data:
                    self.advance(key, data[key])
        except (TypeError, ValueError) as problem:
            raise SerializationError(f"IdCounters: invalid counters {data!r}: expected integers") from problem


IDS = IdCounters()
