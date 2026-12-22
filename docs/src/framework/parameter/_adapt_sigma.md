# _adapt_sigma

Private function, defined in `src/byron/framework/parameter.py`.

## Overview

Changes the standard deviation of a float mutation by a log-normal factor, the self-adaptation of an evolution strategy, with the strength as learning rate: with strength 0 sigma does not change, and the larger the strength, the larger the change, up or down with the same probability. The result is clamped, so that sigma can neither vanish nor exceed the width of the range. Used by the `mutate` of the classes of `_float` and `_float_array_parameter`.

## Pseudocode

```text
σ' ← sigma · exp(strength · normal(0, 1))                       # (1)
return min(width, max(width · _SIGMA_MIN_FRACTION, σ'))         # (2)
```

## Steps

1. Multiply sigma by `exp(τ · N(0, 1))`, with `τ = strength`, drawing the normal with `rrandom.normal`. The factor is log-normal: its median is 1, and it is as likely to halve sigma as to double it.
2. Clamp the result to `[width · 10⁻¹², width]` (`_SIGMA_MIN_FRACTION`), where `width` is `max_ − min_`: a sigma larger than the range only leads to redraws in `_normal_step`, and one close to 0 would freeze the value. The initial sigma is not clamped, so the first mutation brings a sigma larger than the range back to the width.
