> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _add_to_directory

Private function, defined in `src/byron/framework/framework.py`.

## Overview

Adds a new frame class to `SE_DIRECTORY`, the set in which frames are looked up by name, e.g., by `global_reference('proc')` or `frame_parameter('expr')`. A name identifies one frame, so a frame whose name is taken is refused, with or without `-O`, and a frame cannot be defined again in the same process. Automatic names are unique, so only the names given by the user can clash. `sequence`, `alternative` and `bunch` call it, and `bnf` through `alternative`. Added on 18-Dec-2026, with the fix of M20.

## Pseudocode

```text
if frame ∈ SE_DIRECTORY: raise ByronError                        # (1)
SE_DIRECTORY += {frame}                                          # (2)
```

## Steps

1. If a frame with the same id, i.e., the same name, is already in the set, raise `ByronError`, which names the frame and suggests another name, or restarting the process (e.g., the kernel of a notebook). Before 18-Dec-2026 this was an `assert`: in paranoia mode the redefinition stopped, but under `-O` the new frame was not added, and the references silently used the old definition.
2. Add the frame to the set.
