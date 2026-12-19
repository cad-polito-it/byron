> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Estimator.set_target

Method of `Estimator`, defined in `src/byron/ea/estimator.py`.

## Overview

Sets the target fitness and `_near`, the fitness above which exploitation may start: the target scaled by the initial temperature, of the same type as the target. `__init__` calls it with its `fitness` argument; `simple_ea` calls it again once the target has the type of the fitness values (see known bug M2, fixed on 17-Dec-2026). `_near` assumes a positive target to be maximized (known bug M8).

## Pseudocode

```text
_near ← None if fitness is None else fitness_like(fitness · _max_t, fitness)  # (1)
```

## Steps

1. Without a target, `_near` is `None`, and `strength` always returns 1. Otherwise, scale the target by the initial temperature, `_max_t`, which does not change during the run, and convert the product back to the type of the target with `fitness_like`, so that a `Scalar` keeps its tolerances and a reversed fitness stays reversed; before 17-Dec-2026 the conversion dropped them. A `Vector` target cannot be scaled (known bug L10).
