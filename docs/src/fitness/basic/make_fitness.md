# make_fitness

Function, defined in `/src/byron/fitness/basic.py`.

## Overview

Converts the plain value returned by a fitness function into a fitness object: an `int` becomes `Integer`, a `float` becomes `Scalar`, a sequence becomes `Lexicographic` (of `Scalar`s). Other types fail with a misleading error, and strings are treated as sequences (known bug M1). `@fitness_function` and the EAs (for `target_fitness`) use it.

## Pseudocode

```text
if data is an int: return Integer(data)                # (1)
if data is a float: return Scalar(data)                # (2)
if data is a Sequence: return Lexicographic(data)      # (3)
assert data is a Sequence, an int or a float           # (4)
```

## Steps

1. Wrap an `int` (including a `bool`) in `Integer`.
2. Wrap a `float` in `Scalar`, with the default tolerances.
3. Wrap a sequence in `Lexicographic`, converting each element to `Scalar`; a string such as `'12'` becomes `(1.0, 2.0)`.
4. Anything else, e.g. a NumPy number, reaches an `assert` whose message calls `type()` without arguments, so the user sees `TypeError: type() takes 1 or 3 arguments`; with `-O`, the function returns `None`.
