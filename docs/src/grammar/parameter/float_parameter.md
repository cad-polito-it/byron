# float_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | 22-Dec-2026 15:10:12 |
| **Commit** | [`a9b88ab`](https://github.com/cad-polito-it/byron/commit/a9b88ab9e9d4e497750d848bd2bc121c453d2dc6) *feat(parameters)!: split numeric parameters into integer and float* *(plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 |

## Overview

Class factory: a float parameter in the half-open range `[min_, max_)`, mutating as in an evolution strategy with its own standard deviation, `sigma` (0.8 by default) when the value is drawn, which adapts itself at each mutation (see [`_float`](_float.md) and [`_adapt_sigma`](_adapt_sigma.md)). A value is drawn, when new and at each mutation of strength 1, from `initial_value`: a number, a tuple `(min, max)`, or, by default, the whole range. Paranoia checks require numbers, a positive sigma and an initial value within the range ([`_check_initial_value`](_check_initial_value.md)).

## Implementation

```python
def float_parameter(
    min_: float, max_: float, *, sigma: float = 0.8, initial_value: float | tuple[float, float] | None = None
) -> type[ParameterABC]:
    assert check_valid_type(min_, Number)
    assert check_valid_type(max_, Number)
    assert check_valid_type(sigma, Number)
    assert check_value_range(sigma, min_=math.ulp(0.0))  # (i.e., sigma > 0)
    if initial_value is None:
        return _float(float(min_), float(max_), float(sigma))
    assert _check_initial_value(initial_value, min_, max_, closed=False)
    if isinstance(initial_value, tuple):
        initial = (float(initial_value[0]), float(initial_value[1]))
    else:
        initial = float(initial_value)
    return _float(float(min_), float(max_), float(sigma), initial, repr(initial))
```
