> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _is_json_value

Private function, defined in `src/byron/classes/parameter.py`.

## Overview

Tells whether a value survives a JSON round trip unchanged: `None`, a boolean, an integer, a float, a string, or a list of such values, nested at any depth. Dictionaries and tuples are rejected, since JSON would turn them into something else. `ParameterABC.to_json` uses it.

## Pseudocode

```text
if value is None or a bool, int, float or str: return True        # (1)
return value is a list and all its elements are JSON values       # (2)
```

## Steps

1. Accept `None` and the scalar types. Subclasses of these types (e.g., `Node`, an `int`) are accepted too, and come back as the base type.
2. Accept a list whose elements are all JSON values, recursively; reject anything else.
