> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Estimator.from_json

Method of `Estimator`, defined in `src/byron/ea/estimator.py`.

## Overview

Restores the state saved by `to_json`, ignoring operators that no longer exist.

## Pseudocode

```text
self._time ← state.time                                                     # (1)
self._probabilities ← [(o, p) ∈ state.probabilities | o is a current operator]  # (2)
for (name, (ucb, lcb)) in state.bounds if name is current: set its bounds   # (3)
self._exploit ← state.exploit;  self._temperature ← state.temperature       # (4)
self._best ← fitness_from_json(state.best)                                  # (4)
```

## Steps

1. Restore the clock.
2. Restore the probabilities of the operators that still exist. If some were dropped, the probabilities no longer sum to 1, and `take` fails the paranoia check of `weighted_choice` until the next generation recomputes them.
3. Restore the confidence bounds of the existing operators.
4. Restore the exploitation flag, the temperature and the best fitness.
