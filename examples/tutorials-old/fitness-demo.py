#!/usr/bin/env python3
# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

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


def run_comparison(type_: type, n1: float, n2: float) -> None:
    """Prints how two fitness values of a type compare."""
    f1 = type_(n1)
    f2 = type_(n2)
    # the comparisons used to be shown with icecream's ic
    print(f"  {f1} == {f2}: {f1 == f2}")
    print(f"  {f1} < {f2}: {f1 < f2}")
    print(f"  {f1} > {f2}: {f1 > f2}")
    print(f"  {f1} << {f2}: {f1 << f2}")
    print(f"  {f1} >> {f2}: {f1 >> f2}")


def main() -> None:
    """Compares the fitness types on the magic numbers."""
    for d, n1, n2 in MAGIC_NUMBERS:
        for type_ in FITNESS_TYPES:
            print(f"{d}, {type_.__name__}")
            run_comparison(type_, n1, n2)
            type2_ = byron.fit.reverse_fitness(type_)
            print(f"{d}, {type2_.__name__}")
            run_comparison(type2_, n1, n2)


if __name__ == "__main__":
    main()
