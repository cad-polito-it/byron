> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# group_selements

Function, defined in `src/byron/operators/unused_tools.py`.

## Overview

Groups the nodes of some individuals by the class of their syntactic element, then by individual: `{key: {individual: [nodes]}}`. With `choosy=True` the key is the tuple of classes on the path from `NODE_ZERO` to the node, so the same element in different contexts lands in different groups. The nodes can be restricted to reference targets (`only_direct_targets`) and/or to heads (`only_heads`). No code in Byron uses it, and the paths are computed on the whole genome, including `LINK` edges (L12).

## Pseudocode

```text
filters ← []                                                           # (1)
if only_direct_targets: filters += [_is_target]                        # (1)
if only_heads: filters += [_is_head]                                   # (1)
key(path) ← classes of path if choosy else class of last(path)         # (2)
for ind in individuals:                                                # (3)
    for (n, path) in shortest paths from NODE_ZERO in ind.genome:      # (3)
        if all filters accept n: groups[key(path)][ind] += [n]         # (3)
drop the MacroZero groups                                              # (4)
drop the empty lists and groups                                        # (5)
return groups                                                          # (5)
```

## Steps

1. Build the list of node filters: `_is_target` if `only_direct_targets`, `_is_head` if `only_heads`. With no filter every node is accepted.
2. Choose the key: the tuple of selement classes along the path if `choosy`, the class of the node otherwise. The non-choosy key reads the genome of the loop variable `ind`, which is the current individual when it is called.
3. For every individual, compute the shortest path from `NODE_ZERO` to every reachable node of the genome (`single_source_dijkstra_path`). The search follows `LINK` edges too, so a node may be reached through a reference and get a path that is not its position in the structure tree. Append each accepted node to its group and individual.
4. Remove the `MacroZero` group and the `(MacroZero,)` group, i.e., `NODE_ZERO` itself.
5. Remove the empty lists, then the empty groups, and return the result.
