# Population.operators

Property of `Population`, with a setter, defined in `/src/byron/classes/population.py`.

## Overview

The genetic operators (mutations and crossovers) used after the first generation, set by the EAs. Reading it before it was set raises `AttributeError`.

## Pseudocode

```text
get:
    return self._operators               # (1)
set(value):
    assert value is not empty            # (2)
    self._operators ← list(value)        # (2)
```

## Steps

1. The getter returns the stored list itself.
2. The setter checks, in paranoia mode, that at least one operator is given, and stores a copy as a list.
