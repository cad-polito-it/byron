> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Randy.random_int

Method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Returns an integer in `[a, b)`. With strength 1 or `None`, or without `loc`, the value is uniform; otherwise it is `loc` plus a rounded Gaussian perturbation whose width grows with the strength, redrawn uniformly if it falls out of the range. An empty range (`a = b`) raises `ValueError` before the state is touched, and a draw that raises still records the state, so the generator stays usable after any error. Before 18-Dec-2026 both errors left the generator unusable in paranoia mode, and a `None` strength with a location raised `TypeError` (M14).

## Pseudocode

```text
assert self._check_saved_state()                                  # (1)
assert _check_parameters(a, b, loc, strength)                     # (1)
if a ≥ b: raise ValueError                                        # (2)
if strength is None: strength ← 1                                 # (2)
self._calls += 1                                                  # (3)
try:                                                              # (3)
    if loc is None or strength = 1: v ← randint(a, b − 1)         # (4)
    else:                                                         # (5)
        σ ← _strength_to_scale(strength) · (b − a) / 2            # (5)
        v ← loc + round(gauss(0, σ))                              # (5)
        if v ∉ [a, b): v ← randint(a, b − 1)                      # (5)
finally: assert self._save_state()                                # (6)
return v                                                          # (6)
```

## Steps

1. In paranoia mode, check that nobody else used the generator, and check the arguments.
2. Reject an empty range with `ValueError`, before counting the call, with or without `-O`; a `None` strength means 1, i.e., `loc` is ignored.
3. Count the call, and draw.
4. Without a location or at full strength, draw uniformly in `[a, b)`.
5. Otherwise perturb the location with a rounded Gaussian whose standard deviation is the scale of the strength times half the width of the range; small strengths often round to no change. Out-of-range values are replaced by a uniform draw.
6. In paranoia mode, record the new state, even if the draw raised, and return the value.
