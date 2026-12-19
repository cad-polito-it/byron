> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SElementMeta.__eq__

Method of `SElementMeta`, defined in `src/byron/classes/selement.py`.

## Overview

Compares syntactic element classes by their `BYRON_CLASS_ID`, and allows comparing a class with a string, which matches its id. This is how elements named by a string (e.g., the target of a global reference) are found in `SE_DIRECTORY`.

## Pseudocode

```text
if other is a str: return cls.BYRON_CLASS_ID = other                     # (1)
if other is not a class: return False                                    # (2)
if other is not a subclass of SElement: return False                     # (2)
return cls.BYRON_CLASS_ID = other.BYRON_CLASS_ID                         # (3)
```

## Steps

1. A string is equal to the class if it is its id. Names set with `baptize` or `bnf(name=…)` become the id, so they can be matched by name.
2. Any object that is not a class, or a class that is not a syntactic element, is different.
3. Two element classes are equal if their ids are equal.
