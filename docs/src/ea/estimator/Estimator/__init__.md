> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Estimator.__init__

Method of `Estimator`, defined in `src/byron/ea/estimator.py`.

## Overview

Sets up the adaptive choice of operators and of the mutation strength used by `simple_ea`. Operator choice is a successive-elimination bandit: each operator has upper and lower confidence bounds on its reward, computed from its global statistics; strength is a "temperature" that decreases while the best fitness improves near the target. `fitness` is the target fitness: with the default `None` exploitation never starts, and `_near` assumes a positive target to be maximized (known bug M8). `simple_ea` passes no target, and sets it with `set_target` once the type of the fitness values is known.

## Pseudocode

```text
self._population ← population                                                # (1)
self._operators ← {o.__name__: I(o, UCB 0, LCB 0) for o in operators}        # (1)
assert time_horizon > 0;  self._horizon ← time_horizon                       # (2)
self._time ← population.generation                                          # (2)
assert len(rewards) = 2;  self._rewards ← rewards                            # (3)
self._probabilities ← [(name, 1 / number of operators) for each operator]   # (4)
self._exploit ← False                                                        # (5)
assert temperature > 0;  self._temperature ← self._max_t ← temperature       # (5)
self._best ← None                                                            # (5)
set_target(fitness)                                                      # (6)
```

## Steps

1. Store the population and wrap each operator in a small record (`Estimator.I`) with its confidence bounds, keyed by the operator's name, so two operators with the same name collapse into one.
2. Store the time horizon (the maximum number of generations; `None` fails later) and start the clock at the current generation.
3. Store the two rewards: for an offspring better than a parent (0.7) and for any valid offspring (0.3).
4. Start with a uniform probability over all the operators.
5. Start in exploration mode, with the given temperature, also remembered as the maximum, and no best fitness.
6. Set the target and `_near` with `set_target`.
