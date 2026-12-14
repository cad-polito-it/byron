# _new_best

Private function, defined in `/src/byron/ea/vanilla_ea.py`.

## Overview

Logs, at INFO level, the new best individual of the population, with its fitness and age, prefixed by `VanillaEA`. The `evaluator` argument is not used.

## Pseudocode

```text
log info '🍀 ' + population[0].describe(fitness, age)  # (1)
```

## Steps

1. Log the description of the first individual, without structure and lineage. Unlike the other EAs, the description is computed even if INFO messages are disabled.
