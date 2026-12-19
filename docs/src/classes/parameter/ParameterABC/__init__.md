> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterABC.__init__

Method of `ParameterABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Initializes a parameter instance with a new key and no value. Parameter classes are created by the factories in `framework/parameter.py` and friends; an instance lives in a node of the genome, under the parameter name.

## Pseudocode

```text
self._key ← generate_new_key()  # (1)
self._value ← None              # (2)
```

## Steps

1. Draw a new key.
2. Start without a value; it is set by the first `mutate`.
