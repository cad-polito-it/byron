> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# IdentifiableABC.__hash__

Method of `IdentifiableABC`, defined in `src/byron/classes/identifiable.py`.

## Overview

Hashes the object by its `_identity`, so that objects that compare equal have the same hash.

## Pseudocode

```text
return hash(self._identity)  # (1)
```

## Steps

1. Return the hash of `_identity`.
