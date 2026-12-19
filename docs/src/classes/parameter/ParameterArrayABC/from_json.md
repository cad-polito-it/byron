> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterArrayABC.from_json

Method of `ParameterArrayABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Restores an array parameter from the data written by `to_json`: first its list of symbols, then its value through the `value` setter.

## Pseudocode

```text
try:
    self._raw_value ← None if data.raw is None else list(data.raw)  # (1)
    self.value ← data.value                                         # (2)
on KeyError, AssertionError or TypeError p: raise SerializationError(p)  # (3)
```

## Steps

1. Restore the symbols as a list, or `None`.
2. Assign the value through the setter, which checks it in paranoia mode.
3. Turn a missing key, an invalid value or a non-iterable `raw` into `SerializationError`. The symbols are not checked against the value.
