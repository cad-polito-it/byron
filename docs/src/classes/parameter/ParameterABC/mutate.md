# ParameterABC.mutate

Abstract method of `ParameterABC`, defined in `/src/byron/classes/parameter.py`.

## Overview

Changes the value of the parameter at random; each concrete parameter class implements it. `strength` goes from 0 (smallest possible change, or no change) to 1 (a completely new random value); `mutate(1)` is used to initialize new parameters.

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError`; the classes built by the parameter factories override it.
