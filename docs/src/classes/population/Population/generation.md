# Population.generation

Property of `Population`, with a setter, defined in `/src/byron/classes/population.py`.

## Overview

The current generation number. It starts at −1 and is incremented by every `+=`, i.e., every time a batch of new individuals is added; the EAs add one batch per generation. It is the birth generation of the individuals added in that batch.

## Pseudocode

```text
get:
    return self._generation      # (1)
set(value):
    self._generation ← value     # (2)
```

## Steps

1. The getter returns the counter.
2. The setter stores any value, without checks.
