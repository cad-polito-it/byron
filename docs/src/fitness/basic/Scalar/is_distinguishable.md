# Scalar.is_distinguishable

Method of `Scalar`, defined in `/src/byron/fitness/basic.py`.

## Overview

Two `Scalar` values are distinguishable if they are not close according to `math.isclose` with the tolerances of this value.

## Pseudocode

```text
assert self.check_comparable(other)                                           # (1)
return not isclose(float(self), float(other), rel_tol, abs_tol)               # (2)
```

## Steps

1. In paranoia mode, check that the other value is a `Scalar` with the same tolerances.
2. Return whether the values are not close.
