> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# get_byron_type

Function, defined in `src/byron/registry.py`.

## Overview

Tells what kind of Byron object a value is, from the tags set by the decorators: `GENETIC_OPERATOR` for a function decorated with `@genetic_operator`, `FITNESS_FUNCTION` for one decorated with `@fitness_function`, or `None` for anything else.

## Pseudocode

```text
if object has no _byron_, or _byron_ ≠ BYRON_TAG, or object has no type: return None  # (1)
return object.type                                                                    # (2)
```

## Steps

1. Return `None` unless the object carries the Byron tag and a `type` attribute.
2. Return its `type`.
