> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# calculate_paths

Function, defined in `src/byron/tools/providers.py`.

## Overview

Annotates every node of a genome with its path from `NODE_ZERO` in the structure tree: `_path` is the tuple of the selement instances along the path, `_typepath` the tuple of their classes. It is the provider of both tags in `provide_tags`.

## Pseudocode

```text
T ← get_structure(G)                                                # (1)
for (n, path) in shortest paths from NODE_ZERO in T:                # (2)
    G.nodes[n]._path ← tuple(G.nodes[m]._selement for m in path)    # (2)
    G.nodes[n]._typepath ← tuple(class of each of them)             # (2)
```

## Steps

1. Get the structure tree of the genome (`FRAMEWORK` edges only).
2. For every node reachable from `NODE_ZERO`, store in the node the tuple of selements along its path, `NODE_ZERO` and the node included, and the tuple of their classes.
