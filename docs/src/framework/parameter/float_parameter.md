# float_parameter

Function.

| | |
| --- | --- |
| Source | `framework/parameter.py` |
| Code last changed | `a9b88ab`, 2026-12-22, version 0.8a2.dev0 (feat(parameters)!: split numeric parameters into integer and float) |
| Page written | 2026-12-24 |


## Overview

Class factory: a float parameter in the half-open range `[min_, max_)`, mutating as in an evolution strategy with its own standard deviation, `sigma` (0.8 by default) when the value is drawn, which adapts itself at each mutation (see [`_float`](_float.md) and [`_adapt_sigma`](_adapt_sigma.md)). Paranoia checks require numbers and a positive sigma.

## Implementation

```python
def float_parameter(min_: float, max_: float, *, sigma: float = 0.8) -> type[ParameterABC]:
    assert check_valid_type(min_, Number)
    assert check_valid_type(max_, Number)
    assert check_valid_type(sigma, Number)
    assert check_value_range(sigma, min_=math.ulp(0.0))  # (i.e., sigma > 0)
    return _float(float(min_), float(max_), float(sigma))
```
