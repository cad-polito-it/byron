# _adapt_sigma

Function.

| | |
| --- | --- |
| Source | `framework/parameter.py` |
| Code last changed | `a9b88ab`, 2026-12-22, version 0.8a2.dev0 (feat(parameters)!: split numeric parameters into integer and float) |
| Page written | 2026-12-24 |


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
