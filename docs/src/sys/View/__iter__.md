> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# View.__iter__

Method of `View`, defined in `src/byron/sys.py`.

## Overview

Iterates over the keys of the view, in sorted order.

## Pseudocode

```text
return iter(self._data)  # (1)
```

## Steps

1. Return an iterator over the keys.
