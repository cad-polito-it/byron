> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Randy._check_parameters

Private static method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Checks the arguments of a draw in `[a, b)` around `loc` with `strength`: `a ≤ b`, strength in `[0, 1]`, `loc` in `[a, b]`, and `loc` given whenever the strength is not 1. A `None` strength counts as 1 here, but not in the draws themselves (M14). It returns `True`, to be used inside `assert`.

## Pseudocode

```text
assert a ≤ b                                       # (1)
assert strength is None or 0 ≤ strength ≤ 1        # (1)
assert loc is None or a ≤ loc ≤ b                  # (1)
if strength is None: strength ← 1                  # (2)
assert strength = 1 or loc is not None             # (2)
return True                                        # (3)
```

## Steps

1. Check the range, the strength and the location.
2. Treat a missing strength as 1, and require a location for any other strength.
3. Return `True`. The check `a ≤ b` allows `a = b`, which then fails in `random_int`.
