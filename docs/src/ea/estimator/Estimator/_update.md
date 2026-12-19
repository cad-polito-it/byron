> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Estimator._update

Private method of `Estimator`, defined in `src/byron/ea/estimator.py`.

## Overview

Once per generation, adjusts the temperature and recomputes which operators can be chosen. In exploitation mode the temperature decreases by 5% while it is above 15% of its maximum, and increases by 5% otherwise. Operators whose upper confidence bound is below the best lower bound are excluded (successive elimination); every quarter of the horizon all operators are readmitted.

## Pseudocode

```text
if self._time < population.generation:                                    # (1)
    self._time ← population.generation                                    # (1)
    if exploit:                                                           # (2)
        if temperature > 0.15 · max_t: temperature × 0.95                 # (2)
        else: temperature × 1.05                                          # (2)
    max_l ← 0                                                             # (3)
    for (op, _) in probabilities: max_l ← _compute_confidence_interval(op, max_l)  # (3)
    V ← [o | o.UCB ≥ max_l]                                               # (4)
    probabilities ← [(o, 1 / |V|) for o in V]                             # (4)
    if time mod ceil(horizon / 4) = 0: probabilities ← uniform over all   # (5)
```

## Steps

1. Do nothing unless a new generation started; then advance the clock.
2. In exploitation mode, cool down the temperature, or heat it up slightly once it gets low.
3. Recompute the bounds of the operators that are currently selectable, and the maximum lower bound (at least 0). Excluded operators keep their old bounds.
4. Keep, with uniform probability, every operator whose upper bound reaches that maximum, including excluded ones whose old bound does.
5. Every quarter of the horizon (rounded up), readmit all operators with uniform probability.
