> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# IdentifiableABC.__eq__

Method of `IdentifiableABC`, defined in `src/byron/classes/identifiable.py`.

## Overview

Two objects are equal if the second is an instance of the class of the first (or of a subclass) and their `_identity` values are equal. Comparison with `None` or with an unrelated object is `False`.

## Pseudocode

```text
if other is None or other is not an instance of class(self): return False  # (1)
return self._identity = other._identity                                    # (2)
```

## Steps

1. Return `False` if `other` is `None` or not an instance of the class of `self`. The check is asymmetric: an instance of a subclass compares equal to a base instance only from the base side.
2. Otherwise, compare the identities.
