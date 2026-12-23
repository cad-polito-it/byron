# _new_best

> **OUTDATED:** the code changed after this note was written. Run `/describe-function _new_best` to update it.

Private function, defined in `src/byron/ea/simple_ea.py`.

## Overview

Logs, at INFO level, the new best individual of the population (with its fitness and age), the generation and the number of fitness calls so far. It returns at once if INFO messages are disabled, to avoid computing the description.

## Pseudocode

```text
if INFO is not enabled: return                                                         # (1)
log info '🍀 ' + population[0].describe(fitness, age) + generation + fitness_calls      # (2)
```

## Steps

1. Skip everything if the logger would drop INFO messages.
2. Log the description of the first individual (the population is sorted), without structure and lineage, with the generation and the evaluator's fitness calls formatted with thousands separators.
