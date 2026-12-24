# _normal_step

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter.py) |
| **Code time** | 22-Dec-2026 15:10:12 |
| **Commit** | [`a9b88ab`](https://github.com/cad-polito-it/byron/commit/a9b88ab9e9d4e497750d848bd2bc121c453d2dc6) *feat(parameters)!: split numeric parameters into integer and float* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Draws a value near `loc` from a normal distribution truncated to `[min_, max_)`: it draws `N(loc, sigma)` until the value falls in the range, at most 10 times (`_NORMAL_STEP_TRIES`), then clips the last draw to the range (the upper bound is excluded, so it clips to the float just below). Used by [`_float`](_float.md) and [`_float_array_parameter`](_float_array_parameter.md).

## Pseudocode

```text
value ← loc                                                    # [1]
repeat up to 10 times: value ← N(loc, sigma); if in range: return it   # [2]
return clip(value, min, nextafter(max, min))                   # [3]
```

## Implementation

```python
def _normal_step(loc, sigma, min_, max_) -> float:
    # [step 1]
    value = loc
    # [step 2]
    for _ in range(_NORMAL_STEP_TRIES):
        value = rrandom.normal(loc, sigma)
        if min_ <= value < max_:
            return value
    # [step 3]
    return min(max(value, min_), math.nextafter(max_, min_))
```
