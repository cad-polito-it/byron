# ParameterPicker.__init__

Method of `ParameterPicker`, defined in `src/byron/ea/parameter_picker.py`.

## Overview

Sets up the parameters of `simple_ea`, which creates the picker at the start of a run with the keyword arguments of `parameters`: `mu`, the size of the population (10); `lambda_`, the operator calls of each generation that create something (20); `strength`, the initial strength of the mutations (0.5); and `tournament_size`, the number of contenders in the tournament that selects each parent (2; a fractional part is the probability of one more); and `max_generation`, the number of generations after which the run stops (100; `None` for no limit, 0 to stop right after the initialization; since 22-Dec-2026). In this version only `strength` adapts, see `update`; the others, `max_generation` included, stay constant. Unknown names raise `TypeError`, as for any keyword argument (the aliases `μ` and `λ` are resolved before, by `simple_ea`, with `canonical`); the values are checked by `from_json`, in paranoia mode only.

## Pseudocode

```text
values ← {};  calls ← aborts ← successes ← 0;  era ← deque(maxlen=ERA)                                  # (1)
from_json({mu, lambda_, strength, tournament_size, max_generation})                 # (2)
```

## Steps

1. Start with no values, and with no calls, aborts and successes of the last generation, and with an empty era (the deque of the last `ERA` generations, since 22-Dec-2026), see `update`.
2. Set and check all five through `from_json`, so that the checks live in one place.
