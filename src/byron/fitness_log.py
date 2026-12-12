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

__all__ = ["FitnessLog"]

from collections import deque
from datetime import datetime


class FitnessLog:
    """A log for tracking fitness evaluations with optional size limit to prevent unbounded memory growth."""

    DEFAULT_MAX_SIZE = 10_000  # Keep last 10k entries by default, None for unlimited

    def __init__(self, backend: str, max_size: int | None = DEFAULT_MAX_SIZE):
        """Initialize FitnessLog.

        Args:
            backend: Storage backend type ('list' supported)
            max_size: Maximum number of entries to keep. None for unlimited (not recommended).
                      When limit is reached, oldest entries are discarded.
        """
        if backend == "list":
            if max_size is not None:
                self._log = deque(maxlen=max_size)
            else:
                self._log = deque()
            self._max_size = max_size
        else:
            raise NotImplementedError

    def __iadd__(self, value):
        self._log.append((datetime.now(), value))
        return self  # Fix: __iadd__ must return self

    def __str__(self):
        return "[" + ",\n ".join(f"({d}, {v})" for d, v in self._log) + "]"

    def __len__(self):
        return len(self._log)

    def clear(self):
        """Clear all entries from the log."""
        self._log.clear()
