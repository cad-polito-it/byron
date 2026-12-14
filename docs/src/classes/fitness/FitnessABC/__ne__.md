# FitnessABC.__ne__

Method of `FitnessABC`, defined in `/src/byron/classes/fitness.py`.

## Overview

Two fitness values are different if their difference is perceivable, according to `is_distinguishable`.

## Pseudocode

```text
return self.is_distinguishable(other)  # (1)
```

## Steps

1. Return `is_distinguishable`.
