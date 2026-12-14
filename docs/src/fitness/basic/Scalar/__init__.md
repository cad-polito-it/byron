# Scalar.__init__

Method of `Scalar`, defined in `/src/byron/fitness/basic.py`.

## Overview

Sets the tolerances of a `Scalar` fitness, with the meaning of `math.isclose` (PEP 485): two values are equal if they differ by less than `rel_tol` times the larger one, or by less than `abs_tol`.

## Pseudocode

```text
self._rel_tol ← rel_tol    # (1)
self._abs_tol ← abs_tol    # (1)
```

## Steps

1. Store the relative tolerance (default `1e-09`) and the absolute tolerance (default 0). The value itself was set by `__new__`.
