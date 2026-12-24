# make_fitness

| 🖌️ |  |
| --- | --- |
| **Source** | [`fitness/basic.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/fitness/basic.py) |
| **Code time** | 15-Dec-2026 09:39:42 |
| **Commit** | [`508c893`](https://github.com/cad-polito-it/byron/commit/508c893b0830c585b2ffb8aaf923ae36f2993979) *fix(fitness): accept NumPy values, reject strings in make_fitness* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Converts the value returned by a fitness function into a fitness: an integer becomes an [`Integer`](Integer.md), a real number a [`Scalar`](Scalar.md), a sequence of them a [`Lexicographic`](Lexicographic.md). NumPy scalars and arrays are converted to Python numbers and lists first. It raises `TypeError` for any other type, strings and bytes included. Used by the evaluators and by the [`fitness_function`](../../registry/fitness_function.md) decorator.

## Pseudocode

```text
if data has tolist and is not an int or float: data ← data.tolist()     # [1]
if data is Integral: return Integer(int(data))                         # [2]
if data is Real: return Scalar(float(data))                            # [3]
if data is a Sequence, not a str or bytes: return Lexicographic(data)  # [4]
fail "can't convert"                                                   # [5]
```

## Implementation

```python
def make_fitness(data: Any) -> FitnessABC:
    # [step 1]
    # NumPy values; a Python number needs no conversion
    if hasattr(data, 'tolist') and not isinstance(data, (int, float)):
        data = data.tolist()
    # [step 2]
    # integers first: an Integral is also a Real
    if isinstance(data, numbers.Integral):
        return Integer(int(data))
    # [step 3]
    if isinstance(data, numbers.Real):
        return Scalar(float(data))
    # [step 4]
    # a string is a sequence, but not of numbers
    if isinstance(data, Sequence) and not isinstance(data, (str, bytes)):
        return Lexicographic(data)
    # [step 5]
    raise TypeError(
        f"Can't convert {data!r} ({type(data).__name__}) to a fitness: expected an integer, a real number,"
        + " or a sequence of them — check the value returned by the fitness function"
    )
```
