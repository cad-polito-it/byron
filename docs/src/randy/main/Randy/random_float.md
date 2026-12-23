# Randy.random_float

> **OUTDATED:** the code changed after this note was written. Run `/describe-function Randy.random_float` to update it.

Method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Returns a float in `[a, b)`. With strength 1 or `None`, or without `loc`, the value is uniform; otherwise it is `loc` plus a Gaussian perturbation whose width grows with the strength, redrawn uniformly if it falls out of the range. Float parameters use it, without `loc`, for their uniform draws; their mutations use `normal` (before 22-Dec-2026 they used this perturbation). A draw that raises still records the state, so the generator stays usable.

## Pseudocode

```text
assert self._check_saved_state()                                  # (1)
assert _check_parameters(a, b, loc, strength)                     # (1)
if strength is None: strength ← 1                                 # (2)
self._calls += 1                                                  # (2)
try:                                                              # (2)
    if loc is None or strength = 1: v ← uniform in [a, b)         # (3)
    else:                                                         # (4)
        σ ← _strength_to_scale(strength) · (b − a)                # (4)
        v ← loc + gauss(0, σ)                                     # (4)
        if v ∉ [a, b): v ← uniform in [a, b)                      # (4)
finally: assert self._save_state()                                # (5)
return v                                                          # (5)
```

## Steps

1. In paranoia mode, check that nobody else used the generator, and check the arguments.
2. A `None` strength means 1, i.e., `loc` is ignored. Count the call, and draw. Before 18-Dec-2026 a draw that raised left the recorded state stale, and the generator unusable in paranoia mode (M14).
3. Without a location or at full strength, draw uniformly.
4. Otherwise perturb the location with a Gaussian whose standard deviation is the scale of the strength times the width of the range; with strength 0 it is 0, so the value does not change. Out-of-range values are replaced by a uniform draw.
5. In paranoia mode, record the new state, even if the draw raised, and return the value.
