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

import random

import numpy as np

import byron as byron

BATCH_SIZE = 4096


def test_reproducibility():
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


def test_independence():
    seed = random.randint(0, 1_000_000)
    byron.rrandom.seed(seed)
    v1 = [byron.rrandom.random_float() for _ in range(BATCH_SIZE)]
    byron.rrandom.seed(seed)
    v2_1 = [byron.rrandom.random_float() for _ in range(BATCH_SIZE // 2)]
    z1 = [random.random() for _ in range(BATCH_SIZE)]
    z2 = [np.random.random() for _ in range(BATCH_SIZE)]
    v2_2 = [byron.rrandom.random_float() for _ in range(BATCH_SIZE // 2)]
    assert v1 == v2_1 + v2_2


def test_randy_choice():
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


def test_randy_shuffle():
    base = list(range(1000))
    byron.rrandom.shuffle(base)
    assert base != list(range(1000))
    assert set(base) == set(list(range(1000)))
