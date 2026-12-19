> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Vector.to_json

Method of `Vector`, defined in `src/byron/fitness/basic.py`.

## Overview

Returns the vector as JSON-able data, `{'type': 'Vector' or 'Lexicographic', 'values': [...]}`, with each element serialized by its own `to_json`.

## Pseudocode

```text
name ← 'Lexicographic' if self is a Lexicographic else 'Vector'            # (1)
_check_serializable(self, Lexicographic or Vector)                         # (1)
return {type: name, values: [v.to_json() for v in self._values]}           # (2)
```

## Steps

1. Choose the type name and check that the object is exactly of that class, or its reversed version.
2. Return the name and the serialized elements.
