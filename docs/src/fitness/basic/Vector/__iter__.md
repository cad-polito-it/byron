> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Vector.__iter__

Method of `Vector`, defined in `src/byron/fitness/basic.py`.

## Overview

Iterates over the elements of the vector.

## Pseudocode

```text
return iter(self._values)  # (1)
```

## Steps

1. Return an iterator over the stored tuple.
