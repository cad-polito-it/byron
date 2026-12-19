> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterABC.from_json

Method of `ParameterABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Restores the value of the parameter from the data written by `to_json`, through the `value` setter, so that it is checked in paranoia mode.

## Pseudocode

```text
try: self.value ← data.value                                  # (1)
on KeyError or AssertionError p: raise SerializationError(p)  # (2)
```

## Steps

1. Assign the saved value through the setter.
2. If the key is missing or, in paranoia mode, the value is not correct for the parameter, raise `SerializationError` chained to the original error. Without paranoia an invalid value is accepted.
