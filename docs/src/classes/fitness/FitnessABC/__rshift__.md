# FitnessABC.__rshift__

Method of `FitnessABC`, defined in `/src/byron/classes/fitness.py`.

## Overview

`a >> b` means that `a` dominates `b`, according to `is_dominant`: a stable relation, used to sort populations and to update operator statistics.

## Pseudocode

```text
return self.is_dominant(other)  # (1)
```

## Steps

1. Return `is_dominant`.
