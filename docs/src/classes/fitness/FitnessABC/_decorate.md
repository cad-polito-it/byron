# FitnessABC._decorate

Private method of `FitnessABC`, defined in `/src/byron/classes/fitness.py`.

## Overview

Returns the fitness value as a nice string, without the final `Ƒ` added by `__str__`. The default uses the `__str__` of the next class in the MRO; subclasses override it.

## Pseudocode

```text
return super().__str__()  # (1)
```

## Steps

1. Return the string of the value according to the next class in the MRO (e.g., `int`).
