> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# View.__getitem__

Method of `View`, defined in `src/byron/sys.py`.

## Overview

Returns the value of a key, raising `KeyError` if it is missing.

## Pseudocode

```text
if item ∉ self._data: raise KeyError(item)  # (1)
return self._data[item]                     # (2)
```

## Steps

1. Raise `KeyError` for a missing key.
2. Return the value.
