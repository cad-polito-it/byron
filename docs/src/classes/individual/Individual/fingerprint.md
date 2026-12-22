# Individual.fingerprint

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Describes what the genome holds, regardless of the ids of its nodes, so that two individuals with the same fingerprint encode the same program. For each node, in preorder of the trees hung from node zero, node zero included: the class of its element, its number of children in the structure tree, and its parameters, sorted by key, a plain value by its `repr` and a structural parameter (a reference) by the preorder position of its target, or `None` if it has none. A clone renumbers its nodes but keeps its fingerprint. The `@genetic_operator` wrapper drops every offspring with the fingerprint of one of its parents: such an offspring is a no-op, and the call aborts if no other offspring is left. Added on 22-Dec-2026.

## Pseudocode

```text
nodes ← list(select_nodes(G, include_zero=True))                        # (1)
position ← {n: i for i, n in enumerate(nodes)}                          # (1)
children ← number of FRAMEWORK edges leaving each node                  # (2)
return tuple((type of the element of n, children[n],                    # (3)
              tuple((k, position.get(p.value)) if p is structural       # (3)
                    else (k, repr(p.value))                             # (3)
                    for (k, p) in sorted attributes of n                # (3)
                    if p is a ParameterABC))                            # (3)
             for n in nodes)                                            # (3)
```

## Steps

1. List the nodes in preorder of the structure tree, node zero first, with the children of each node in phenotype order, and index their positions. A tree that the structure does not reach, which the wrapper prunes anyway, is not part of the fingerprint.
2. Count the children of each node along `FRAMEWORK` edges.
3. For each node, describe its element and its parameters. The keys of the attributes are unique, so sorting by them compares no values. A reference to a node of another tree hung from node zero, such as a procedure, is described by the position of that node, so the fingerprint covers the trees it reaches; the order of those trees under node zero is part of it.
