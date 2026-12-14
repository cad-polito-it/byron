# FitnessABC.run_paranoia_checks

Method of `FitnessABC`, defined in `/src/byron/classes/fitness.py`.

## Overview

Meant to chain to `Paranoid.run_paranoia_checks`, but `Paranoid` is no longer a base class of `FitnessABC`, so the call raises `AttributeError` (known bug L9).

## Pseudocode

```text
return super().run_paranoia_checks()  # (1) AttributeError
```

## Steps

1. Call the method of the next class in the MRO; none defines it, so `AttributeError` is raised.
