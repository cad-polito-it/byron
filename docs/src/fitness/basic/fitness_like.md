# fitness_like

| 🖌️ |  |
| --- | --- |
| **Source** | [`fitness/basic.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/fitness/basic.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Converts a value into a fitness of the same type as a sample, so that it can be compared with it: a [`Scalar`](Scalar.md) keeps its tolerances, a reversed fitness stays reversed, and the items of a [`Vector`](Vector.md) are converted like the items of the sample. [`simple_ea`](../../ea/simple_ea/simple_ea.md) uses it to turn `max_fitness` into the type that the fitness function returns (known bug M2). It raises `TypeError` if the value cannot be converted; in paranoia mode it asserts that the result is comparable with the sample.

## Pseudocode

```text
cls ← type(sample)                                                                   # [1]
if sample is a Scalar: result ← cls(value, its rel_tol, its abs_tol)                  # [2]
elif sample is a Lexicographic: result ← cls(list(value), type of its first value)    # [3]
elif sample is a Vector: result ← cls([fitness_like(v, s) for pairs])                 # [4]
else: result ← cls(value)                                                            # [5]
on TypeError or ValueError: fail "can't convert"                                      # [6]
assert result is comparable with sample                                              # [7]
return result                                                                        # [8]
```

## Implementation

```python
def fitness_like(value: Any, sample: FitnessABC) -> FitnessABC:
    # [step 1]
    # a subclass, whose constructor takes the arguments
    cls: Any = type(sample)
    try:
        # [step 2]
        # the order matters: Lexicographic is a Vector, a reversed Scalar is a
        # Scalar
        if isinstance(sample, Scalar):
            result = cls(value, rel_tol=sample._rel_tol, abs_tol=sample._abs_tol)
        # [step 3]
        elif isinstance(sample, Lexicographic):
            result = cls(list(value), type_=type(sample._values[0]))
        # [step 4]
        # strict: the lengths must agree
        elif isinstance(sample, Vector):
            result = cls([fitness_like(v, s) for v, s in zip(value, sample._values, strict=True)])
        # [step 5]
        else:
            result = cls(value)
    except (TypeError, ValueError) as problem:
        # [step 6]
        raise TypeError(
            f"Can't convert {value!r} to a fitness like {sample!r} ({cls.__name__}): {problem}"
            + " — give a fitness of that type, or a value it can be built from"
        ) from problem
    # [step 7]
    # paranoia only
    assert result.check_comparable(sample)
    # [step 8]
    return result
```
