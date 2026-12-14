# FitnessABC.__le__

Method of `FitnessABC`, defined in `/src/byron/classes/fitness.py`.

## Overview

`a <= b` means that `a` is not fitter than `b`.

## Pseudocode

```text
return not self.__gt__(other)  # (1)
```

## Steps

1. Return the negation of `>`.
