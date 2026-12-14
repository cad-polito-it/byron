# FitnessABC.check_comparable

Method of `FitnessABC`, defined in `/src/byron/classes/fitness.py`.

## Overview

Checks that another fitness can be compared with this one: by default, they must be of exactly the same class. It returns `True`, so that it can be used inside `assert`; it is called only in paranoia mode. Subclasses add their own checks. Comparing values of different classes, e.g., an `Integer` target with `Scalar` fitness values, fails here (known bug M2).

## Pseudocode

```text
assert class(self) = class(other)  # (1)
return True                        # (2)
```

## Steps

1. Raise `AssertionError` if the classes differ. Classes are compared with `==`.
2. Return `True`.
