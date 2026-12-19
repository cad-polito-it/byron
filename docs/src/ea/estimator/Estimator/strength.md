> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Estimator.strength

Method of `Estimator`, defined in `src/byron/ea/estimator.py`.

## Overview

Returns the strength for the next operator: 1 (full exploration) until the best individual exceeds `_near`, then the current temperature. It also decides whether to switch to exploitation: when the best fitness improved, optionally only if the population is diverse enough according to its entropy. It updates the per-generation state first.

## Pseudocode

```text
self._update()                                                              # (1)
if _near is not None and population[0].fitness > _near:                     # (2)
    if best is None: best ← population[0].fitness                          # (3)
    if best ≥ population[0].fitness: exploit ← False                        # (4)
    else if use_entropy:                                                    # (5)
        if population.entropy ≥ ln(len(population) · (1 − temperature)):   # (5)
            best ← population[0].fitness;  exploit ← True                   # (5)
    else: best ← population[0].fitness;  exploit ← True                     # (6)
    return temperature                                                      # (7)
return 1                                                                    # (8)
```

## Steps

1. Update the clock, the temperature and the selectable operators.
2. Check whether the best individual (the population is sorted) is fitter than `_near`.
3. Remember the first such fitness as the best.
4. If the best has not improved, switch to exploration.
5. If it improved and entropy is used, switch to exploitation only if the entropy reaches `ln(n · (1 − temperature))`; a temperature of 1 or more makes the logarithm fail (known bug M8). The entropy does not measure diversity (known bug M3).
6. If it improved and entropy is not used, record the new best and exploit.
7. Return the current temperature, which `parameter_uniform_crossover` halves into its swap probability.
8. Below `_near`, return 1.
