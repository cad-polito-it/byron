> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# View.keys

Method of `View`, defined in `src/byron/sys.py`.

## Overview

Returns the keys of the view as a tuple, in sorted order.

## Pseudocode

```text
return tuple(self._data.keys())  # (1)
```

## Steps

1. Return the keys as a tuple.
