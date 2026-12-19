> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# check_no_duplicates

Function, defined in `src/byron/user_messages/checks.py`.

## Overview

Checks that a collection has no repeated elements, using equality (`==`), so the elements need not be hashable. It returns `True` or logs the duplicates and raises `ByronError`. The check is quadratic in the length of the collection.

## Pseudocode

```text
seq ← list(obj)                                                    # (1)
if some element is not at the index of its first occurrence:       # (2)
    dups ← {x | x is not at its first occurrence}                  # (3)
    log error with the sorted duplicates;  raise ByronError        # (3)
return True                                                        # (4)
```

## Steps

1. Copy the collection into a list.
2. An element is a duplicate if its index differs from `seq.index(x)`, the index of its first occurrence.
3. If there is any, collect the duplicates into a set (so they must be hashable on this path), log them sorted (so they must be comparable), and raise `ByronError`.
4. Return `True`.
