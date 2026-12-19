> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Randy.boolean

Method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Returns `True` with probability `p_true`, or `1 − p_false`, or 0.5 if neither is given. If both are given, they must sum to 1.

## Pseudocode

```text
assert p_true, p_false ∈ [0, 1] (when given), and p_true + p_false ≈ 1 (when both)  # (1)
if both are None: p_true ← 0.5                                                     # (2)
else if p_true is None: p_true ← 1 − p_false                                       # (2)
return random_float(0, 1) < p_true                                                 # (3)
```

## Steps

1. In paranoia mode, check the probabilities.
2. Derive `p_true`: 0.5 by default, or the complement of `p_false`.
3. Draw a uniform float and compare it with `p_true`; a random number is consumed even when `p_true` is 0 or 1.
