> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# fitness_like

Function, defined in `src/byron/fitness/basic.py`, exported as `byron.fit.fitness_like`.

## Overview

Converts a value into a fitness of the same type as a sample, so that the two can be compared: a `Scalar` keeps the tolerances of the sample, a reversed fitness stays reversed, and the items of a `Vector` are converted like the items of the sample. `simple_ea` uses it to turn `max_fitness` into the type the fitness function returns, and the `Estimator` to build `_near`. Added on 17-Dec-2026, with the fix of known bug M2.

## Pseudocode

```text
C ← type(sample)                                                              # (1)
try:                                                                          # (2)
    if sample is a Scalar: r ← C(value, rel_tol = sample's, abs_tol = sample's)  # (2)
    else if a Lexicographic: r ← C(list(value), type_ = type of sample's first item)  # (2)
    else if a Vector: r ← C([fitness_like(v, s) for (v, s) in zip(value, sample's items, strict)])  # (2)
    else: r ← C(value)                                                        # (2)
on TypeError or ValueError: raise TypeError, with a hint                      # (3)
assert r.check_comparable(sample)                                             # (4)
return r                                                                      # (4)
```

## Steps

1. Take the class of the sample, which may be a reversed class made by `reverse_fitness`: its constructor is that of the class it reverses.
2. Build the new fitness: a `Scalar` (or a subclass, such as its reversed version) with the tolerances of the sample; a `Lexicographic` with the type of the items of the sample; a plain `Vector` item by item, which requires as many values as items; any other class from the value alone (`Integer`, `Float`).
3. If the value cannot be converted, raise `TypeError`, naming the value and the type, and suggesting to give a fitness of that type.
4. In paranoia mode, check that the result can be compared with the sample, then return it. Converting a fractional value into an `Integer` truncates it.
