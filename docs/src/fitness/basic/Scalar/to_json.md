# Scalar.to_json

Method of `Scalar`, defined in `/src/byron/fitness/basic.py`.

## Overview

Returns the fitness as JSON-able data, with its tolerances: `{'type': 'Scalar', 'value': …, 'rel_tol': …, 'abs_tol': …}`.

## Pseudocode

```text
_check_serializable(self, Scalar)                                          # (1)
return {type: 'Scalar', value: float(self), rel_tol, abs_tol}              # (2)
```

## Steps

1. Check that the object is a `Scalar` or a reversed `Scalar`, not a subclass.
2. Return the type name, the value and the two tolerances.
