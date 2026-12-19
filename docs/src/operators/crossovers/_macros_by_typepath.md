> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _macros_by_typepath

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Maps each TypePath to the macros that have it. The TypePath of a node lists the types of the elements from `NODE_ZERO` down to the node itself, as the `_typepath` tag does; it is computed here, by walking the structure tree, since the tags of a clone may be stale. Macros without swappable parameters (`_is_swappable`) are skipped, since swapping them changes nothing, and so is `NODE_ZERO`. TypePaths appear in the preorder of the structure tree, never in the order of a set: classes hash by their ids, strings whose hashes Python randomizes in each process, so that order would differ between processes.

Used by the genetic operator `swap_selement`, directly or through other helpers.

## Pseudocode

```text
macros ← {};  stack ← [(NODE_ZERO, ())]                                    # (1)
while stack is not empty:                                                  # (2)
    (n, path) ← pop(stack);  path ← path + (type of n,)                   # (2)
    if n ≠ NODE_ZERO and n is a macro with a swappable parameter:         # (3)
        append n to macros[path]                                          # (3)
    push (c, path) for each child c of n, so the first one is popped first  # (4)
return macros                                                              # (5)
```

## Steps

1. Start from `NODE_ZERO`, with an empty TypePath.
2. Visit the structure tree in preorder, following `FRAMEWORK` edges only, and extend the TypePath with the type of each node.
3. Record each macro with at least one swappable parameter under its TypePath.
4. Visit the children in phenotype order.
5. Return the map.
