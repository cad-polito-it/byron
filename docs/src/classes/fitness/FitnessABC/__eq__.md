# FitnessABC.__eq__

Method of `FitnessABC`, defined in `/src/byron/classes/fitness.py`.

## Overview

Two fitness values are equal if their difference is not perceivable, according to `is_distinguishable`.

## Pseudocode

```text
return not self.is_distinguishable(other)  # (1)
```

## Steps

1. Return the negation of `is_distinguishable`.
