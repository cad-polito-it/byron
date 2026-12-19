> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterABC.to_json

Method of `ParameterABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Returns the value of the parameter as JSON-able data, `{'value': value}`, for checkpoints. Values that would not survive a JSON round trip unchanged raise `SerializationError`, suggesting to define `to_json` and `from_json` in the parameter class.

## Pseudocode

```text
if not _is_json_value(self.value): raise SerializationError  # (1)
return {value: self.value}                                   # (2)
```

## Steps

1. Check that the value is `None`, a JSON scalar or a (nested) list of them; otherwise raise `SerializationError`.
2. Return the dictionary with the value.
