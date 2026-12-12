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

from functools import wraps

import pytest

import byron as byron
from byron.classes.monitor import _STAT, failure_rate
from byron.user_messages import performance_warning


@byron.classes.failure_rate
def always_succeeds():
    return True


@byron.classes.failure_rate
def always_fails():
    return False


def test_failure_rate():
    for _ in range(100):
        assert always_succeeds()

    with pytest.warns(RuntimeWarning):
        for _ in range(100):
            assert not always_fails()

    @byron.classes.failure_rate
    def raises_exception():
        raise ValueError("This is an exception")

    with pytest.raises(ValueError):
        raises_exception()


@failure_rate
def conditional_function(condition):
    if condition:
        return True
    else:
        return False


@pytest.mark.parametrize("condition", [True, False])
def test_conditional_function(condition):
    assert conditional_function(condition) == condition


def failure_rate(func):
    """Generate sporadic RuntimeWarning messages if the failure rate is above 90%"""

    @wraps(func)
    def wrapper(*args, **kwargs):
        exception = None
        try:
            result = func(*args, **kwargs)
            print(f"Called {func.__name__}, result: {result}")
        except Exception as e:
            result = False
            exception = e
            print(f"Exception in {func.__name__}: {e}")

        _STAT[(func, bool(result))] += 1
        print(f"Updated _STAT: {_STAT}")

        if not result:
            failures = _STAT[(func, False)]
            successes = _STAT[(func, True)]
            total = failures + successes
            print(f"Failures: {failures}, Successes: {successes}, Total: {total}")
            if failures / total > 0.9 and any(total == 10**n for n in range(2, 10)):
                performance_warning(
                    f"The failure rate of '{func.__qualname__}' is {100 * failures / total:g}% "
                    f"({successes:,} success{'es' if successes != 1 else ''} out of {total:,} calls)"
                )
        if exception:
            raise exception
        else:
            return result

    return wrapper
