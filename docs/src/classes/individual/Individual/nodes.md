# Individual.nodes

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns all the node ids of the genome in a reliable order: the depth-first preorder of the structure tree from `NODE_ZERO`, with the children of each node in the order of their edges, which is the order of the phenotype.

## Pseudocode

```text
assert the structure tree is an arborescence               # (1)
return tuple(select_nodes(G, include_zero=True))           # (2)
```

## Steps

1. In paranoia mode, check that the structure tree is an arborescence, so that every node is reached once.
2. Return as a tuple the nodes that `select_nodes` yields with no filter, node zero included, in its default order, the preorder of the structure tree.
