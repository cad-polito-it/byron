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

# -#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#-#
# =[ HISTORY ]===============================================================
# v1 / April 2023 / Squillero (GX)

# v1 / April 2023 / Squillero (GX)

"""Decorators and functions for monitoring the evolution"""

__all__ = ["failure_rate"]

from collections import Counter
from functools import wraps
from typing import Any

from byron.user_messages import ByronOperatorFailure, performance_warning

_STAT = Counter()


# (Any: the wrapper gets the attributes that the decorators add to it)
def failure_rate(func: Any) -> Any:  # (Any: func is any function)
    """Generates sporadic RuntimeWarnings if the abort rate is above 90%

    A call *aborts* if it raises a `ByronOperatorFailure`, or if the returned
    value is evaluated as boolean `False` (e.g., `False`, `0`, `None`, empty
    collection).
    """

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        exception = None
        try:
            result = func(*args, **kwargs)
        except ByronOperatorFailure as e:
            result = False
            exception = e

        _STAT[(func, bool(result))] += 1

        if not result:
            # Failures are `None`, `False`, and `0` (note that root is node 0)
            failures = _STAT[(func, False)]
            successes = _STAT[(func, True)]
            total = failures + successes
            if failures / total > 0.9 and any(total == 10**n for n in range(2, 10)):
                # NOTE[CC]: for a genetic operator, a call without a result
                # is an abort, not a failure, which is about the fitness of
                # the offspring (22-dec-2026)
                performance_warning(
                    f"The abort rate of '{func.__qualname__}' is {100 * failures / total:g}% "
                    + f"({total - failures:,} call{'s' if total - failures != 1 else ''} with a result"
                    + f" out of {total:,})"
                )
        if exception:
            raise exception
        else:
            return result

    return wrapper
