> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Randy.choice

Method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Returns a random element of a sequence: uniformly, or, with `loc` and a strength below 1, near the element at index `loc`, so that neighbors in the sequence are more likely. `strength` defaults to `None`, which means 1, i.e., `loc` is ignored; before 18-Dec-2026 it raised `TypeError` with a `loc` (M14).

## Pseudocode

```text
assert loc is None or strength = 1 or 0 ≤ loc < len(seq)                 # (1)
i ← random_int(0, len(seq), loc = loc, strength = strength)              # (2)
return seq[i]                                                            # (3)
```

## Steps

1. In paranoia mode, check that the location, if used, is a valid index.
2. Draw an index with `random_int`; an empty sequence raises `ValueError`, and the generator stays usable.
3. Return the element at that index.
