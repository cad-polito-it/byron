# FitnessABC.is_dominant

Method of `FitnessABC`, defined in `/src/byron/classes/fitness.py`.

## Overview

Tells whether this fitness dominates another one, a stable relation on which `>>` and `<<` are based. The default is `is_fitter`; a subclass whose `is_fitter` is randomized, or that implements multi-objective optimization, must redefine it. Populations are sorted, and operator statistics updated, with it.

## Pseudocode

```text
return self.is_fitter(other)  # (1)
```

## Steps

1. Return `is_fitter`.
