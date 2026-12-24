# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

from collections.abc import Callable
from functools import wraps

import pytest

import byron as byron
from byron.classes.monitor import _STAT, failure_rate
from byron.user_messages import performance_warning


@byron.classes.failure_rate
def always_succeeds() -> bool:
    return True


@byron.classes.failure_rate
def always_fails() -> bool:
    return False


def test_failure_rate() -> None:
    for _ in range(1000):
        assert always_succeeds()

    # the first warning is at 1,000 calls
    with pytest.warns(RuntimeWarning, match="out of 1,000 calls"):
        for _ in range(1000):
            assert not always_fails()

    @byron.classes.failure_rate
    def raises_exception() -> None:
        raise ValueError("This is an exception")

    with pytest.raises(ValueError):
        raises_exception()


@failure_rate
def conditional_function(condition: bool) -> bool:
    if condition:
        return True
    else:
        return False


@pytest.mark.parametrize("condition", [True, False])
def test_conditional_function(condition: bool) -> None:
    assert conditional_function(condition) == condition


def failure_rate(func: Callable[..., object]) -> Callable[..., object]:
    """Generates sporadic RuntimeWarnings if the failure rate is above 90%."""

    @wraps(func)
    def wrapper(*args: object, **kwargs: object) -> object:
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
