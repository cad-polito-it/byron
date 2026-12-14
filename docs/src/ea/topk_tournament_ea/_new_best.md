# _new_best

Private function, defined in `/src/byron/ea/topk_tournament_ea.py`.

## Overview

Logs, at INFO level, the new best individual of the population, the generation and the number of fitness calls so far, prefixed by `TopK-TournamentEA`. It returns at once if INFO messages are disabled.

## Pseudocode

```text
if INFO is not enabled: return                                                         # (1)
log info '🍀 ' + population[0].describe(fitness, age) + generation + fitness_calls      # (2)
```

## Steps

1. Skip everything if the logger would drop INFO messages.
2. Log the description of the first individual, without structure and lineage, with the generation and the fitness calls.
