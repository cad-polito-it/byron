> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# merge_individuals

Function, defined in `src/byron/operators/unused_tools.py`.

## Overview

Builds one individual whose genome is the disjoint union of the genomes of several individuals, with every top-level subtree of the others reattached to the `NODE_ZERO` of the first one. It looks unfinished: it contains an empty loop, and it relabels nodes to plain integers instead of `Node` objects (known bug L12). No code in Byron uses it.

## Pseudocode

```text
M ← clone(individuals[0])                                     # (1)
M.genome ← relabel nodes of M.genome to 0, 1, 2, …            # (2)
for n in M.genome: G.nodes[n]._parent ← 0                      # (3)
for ind in individuals[1:]:                                    # (4)
    z ← len(M.genome)                                          # (4)
    M.genome ← disjoint_union(M.genome, ind.genome)            # (4) ind's NODE_ZERO becomes z
    for (z, v) in edges out of z: add FRAMEWORK edge 0 → v     # (5)
    remove z                                                   # (5)
    for n in 0 … z − 1: pass                                   # (6)
fasten_subtree_parameters(NodeReference(M.genome, NODE_ZERO))  # (7)
return M                                                       # (8)
```

## Steps

1. Clone the first individual.
2. Relabel the nodes of its genome to consecutive integers, so that `NODE_ZERO` stays 0. The new labels are plain `int`, not `Node`.
3. Set a `_parent` attribute to 0 on every node; nothing in Byron reads it.
4. For each other individual, append its genome with `nx.disjoint_union`, which relabels it to consecutive integers after the existing ones: its `NODE_ZERO` becomes node `z`.
5. Hang every successor of `z` from node 0 with a `FRAMEWORK` edge (even successors reached by a `LINK` edge), then remove `z`.
6. Run an empty loop over the previous nodes.
7. Fasten the structural parameters of the whole merged genome to their nodes.
8. Return the merged individual.
