> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SElementMeta.__hash__

Method of `SElementMeta`, defined in `src/byron/classes/selement.py`.

## Overview

Hashes a syntactic element class by its `BYRON_CLASS_ID`, consistently with `__eq__`, so that a class and its id string have the same hash. Changing the id of a class held in a set breaks hashed lookups, so `baptize` lists a class of `SE_DIRECTORY` again under its new id (known bug L18, fixed on 18-Dec-2026).

## Pseudocode

```text
return hash(cls.BYRON_CLASS_ID)  # (1)
```

## Steps

1. Return the hash of the current id.
