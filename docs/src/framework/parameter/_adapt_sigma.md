# _adapt_sigma

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter.py) |
| **Code time** | 22-Dec-2026 15:10:12 |
| **Commit** | [`a9b88ab`](https://github.com/cad-polito-it/byron/commit/a9b88ab9e9d4e497750d848bd2bc121c453d2dc6) *feat(parameters)!: split numeric parameters into integer and float* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Changes a standard deviation by a log-normal factor: the new value is `sigma · exp(strength · N(0, 1))`, the self-adaptation of an evolution strategy with the strength as learning rate, clamped to `[width · 1e-12, width]`, so sigma can neither vanish nor exceed the width of the range. The normal draw comes from `rrandom`. Used by [`_float`](_float.md) and [`_float_array_parameter`](_float_array_parameter.md).

## Pseudocode

```text
new ← sigma · exp(strength · N(0, 1))                       # [1]
return clamp(new, width · _SIGMA_MIN_FRACTION, width)       # [2]
```

## Implementation

```python
def _adapt_sigma(sigma: float, strength: float, width: float) -> float:
    # [step 1]
    new_sigma = sigma * math.exp(strength * rrandom.normal())
    # [step 2]
    return min(width, max(width * _SIGMA_MIN_FRACTION, new_sigma))
```
