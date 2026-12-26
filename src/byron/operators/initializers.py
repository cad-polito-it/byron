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

__all__ = ['generate_individual', 'random_individual']

from collections import Counter
from collections.abc import Callable
from functools import partial
from typing import Any

from byron.classes.frame import FrameABC
from byron.classes.individual import Individual
from byron.classes.node_reference import NodeReference
from byron.classes.node_view import NodeView
from byron.operators.graph_tools import unroll_individual
from byron.registry import genetic_operator
from byron.user_messages import ByronError, ByronOperatorFailure


@genetic_operator(num_parents=None)
def random_individual(top_frame: type[FrameABC]) -> list[Individual]:
    """Generates a random individual from the top frame.

    Unrolls `top_frame` into a new individual, once. The caller retries if
    the call aborts: `simple_ea` gives up after many aborts in a row, and
    names the most frequent reason, which the `@genetic_operator` wrapper
    records in `abort_reasons`.

    Parameters
    ----------
    top_frame : type[FrameABC]
        The frame type to unroll.

    Returns
    -------
    list[Individual]
        A list containing one new individual.

    Raises
    ------
    ByronOperatorFailure
        If the unrolling fails, e.g., because a recursive `bnf` rule goes
        deeper than its `depth_limit`, or if the individual is not valid;
        the message names the reason, e.g., the first check that fails.
    """
    # NOTE[GX]: one attempt per call, which aborts with its reason; the
    # retries, and giving up (fix L33), are left to the caller (22-dec-2026)
    new_individual = Individual(top_frame)
    try:
        if unroll_individual(new_individual, top_frame) is not None:
            return [new_individual]
    except ByronOperatorFailure as failure:
        raise ByronOperatorFailure(str(failure) or "the unrolling failed") from failure
    raise ByronOperatorFailure(_failed_check(new_individual))


# How many times `generate_individual` calls the initializer before giving up
MAX_ATTEMPTS = 10_000


def generate_individual(top_frame: type[FrameABC], *, max_attempts: int | None = None) -> Individual:
    """Generates a valid random individual, retrying `random_individual`.

    Not a genetic operator: a convenience for code that needs one individual,
    such as tests, notebooks and `show_element`, now that `random_individual`
    makes one attempt per call and aborts if it fails.

    Parameters
    ----------
    top_frame : type[FrameABC]
        The frame type to unroll.
    max_attempts : int, optional
        How many calls to make before giving up; `MAX_ATTEMPTS` by default.

    Returns
    -------
    Individual
        A new valid individual.

    Raises
    ------
    ByronError
        If no call gives a valid individual, e.g., because every production
        of a `bnf` rule is recursive, or a check can never hold; the message
        names the most frequent reason.
    """
    # NOTE[GX]: the retries of fix L33, moved out of random_individual, which
    # now aborts after one attempt (22-dec-2026)
    attempts = MAX_ATTEMPTS if max_attempts is None else max_attempts
    # (Any: the attributes that the decorator adds are unknown to Callable)
    initializer: Any = random_individual
    before = Counter(initializer.abort_reasons)
    for _ in range(attempts):
        if offspring := initializer(top_frame):
            return offspring[0]
    reasons = initializer.abort_reasons - before
    reason, count = reasons.most_common(1)[0] if reasons else ("unknown", attempts)
    raise ByronError(
        f"no valid individual of {top_frame!r} in {attempts:,} attempts: expected a grammar that can produce one"
        + f" — the most frequent reason, in {count:,} attempts, was: {reason}"
        + " (check the recursion and the `depth_limit` of the frames, and checks such as `max_instances`)"
    )


def _describe_check(check: Callable) -> str:
    """The name of a node check, with its arguments if it is a partial."""
    if isinstance(check, partial):
        arguments = ', '.join(f'{k}={v!r}' for k, v in check.keywords.items())
        return f"{getattr(check.func, '__qualname__', check.func)}({arguments})"
    return getattr(check, '__qualname__', repr(check))


def _failed_check(individual: Individual) -> str:
    """Describes the first node check that an invalid individual fails."""
    G = individual.genome
    for node, selement in G.nodes(data='_selement'):
        for check in type(selement).NODE_CHECKS:
            if not check(NodeView(NodeReference(G, node))):
                return f"the check {_describe_check(check)} of {type(selement)!r} failed"
    return "the individual was not valid"
