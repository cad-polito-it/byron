# Randy.random_float

Method of `Randy`, defined in `/src/byron/randy/main.py`.

## Overview

Returns a float in `[a, b)`. With strength 1, or without `loc`, the value is uniform; otherwise it is `loc` plus a Gaussian perturbation whose width grows with the strength, redrawn uniformly if it falls out of the range. Numeric parameters use it for their mutations.

## Pseudocode

```text
assert self._check_saved_state()                                  # (1)
assert _check_parameters(a, b, loc, strength)                     # (1)
self._calls += 1                                                  # (2)
if loc is None or strength = 1: v ← uniform in [a, b)             # (3)
else:                                                             # (4)
    σ ← _strength_to_scale(strength) · (b − a)                    # (4)
    v ← loc + gauss(0, σ)                                         # (4)
    if v ∉ [a, b): v ← uniform in [a, b)                          # (4)
assert self._save_state()                                         # (5)
return v                                                          # (5)
```

## Steps

1. In paranoia mode, check that nobody else used the generator, and check the arguments.
2. Count the call before drawing; if the draw raises, the recorded state is stale and the generator is unusable in paranoia mode (PROBLEMS.md M14).
3. Without a location or at full strength, draw uniformly.
4. Otherwise perturb the location with a Gaussian whose standard deviation is the scale of the strength times the width of the range; with strength 0 it is 0, so the value does not change. Out-of-range values are replaced by a uniform draw.
5. In paranoia mode, record the new state, and return the value.
