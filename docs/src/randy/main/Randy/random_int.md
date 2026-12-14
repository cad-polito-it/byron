# Randy.random_int

Method of `Randy`, defined in `/src/byron/randy/main.py`.

## Overview

Returns an integer in `[a, b)`. With strength 1, or without `loc`, the value is uniform; otherwise it is `loc` plus a rounded Gaussian perturbation whose width grows with the strength, redrawn uniformly if it falls out of the range. An empty range (`a = b`) raises `ValueError` after counting the call, which leaves the generator unusable in paranoia mode (PROBLEMS.md M14).

## Pseudocode

```text
assert self._check_saved_state()                                  # (1)
assert _check_parameters(a, b, loc, strength)                     # (1)
self._calls += 1                                                  # (2)
if loc is None or strength = 1: v ← randint(a, b − 1)             # (3)
else:                                                             # (4)
    σ ← _strength_to_scale(strength) · (b − a) / 2                # (4)
    v ← loc + round(gauss(0, σ))                                  # (4)
    if v ∉ [a, b): v ← randint(a, b − 1)                          # (4)
assert self._save_state()                                         # (5)
return v                                                          # (5)
```

## Steps

1. In paranoia mode, check that nobody else used the generator, and check the arguments.
2. Count the call.
3. Without a location or at full strength, draw uniformly in `[a, b)`.
4. Otherwise perturb the location with a rounded Gaussian whose standard deviation is the scale of the strength times half the width of the range; small strengths often round to no change. Out-of-range values are replaced by a uniform draw. A `None` strength with a location raises `TypeError` in `_strength_to_scale`.
5. In paranoia mode, record the new state, and return the value.
