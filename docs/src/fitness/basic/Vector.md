# Vector

Class

| | |
| --- | --- |
| Source | `fitness/basic.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |

## Overview

A fitness made of a sequence of fitness values, compared lexicographically through `list` comparison: the first value that differs decides. Two vectors are distinguishable if any pair of values is. [`Lexicographic`](Lexicographic.md) is its subclass that builds the values from plain numbers. It is serialized by `to_json` as the list of the serialized values, and rebuilt by [`fitness_from_json`](fitness_from_json.md).

The comparability check is defined as `cheeck_comparable` (a typo), so the check of `is_distinguishable` is the one of [`FitnessABC`](../../classes/fitness/FitnessABC.md), and vectors of different lengths are not detected (see `extras/known-bugs.md`); `__mul__` returns a list of values, not a `Vector` (not reported there).

## Known bugs

- **L10** (Low): `cheeck_comparable` is a typo, so vectors of different lengths are never detected, and `__mul__` returns a `list` instead of a `Vector`.

## \_\_init\_\_

Stores the values as a tuple.

```python
def __init__(self, values: Sequence[FitnessABC]) -> None:
    self._values = tuple(values)
```

## cheeck\_comparable

Checks, in paranoia mode, that two vectors have the same length and comparable values. The name is a typo of `check_comparable`, so nothing calls it.

### Pseudocode

```text
assert |self| = |other|                                       # [1]
assert ∀ pairs (v1, v2): v1.check_comparable(v2)              # [2]
return True                                                   # [3]
```

### Implementation

```python
def cheeck_comparable(self, other: Vector) -> bool:
    # [step 1]
    assert len(self._values) == len(other._values), (
        f"{PARANOIA_VALUE_ERROR}: can't compare fitness vectors of different sizes ({self} vs. {other})"
    )
    # [step 2]
    assert all(v1.check_comparable(v2) for v1, v2 in zip(self, other))
    # [step 3]
    return True
```

## is\_distinguishable

Tells whether any pair of values is distinguishable.

```python
def is_distinguishable(self, other: Vector) -> bool:
    assert self.check_comparable(other)
    return any(v1.is_distinguishable(v2) for v1, v2 in zip(self, other))
```

## is\_fitter

Tells whether the vector is lexicographically greater than the other. The check is not in an `assert`, so it runs always.

```python
def is_fitter(self, other: Vector) -> bool:
    self.check_comparable(other)
    return list(self) > list(other)
```

## \_decorate

Returns the values, decorated, in parentheses.

```python
def _decorate(self) -> str:
    return "(" + ", ".join(e._decorate() for e in self) + ")"
```

## \_\_iter\_\_

Magic method.

## to\_json

Returns the fitness as JSON-able data: its type name (`Vector` or [`Lexicographic`](Lexicographic.md)) and the list of the serialized values, after checking that it is a built-in class, see [`_check_serializable`](_check_serializable.md).

```python
def to_json(self) -> dict:
    name = 'Lexicographic' if isinstance(self, Lexicographic) else 'Vector'
    _check_serializable(self, Lexicographic if isinstance(self, Lexicographic) else Vector)
    return {'type': name, 'values': [v.to_json() for v in self._values]}
```

## \_\_hash\_\_

Magic method.

## \_\_mul\_\_

Scales the values by a number (checked in paranoia mode). It returns the list of scaled values, not a `Vector`.

```python
def __mul__(self, other: float) -> Vector:
    assert isinstance(other, (int, float)), f"{PARANOIA_TYPE_ERROR}: Can't multiply Vector by {type(other)}"
    scaled_values = [v * other for v in self._values]
    return scaled_values
```
