# FitnessABC.__lshift__

Method of `FitnessABC`, defined in `/src/byron/classes/fitness.py`.

## Overview

`a << b` means that `b` dominates `a`.

## Pseudocode

```text
return other.is_dominant(self)  # (1)
```

## Steps

1. Return whether the other value dominates this one.
