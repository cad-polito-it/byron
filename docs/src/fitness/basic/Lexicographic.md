# Lexicographic

| 🖌️ |  |
| --- | --- |
| **Source** | [`fitness/basic.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/fitness/basic.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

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
