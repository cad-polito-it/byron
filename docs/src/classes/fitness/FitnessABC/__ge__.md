# FitnessABC.__ge__

Method of `FitnessABC`, defined in `/src/byron/classes/fitness.py`.

## Overview

`a >= b` means that `b` is not fitter than `a`.

## Pseudocode

```text
return not self.__lt__(other)  # (1)
```

## Steps

1. Return the negation of `<`.
