# Vector.__mul__

Method of `Vector`, defined in `src/byron/fitness/basic.py`.

## Overview

Multiplies every element of the vector by a number. Until 21-Dec-2026 the `Estimator` used it to compute a target scaled by its temperature; nothing in Byron uses it now. Despite the annotation, it returns a plain `list`, not a `Vector` (known bug L10).

## Pseudocode

```text
assert other is an int or a float          # (1)
return [v · other for v in self._values]   # (2)
```

## Steps

1. Check that the factor is a number; the check is an `assert`.
2. Return the list of the products; each element's multiplication returns a plain number, not a fitness.
