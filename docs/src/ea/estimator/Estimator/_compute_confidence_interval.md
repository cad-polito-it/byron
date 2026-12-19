> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Estimator._compute_confidence_interval

Private method of `Estimator`, defined in `src/byron/ea/estimator.py`.

## Overview

Computes the confidence bounds of the mean reward of an operator from its global statistics, and returns the maximum lower bound seen so far. The reward of a call is `0.7` per success (an offspring better than every parent, since the fix of known bug M23 on 18-Dec-2026) plus `0.3` per valid offspring; the radius is `sqrt(2 ln(horizon) / calls)`. The statistics are global, but `simple_ea` resets them when it starts a run, so consecutive runs in a process do not influence each other.

## Pseudocode

```text
s ← stats of the operator named op                                        # (1)
if s.calls = 0: UCB ← LCB ← 0;  return max_l                              # (1)
r ← sqrt(2 · ln(horizon) / s.calls)                                       # (2)
μ ← (s.successes · rewards[0] + s.offspring · rewards[1]) / s.calls       # (3)
UCB ← μ + r;  LCB ← μ − r                                                 # (4)
return max(LCB, max_l)                                                    # (5)
```

## Steps

1. An operator never called gets both bounds at 0, and does not change the maximum.
2. Compute the confidence radius.
3. Compute the mean reward per call.
4. Store the upper and lower bounds.
5. Return the larger of this lower bound and the previous maximum.
