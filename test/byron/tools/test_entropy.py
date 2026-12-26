# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests of the entropy of a set of messages."""

import math
from collections import Counter

import pytest

from byron.tools.entropy import calculate_delta_entropies, calculate_entropy

MESSAGES = [Counter('aabc'), Counter('abbbd'), Counter('aabc'), Counter('xyz'), Counter()]


def reference_entropy(messages: list[Counter]) -> float:
    """The entropy straight from its definition."""
    whole = Counter(s for m in messages for s in m.elements())
    return -sum(c / whole.total() * math.log2(c / whole.total()) for c in whole.values())


@pytest.mark.parametrize(
    ('messages', 'expected'),
    [([], 0), ([Counter()], 0), (['aaa'], 0), (['aaa', 'a'], 0), (['ab'], 1), (['ab', 'cd'], 2), (['aab', 'c'], 1.5)],
)
def test_known_values(messages: list, expected: float) -> None:
    assert calculate_entropy(Counter(m) for m in messages) == pytest.approx(expected)


def test_entropy_matches_its_definition() -> None:
    assert calculate_entropy(MESSAGES) == pytest.approx(reference_entropy(MESSAGES))


def test_delta_entropies_leave_one_out() -> None:
    expected = [
        reference_entropy(MESSAGES) - reference_entropy(MESSAGES[:i] + MESSAGES[i + 1 :]) for i in range(len(MESSAGES))
    ]
    assert calculate_delta_entropies(MESSAGES) == pytest.approx(expected)
    assert calculate_delta_entropies(MESSAGES[::-1]) == pytest.approx(expected[::-1])


def test_delta_entropy_of_the_only_message() -> None:
    assert calculate_delta_entropies([]) == []
    assert calculate_delta_entropies([Counter('aab')]) == pytest.approx([calculate_entropy([Counter('aab')])])


def test_messages_are_not_modified() -> None:
    messages = [Counter(m) for m in MESSAGES]
    calculate_entropy(messages)
    calculate_delta_entropies(messages)
    assert messages == MESSAGES
