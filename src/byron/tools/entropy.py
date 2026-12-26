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

__all__ = ['calculate_delta_entropies', 'calculate_entropy']

import math
from collections import Counter
from collections.abc import Iterable, Sequence

# NOTE[GX]: rewritten from scratch: the messages are counters of symbols, put
# together with their multiplicity, and each one has the variation of the
# entropy it causes. Fix L39, the variations were wrong with repeated symbols,
# and only printed (26-dec-2026)


def calculate_entropy(messages: Iterable[Counter[int]]) -> float:
    """Calculates the Shannon entropy of the messages, put together, in bits.

    Parameters
    ----------
    messages : iterable of Counter
        The number of occurrences of each symbol, for each message.

    Returns
    -------
    float
        The entropy, 0 if there are no symbols.
    """
    whole = _merge(messages)
    return _entropy(whole.total(), math.fsum(_weight(c) for c in whole.values()))


def calculate_delta_entropies(messages: Sequence[Counter[int]]) -> list[float]:
    """Calculates the variation of the entropy caused by each message.

    It is the entropy of all the messages minus the entropy without that one:
    positive if the message adds diversity, negative if it reduces it. It does
    not depend on the order of the messages.

    Parameters
    ----------
    messages : sequence of Counter
        The number of occurrences of each symbol, for each message.

    Returns
    -------
    list of float
        The variations, in bits, in the order of the messages.
    """
    whole = _merge(messages)
    total, weights = whole.total(), math.fsum(_weight(c) for c in whole.values())
    entropy = _entropy(total, weights)
    # without a message, only the weights of its own symbols change
    return [
        entropy
        - _entropy(
            total - m.total(), weights + math.fsum(_weight(whole[s] - c) - _weight(whole[s]) for s, c in m.items())
        )
        for m in messages
    ]


def _merge(messages: Iterable[Counter[int]]) -> Counter[int]:
    """Puts the messages together, adding up the occurrences."""
    whole = Counter()
    for m in messages:
        whole.update(m)
    return whole


def _weight(count: int) -> float:
    """Returns the term `c log2(c)` of a symbol that occurs `c` times."""
    return count * math.log2(count) if count else 0.0


def _entropy(total: int, weights: float) -> float:
    """Returns the entropy, given the sums of the counts and of the weights.

    With `N` symbols, `-sum(c/N log2(c/N))` is `log2(N) - sum(c log2(c)) / N`.
    """
    # never negative, not even because of the rounding
    return max(0.0, math.log2(total) - weights / total) if total else 0.0
