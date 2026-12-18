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
# v1.1 / December 2026 / Claude Code (CC)

__all__ = ["random_individual"]

from collections import Counter
from collections.abc import Callable
from functools import partial

from byron.classes.frame import FrameABC
from byron.classes.individual import *
from byron.classes.node_reference import NodeReference
from byron.classes.node_view import NodeView
from byron.operators.graph_tools import *
from byron.registry import *
from byron.user_messages import *

# How many times an initializer tries before it gives up, see known bug L33
MAX_ATTEMPTS = 10_000


@genetic_operator(num_parents=None)
def random_individual(top_frame: type[FrameABC]) -> list[Individual]:
    """Generates a valid random individual from the top frame.

    Unrolls `top_frame` into a new individual, retrying until the result is
    valid, at most `MAX_ATTEMPTS` times.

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
    ByronError
        If no attempt gives a valid individual, e.g., because every
        production of a `bnf` rule is recursive, or a check can never hold;
        the message names the most frequent reason.
    """
    # NOTE[CC]: fix L33, give up instead of retrying forever, and say why
    # (18-dec-2026)
    reasons = Counter()
    for _ in range(MAX_ATTEMPTS):
        new_individual = Individual(top_frame)
        try:
            if unroll_individual(new_individual, top_frame) is not None:
                return [new_individual]
        except ByronOperatorFailure as failure:
            reasons[str(failure) or "the unrolling failed"] += 1
        else:
            reasons[_failed_check(new_individual)] += 1
    reason, count = reasons.most_common(1)[0]
    raise ByronError(
        f"no valid individual of {top_frame!r} in {MAX_ATTEMPTS:,} attempts: expected a grammar that can produce one"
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
