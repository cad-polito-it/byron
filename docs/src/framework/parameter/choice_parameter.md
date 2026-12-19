> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# choice_parameter

Factory function, defined in `src/byron/framework/parameter.py`.

## Overview

Returns the class of a parameter whose value is one of `alternatives`, a collection of distinct hashable values of the same type. The alternatives are sorted (by their string if they cannot be compared), so that equal sets of alternatives give the same class, and so that small mutations move to neighboring values. More than 999 alternatives trigger a hint suggesting an integer parameter.

## Pseudocode

```text
assert alternatives is a non-empty Collection of distinct Hashables   # (1)
assert all alternatives have the type of alternatives[0]             # (2)
assert hints()                                                       # (3)
try: S ← sorted(alternatives)                                        # (4)
on TypeError: S ← sorted(alternatives, key = str)                    # (4)
return _choice_parameter(tuple(S), types of the items of S)         # (5)
```

## Steps

1. In paranoia mode, check that the alternatives are a non-empty collection of hashable values without duplicates. Then convert them to a tuple, so that any collection works, e.g., a `set` (known bug L11 was the indexing of the first alternative).
2. In paranoia mode, check that they all have the type of the first one.
3. In paranoia mode, emit a hint if there are more than 999 alternatives.
4. Sort the alternatives, or sort them by their string representation if they are not comparable.
5. Return the cached class for the sorted tuple and the types of its items, so that equal alternatives of different types (`1` and `1.0`) give different classes.
