# Individual.discard_useless_components

Method of `Individual`, defined in `/src/byron/classes/individual.py`.

## Overview

Prunes the genome: removes every node that is not weakly connected to the body of the individual (the first subtree of `NODE_ZERO`), either through the structure or through references. Subtrees that a global reference hung from `NODE_ZERO` survive only if a `LINK` edge still connects them to the body; isolated nodes are removed too. The genetic operator wrapper calls it on every offspring.

## Pseudocode

```text
H ← MultiDiGraph with all nodes and edges of G                       # (1)
remove NODE_ZERO from H                                              # (2)
(u, v) ← first edge out of NODE_ZERO in G;  add edge u → v to H      # (2)
for C in weakly connected components of H:                           # (3)
    if NODE_ZERO ∉ C: remove the nodes of C from G                   # (3)
```

## Steps

1. Copy all the nodes and edges of the genome into an auxiliary multigraph, without attributes; adding the nodes explicitly keeps isolated nodes, so that they are pruned too.
2. Remove `NODE_ZERO` from the copy, which drops all its edges, then put back only its first edge, the one to the body.
3. Remove from the genome every weakly connected component of the copy that does not contain `NODE_ZERO`. Components are computed on all the edges, so a subtree is kept if any `LINK` edge, in either direction, connects it to the body.
