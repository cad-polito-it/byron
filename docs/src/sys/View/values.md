> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# View.values

Method of `View`, defined in `src/byron/sys.py`.

## Overview

Returns the values of the view as a tuple, in the order of their keys.

## Pseudocode

```text
return tuple(self._data.values())  # (1)
```

## Steps

1. Return the values as a tuple.
