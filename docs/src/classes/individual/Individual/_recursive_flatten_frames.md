> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual._recursive_flatten_frames

Private static method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Flattens a tree into a list of `(NodeReference, path)` pairs in depth-first preorder, where `path` is the tuple of the selements from the starting node to each node. `dump` uses it to know, for each node, the elements whose extra parameters apply.

## Pseudocode

```text
P ← extra_parameters | G.nodes[nr.node]._selement.EXTRA_PARAMETERS   # (1)
path ← path + (G.nodes[nr.node]._selement,)                          # (2)
dump += [(NodeReference(G, nr.node), path)]                          # (2)
for each child c of nr.node in T:                                    # (3)
    _recursive_flatten_frames(NodeReference(G, c), T, P, path, dump) # (3)
return dump                                                          # (4)
```

## Steps

1. Merge the extra parameters of the node's element into a copy of the inherited ones. The result is passed down but not stored in the list, and `dump` recomputes the merge from the path.
2. Extend the path with the node's selement and append the node and its path to the list.
3. Recurse on the children of the node in `T`, in the order of `T`'s edges, which for the structure tree is the order of the edges of the genome.
4. Return the list, which is the same object passed as `dump`, filled in place.
