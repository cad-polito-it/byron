# Scalar

| 🖌️ |  |
| --- | --- |
| **Source** | [`fitness/basic.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/fitness/basic.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

A floating-point fitness with approximate equality, a subclass of [`FitnessABC`](../../classes/fitness/FitnessABC.md) and of `float`; larger is better. Two values are distinguishable only if they differ by more than the relative and absolute tolerances (`rel_tol`, default 1e-09, and `abs_tol`, default 0), as in `math.isclose` (PEP 485); the fitter of two indistinguishable values is none. It is the type that [`make_fitness`](make_fitness.md) gives to a real number. The comparison checks (in paranoia mode) that both values have the same tolerances.

## \_\_new\_\_

Builds the `float`; the tolerances are stored by `__init__`.

```python
def __new__(cls, *args: Any, **kw: Any) -> Self:
    return float.__new__(cls, *args, **kw)
```

## \_\_init\_\_

Stores the tolerances.

```python
def __init__(self, argument: float, rel_tol: float = 1e-09, abs_tol: float = 0) -> None:
    self._rel_tol = rel_tol
    self._abs_tol = abs_tol
```

## \_decorate

Returns the text of the value in the general format.

```python
def _decorate(self) -> str:
    return format(self, "g")
```

## to\_json

Returns the fitness, with its tolerances, as JSON-able data, after checking that it is a built-in `Scalar` (possibly reversed), see [`_check_serializable`](_check_serializable.md).

```python
def to_json(self) -> dict:
    _check_serializable(self, Scalar)
    return {'type': 'Scalar', 'value': float(self), 'rel_tol': self._rel_tol, 'abs_tol': self._abs_tol}
```

## is\_distinguishable

Tells whether two fitness values differ beyond the tolerances of the first.

### Pseudocode

```text
assert comparable(other)                                              # [1]
return ¬isclose(self, other, rel_tol, abs_tol)                        # [2]
```

### Implementation

```python
def is_distinguishable(self, other: FitnessABC) -> bool:
    # [step 1]
    # paranoia only
    assert self.check_comparable(other)
    # [step 2]
    return not isclose(float(self), float(other), rel_tol=self._rel_tol, abs_tol=self._abs_tol)
```

## is\_fitter

Tells whether the value is larger than the other and distinguishable from it (`!=` is the comparison of [`FitnessABC`](../../classes/fitness/FitnessABC.md), which uses the tolerances).

### Pseudocode

```text
assert comparable(other)                          # [1]
return self ≠ other ∧ self > other                # [2]
```

### Implementation

```python
def is_fitter(self, other: FitnessABC) -> bool:
    # [step 1]
    # paranoia only
    assert self.check_comparable(other)
    # [step 2]
    return self != other and float(self) > float(other)
```

## check\_comparable

Checks, in paranoia mode, that two fitness values may be compared: the checks of the parent, and equal absolute and relative tolerances if both are `Scalar`. It always returns True, so that it can be used in an `assert`.

### Pseudocode

```text
assert super().check_comparable(other)                        # [1]
assert other is not a Scalar ∨ same abs_tol                   # [2]
assert other is not a Scalar ∨ same rel_tol                   # [3]
return True                                                   # [4]
```

### Implementation

```python
def check_comparable(self, other: Scalar) -> bool:
    # [step 1]
    assert super().check_comparable(other)
    # [step 2]
    assert not isinstance(other, self.__class__) or self._abs_tol == other._abs_tol, (
        f"{PARANOIA_VALUE_ERROR}: Different absolute tolerance:"
        + f" {float(self)}±{self._abs_tol} vs. {float(other)}±{other._abs_tol}"
    )
    # [step 3]
    assert not isinstance(other, self.__class__) or self._rel_tol == other._rel_tol, (
        f"{PARANOIA_VALUE_ERROR}: Different relative tolerance:"
        + f" {float(self)}±{self._rel_tol}r vs. {float(other)}±{other._rel_tol}r"
    )
    # [step 4]
    return True
```
