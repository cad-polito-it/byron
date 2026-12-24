# Lexicographic

Class

| | |
| --- | --- |
| Source | `fitness/basic.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |

## Overview

A [`Vector`](Vector.md) that builds its values from a sequence of plain numbers, each converted with `type_` ([`Scalar`](Scalar.md) by default), and compared lexicographically. It is the type that [`make_fitness`](make_fitness.md) gives to a sequence. In paranoia mode it is an error to give a non-sequence or an empty sequence. The tolerances of `Scalar` values are those of the default constructor.

## Known bugs

- **L29** (Low): the old docstring shows a `byron.fit.Vector(..., fitness_type=..., abs_tol=...)` API that does not exist.

## \_\_init\_\_

Converts the values to `type_`, then lets [`Vector`](Vector.md) store them.

### Pseudocode

```text
assert values is a non-empty Sequence                        # [1]
fitness_values ← [type_(v) for v ∈ values]                   # [2]
Vector.__init__(fitness_values)                              # [3]
```

### Implementation

```python
def __init__(self, values: Sequence[Any], type_: type[FitnessABC] = Scalar) -> None:
    # [step 1]
    # paranoia only
    assert check_valid_types(values, Sequence)
    assert values, f"{PARANOIA_VALUE_ERROR}: Can't convert empty sequence {values} to Lexicographic Fitness"
    # [step 2]
    fitness_values = [type_(v) for v in values]
    # [step 3]
    super().__init__(fitness_values)
```
