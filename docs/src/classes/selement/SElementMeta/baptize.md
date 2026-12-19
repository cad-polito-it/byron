> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SElementMeta.baptize

Method of `SElementMeta`, defined in `src/byron/classes/selement.py`.

## Overview

Gives a syntactic element class a custom name, which becomes its id as well, so that it can be referenced by that string (e.g., in `global_reference(target='name')`). `SE_DIRECTORY`, the set in which frames are looked up by name, hashes the classes by their ids, so a class listed there is listed again under its new id. A name that another element of `SE_DIRECTORY` already has is refused, as `_add_to_directory` refuses a frame defined twice; giving a class its own name again does nothing. Before 18-Dec-2026 the id changed while the class was in the set, so `frame in SE_DIRECTORY` became `False` and a name could be given twice (known bug L18).

## Pseudocode

```text
if cls.BYRON_CLASS_ID = name: return                                  # (1)
if some element of SE_DIRECTORY equals name: raise ByronError         # (2)
listed ← cls is in SE_DIRECTORY                                       # (3)
if listed: rebuild SE_DIRECTORY without cls                           # (3)
cls._patch_info(custom_class_id = name)                               # (4)
if listed: SE_DIRECTORY.add(cls)                                      # (5)
```

## Steps

1. The class already has that name: nothing to do.
2. Look for the name among the elements of `SE_DIRECTORY`, which compare equal to their ids; if one has it, raise `ByronError`, also under `-O`, with a hint to use another name or to restart the process.
3. Find the class by identity, not by hash; if it is listed, take it out by rebuilding the set in place, which works even if its id was changed before.
4. Call `_patch_info` with the name as custom id: the id becomes `name` and the display name `Kind❰name❱`.
5. List the class again, now hashed by its new id.
