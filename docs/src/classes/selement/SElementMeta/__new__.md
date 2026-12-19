> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SElementMeta.__new__

Method of `SElementMeta`, defined in `src/byron/classes/selement.py`.

## Overview

Creates every syntactic element class (frames, macros, parameters) and gives it the Byron metadata: a display name, a unique class id, an empty tuple of tags, and no forced parent. The factories then refine the name and the tags with `_patch_info`.

## Pseudocode

```text
C ← type.__new__(cls, name, *args, **kwargs)       # (1)
C.BYRON_CLASS_NAME ← name                          # (2)
C.BYRON_CLASS_ID ← '⎨' + name + '$' + IDS.next('selement') + '⎬'  # (2)
C.BYRON_CLASS_TAGS ← ()                            # (2)
C.FORCED_PARENT ← None                             # (2)
return C                                           # (3)
```

## Steps

1. Create the class as usual.
2. Set its display name to the class name, its id to the name plus the next class id of the process, from `IDS` (so every class, even with the same name, has a distinct id; the same grammar built in the same order gets the same ids in every process, while before 17-Dec-2026 the id held a time-based `uuid1`), no tags and no forced parent.
3. Return the class.
