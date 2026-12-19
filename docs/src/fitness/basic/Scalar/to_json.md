> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Scalar.to_json

Method of `Scalar`, defined in `src/byron/fitness/basic.py`.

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
