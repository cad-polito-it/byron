# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

# v1.1 / December 2026 / Claude Code (CC)

import copy
import random

import numpy as np
import pytest

import byron as byron
from byron.randy.main import Randy

BATCH_SIZE = 4096


def test_reproducibility() -> None:
    seed = random.randint(0, 1_000_000)
    byron.rrandom.seed(seed)
    v1 = [byron.rrandom.random_float() for _ in range(BATCH_SIZE)]
    v2 = [byron.rrandom.random_float() for _ in range(BATCH_SIZE)]
    byron.rrandom.seed(seed)
    v3 = [byron.rrandom.random_float() for _ in range(BATCH_SIZE)]
    assert v1 == v3
    assert v2 != v3
    byron.rrandom.seed()
    v4 = [byron.rrandom.random_float() for _ in range(BATCH_SIZE)]
    assert v1 != v4

    seed = random.randint(0, 1_000_000)
    byron.rrandom.seed(seed)
    v1 = [byron.rrandom.random_int(0, 1_000_000) for _ in range(BATCH_SIZE)]
    v2 = [byron.rrandom.random_int(0, 1_000_000) for _ in range(BATCH_SIZE)]
    byron.rrandom.seed(seed)
    v3 = [byron.rrandom.random_int(0, 1_000_000) for _ in range(BATCH_SIZE)]
    assert v1 == v3
    assert v2 != v3
    byron.rrandom.seed()
    v4 = [byron.rrandom.random_int(0, 1_000_000) for _ in range(BATCH_SIZE)]
    assert v1 != v4


def test_independence() -> None:
    seed = random.randint(0, 1_000_000)
    byron.rrandom.seed(seed)
    v1 = [byron.rrandom.random_float() for _ in range(BATCH_SIZE)]
    byron.rrandom.seed(seed)
    v2_1 = [byron.rrandom.random_float() for _ in range(BATCH_SIZE // 2)]
    _z1 = [random.random() for _ in range(BATCH_SIZE)]
    _z2 = [np.random.random() for _ in range(BATCH_SIZE)]
    v2_2 = [byron.rrandom.random_float() for _ in range(BATCH_SIZE // 2)]
    assert v1 == v2_1 + v2_2


def test_randy_choice() -> None:
    seq = ['apple', 'banana', 'cherry']
    values = set()
    for _ in range(BATCH_SIZE):
        val = byron.rrandom.choice(seq)
        values |= {val}
        assert val in seq
    assert values == set(seq)

    alphabet = "ABCDEFGHIJKLMNOPQRTUVWXYZ"
    for _ in range(10):
        for i, c in enumerate(alphabet):
            val = byron.rrandom.choice(alphabet, loc=i, strength=0)
            assert val == c


def test_randy_shuffle() -> None:
    base = list(range(1000))
    byron.rrandom.shuffle(base)
    assert base != list(range(1000))
    assert set(base) == set(list(range(1000)))


def test_seed_resets_the_state() -> None:
    """A reseeded engine is in the same state as a new one, counter included."""
    byron.rrandom.seed(17)
    [byron.rrandom.random_float(loc=0.5, strength=0.5) for _ in range(9)]
    byron.rrandom.seed(17)
    assert byron.rrandom.state == Randy(17).state
    assert byron.rrandom.state[1] == 0


def test_deepcopy() -> None:
    """A deep copy draws the same values as the original.

    Saving and loading the state goes through JSON instead (see
    `test/test_jsonable.py`). A shallow copy would share the generator.
    """
    byron.rrandom.seed(23)
    [byron.rrandom.random_float(loc=0.5, strength=0.5) for _ in range(9)]
    clone = copy.deepcopy(byron.rrandom)
    assert clone.state == byron.rrandom.state
    expected = [byron.rrandom.random_float(-1, 1, loc=0.1, strength=0.3) for _ in range(100)]
    assert [clone.random_float(-1, 1, loc=0.1, strength=0.3) for _ in range(100)] == expected


def test_empty_range_keeps_the_generator_usable() -> None:
    """An empty range raises, and the next draw still works (M14)."""
    randy = Randy(42)
    with pytest.raises(ValueError, match='empty range'):
        randy.random_int(3, 3)
    with pytest.raises(ValueError, match='empty range'):
        randy.choice([])
    assert 0 <= randy.random_int(0, 10) < 10


def test_choice_with_loc_and_no_strength() -> None:
    """A strength of None is 1.0, also with a `loc` (M14)."""
    randy = Randy(42)
    assert randy.choice([1, 2, 3], loc=1, strength=None) in (1, 2, 3)
    assert 0 <= randy.random_float(loc=0.5, strength=None) < 1
    assert 0 <= randy.random_int(0, 10) < 10


def test_failed_draw_keeps_the_generator_usable(monkeypatch: pytest.MonkeyPatch) -> None:
    """A draw that raises still records the state (M14)."""
    randy = Randy(42)

    def broken(*args: object) -> None:
        raise RuntimeError("broken")

    monkeypatch.setattr(randy._generator, 'randint', broken)
    with pytest.raises(RuntimeError):
        randy.random_int(0, 10)
    monkeypatch.undo()
    assert 0 <= randy.random_int(0, 10) < 10
