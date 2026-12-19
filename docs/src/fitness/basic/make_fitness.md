> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# make_fitness

Function, defined in `src/byron/fitness/basic.py`.

## Overview

Converts the plain value returned by a fitness function into a fitness object: an integer becomes `Integer`, a real number `Scalar`, a sequence of them `Lexicographic` (of `Scalar`s). NumPy scalars and arrays are converted to Python numbers and lists first. Any other value, strings included, raises a `TypeError` that names its type. `@fitness_function` and the EAs (for `max_fitness`) use it.

## Pseudocode

```text
if data has tolist() and is not an int or a float: data ← data.tolist()   # (1)
if data is a numbers.Integral: return Integer(int(data))                   # (2)
if data is a numbers.Real: return Scalar(float(data))                      # (3)
if data is a Sequence, but not a str or bytes: return Lexicographic(data)  # (4)
raise TypeError                                                            # (5)
```

## Steps

1. Convert NumPy values: a scalar such as `numpy.int64(3)` becomes `3`, an array becomes a list.
2. Wrap an integer (including a `bool`) in `Integer`.
3. Wrap any other real number, e.g. a `float` or a `Fraction`, in `Scalar`, with the default tolerances.
4. Wrap a sequence in `Lexicographic`, converting each element to `Scalar`. Strings and bytes are rejected, although they are sequences.
5. Anything else raises `TypeError`, naming the value and its type.
