> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Vector.__hash__

Method of `Vector`, defined in `src/byron/fitness/basic.py`.

## Overview

Hashes a vector by the tuple of its elements.

## Pseudocode

```text
return hash(self._values)  # (1)
```

## Steps

1. Return the hash of the tuple of elements.
