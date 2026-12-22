# float_parameter

Factory function, defined in `src/byron/framework/parameter.py`.

## Overview

Returns the class of a floating-point parameter in the half-open range `[min_, max_)`. It mutates as in an evolution strategy: each instance has its own standard deviation, `sigma` (0.8 by default, in the units of the value) when the value is drawn, that adapts itself at each mutation (see `_float`). Equal arguments return the same class. Before 22-Dec-2026 it had no `sigma`, and its mutation was a perturbation of `rrandom.random_float`.

## Pseudocode

```text
assert min_, max_ and sigma are Numbers, and sigma > 0                  # (1)
return _float(float(min_), float(max_), float(sigma))                   # (2)
```

## Steps

1. In paranoia mode, check that the bounds and sigma are numbers, and that sigma is positive (`sigma ≥ math.ulp(0.0)`).
2. Convert them to `float` and return the cached float class.
