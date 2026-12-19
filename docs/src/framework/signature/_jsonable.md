> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _jsonable

Private function, defined in `src/byron/framework/signature.py`.

## Overview

Converts a value into an equivalent, deterministic JSON-able value: scalars stay, sequences become lists, dictionaries get string keys, sets are sorted by their JSON form, callables are described by name, and any other object by its type name only, never by `repr()`, which may contain a memory address.

## Pseudocode

```text
if v is None, bool, int, float or str: return v                                    # (1)
if v is a list or tuple: return [_jsonable(x) for x in v]                          # (2)
if v is a dict: return {str(k): _jsonable(x) for (k, x) in v}                      # (2)
if v is a set or frozenset: return sorted(_jsonable(x) for x in v, key = json.dumps)  # (3)
if v is callable: return '<' + _describe_callable(v) + '>'                         # (4)
return '<' + type(v).__qualname__ + '>'                                            # (5)
```

## Steps

1. Keep JSON scalars.
2. Convert lists and tuples element by element, and dictionaries value by value, with keys turned into strings.
3. Convert sets and sort them by the canonical JSON of their elements, so that the order does not depend on hashing.
4. Describe callables (including classes) by name.
5. Describe anything else by its type only, so that different values of the same type are not distinguished.
