# Vector.is_distinguishable

Method of `Vector`, defined in `/src/byron/fitness/basic.py`.

## Overview

Two vectors are distinguishable if any pair of elements at the same position is. Extra elements of the longer vector are ignored.

## Pseudocode

```text
assert self.check_comparable(other)                                       # (1)
return any(v1.is_distinguishable(v2) for (v1, v2) in zip(self, other))   # (2)
```

## Steps

1. In paranoia mode, check that the other value is of the same class (the inherited check).
2. Return whether some pair of elements is distinguishable.
