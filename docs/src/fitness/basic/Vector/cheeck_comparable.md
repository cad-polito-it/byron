# Vector.cheeck_comparable

Method of `Vector`, defined in `/src/byron/fitness/basic.py`.

## Overview

Meant to override `check_comparable` to check that two vectors have the same length and comparable elements, but its name has a typo, so it is never called, and vectors of different lengths are compared without complaint (known bug L10).

## Pseudocode

```text
assert len(self._values) = len(other._values)                       # (1)
assert all(v1.check_comparable(v2) for (v1, v2) in zip(self, other)) # (2)
return True                                                          # (3)
```

## Steps

1. Check that the vectors have the same length.
2. Check that the elements at the same position are comparable.
3. Return `True`.
