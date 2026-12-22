# _normal_step

Private function, defined in `src/byron/framework/parameter.py`.

## Overview

Draws a value near `loc` from a normal distribution of standard deviation `sigma`, truncated to the half-open range `[min_, max_)`: out-of-range draws are redrawn, at most `_NORMAL_STEP_TRIES` times (10), and then the last one is clipped to the range. Used by the `mutate` of the classes of `_float` and `_float_array_parameter`, after `_adapt_sigma`.

## Pseudocode

```text
for _NORMAL_STEP_TRIES times:                                   # (1)
    v ← normal(loc, sigma)                                      # (1)
    if min_ ≤ v < max_: return v                                # (1)
return v clipped to [min_, nextafter(max_, min_)]               # (2)
```

## Steps

1. Draw with `rrandom.normal(loc, sigma)` and return the first value in the range. Redrawing gives a truncated normal, without the bias toward the bounds of a clip or the jump of a uniform redraw (which `rrandom.random_float` does).
2. If every draw falls out of the range, which is likely only when `loc` is at a bound and sigma is large, clip the last one: to `min_`, or to the largest float below `max_`, since the upper bound is excluded.
