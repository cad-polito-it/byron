#!/usr/bin/env python3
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

from math import sqrt

import byron

FITNESS_TYPES = [
    byron.fit.Scalar,
    byron.fit.Integer,
    byron.fit.Float,
]

MAGIC_NUMBERS = [
    ("42.1 vs. 42.2", 42.1, 42.2),
    ("2 vs. sqrt(2)**2", 2, sqrt(2) ** 2),
    ("3 vs. .1+.1+.1", 0.3, 0.1 + 0.1 + 0.1),
]


def run_comparison(type_, n1, n2):
    f1 = type_(n1)
    f2 = type_(n2)
    # the comparisons used to be shown with icecream's ic
    print(f"  {f1} == {f2}: {f1 == f2}")
    print(f"  {f1} < {f2}: {f1 < f2}")
    print(f"  {f1} > {f2}: {f1 > f2}")
    print(f"  {f1} << {f2}: {f1 << f2}")
    print(f"  {f1} >> {f2}: {f1 >> f2}")


def main():
    for d, n1, n2 in MAGIC_NUMBERS:
        for type_ in FITNESS_TYPES:
            print(f"{d}, {type_.__name__}")
            run_comparison(type_, n1, n2)
            type2_ = byron.fit.reverse_fitness(type_)
            print(f"{d}, {type2_.__name__}")
            run_comparison(type2_, n1, n2)


if __name__ == "__main__":
    main()
