# Estimator._compute_confidence_interval

Private method of `Estimator`, defined in `/src/byron/ea/estimator.py`.

## Overview

Computes the confidence bounds of the mean reward of an operator from its global statistics, and returns the maximum lower bound seen so far. The reward of a call is `0.7` per success (an offspring better than a parent) plus `0.3` per valid offspring; the radius is `sqrt(2 ln(horizon) / calls)`. The statistics are global, so consecutive runs in a process influence each other (known bug M12), and successes over-reward crossovers (PROBLEMS.md M13).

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
