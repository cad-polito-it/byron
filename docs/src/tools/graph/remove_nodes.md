> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# remove_nodes

Function, defined in `src/byron/tools/graph.py`.

## Overview

Removes some nodes from a genome, with their edges, and passes on the shared values that the removed nodes own. In a genome only the owner of a shared value, an instance of a shared parameter, can change it: if the owner left with its node, the value could never change again (M21, fixed on 18-Dec-2026). The ownership is checked only here, after a removal, and only for the owners among the removed nodes, never on a plain access to a parameter. The operators and the methods that remove nodes from an individual use it: `remove_macro_from_bunch`, `bunch_onepoint_crossover`, `subtree_crossover`, the mutation of a global reference, `_mutate_packed_tree` and `Individual.discard_useless_components`.

## Pseudocode

```text
N ← [n ∈ nodes | n ∈ G]                                                  # (1)
O ← [p | p a shared parameter of a node of N, p.is_owner]                # (2)
remove N from G                                                          # (3)
for p in O: p.pass_ownership(G)                                          # (4)
```

## Steps

1. Keep the nodes that are in the genome.
2. Collect the shared parameters of those nodes that own their value, before removing them.
3. Remove the nodes, with their edges.
4. Let each removed owner give its value to another instance left in the genome, or to none if no instance is left, so that the next one bound to the genome takes it (see `make_shared_parameter`).
