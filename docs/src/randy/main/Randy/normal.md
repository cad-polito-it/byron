# Randy.normal

Method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Returns a value drawn from a normal distribution of mean `mu` and standard deviation `sigma`, 0 and 1 by default. The float parameters use it for their ES-like mutations (`_adapt_sigma`, `_normal_step`). A draw that raises still records the state, so the generator stays usable.

## Pseudocode

```text
assert self._check_saved_state();  assert sigma ≥ 0               # (1)
self._calls += 1                                                  # (2)
try: v ← gauss(mu, sigma)                                         # (2)
finally: assert self._save_state()                                # (3)
return v                                                          # (3)
```

## Steps

1. In paranoia mode, check that nobody else used the generator, and that the standard deviation is not negative.
2. Count the call, and draw with `random.Random.gauss` of the internal generator.
3. In paranoia mode, record the new state, even if the draw raised, and return the value.
