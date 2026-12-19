> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# get_node_parameters

Function, defined in `src/byron/tools/graph.py`.

## Overview

Returns all the parameters stored in the nodes of a genome, as a list of `(node, parameter)` pairs. With `root`, only the nodes of the subtree rooted there are scanned, following the structure tree only (not the references). It is the standard way to enumerate the parameters of an individual or of a subtree.

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover`, `swap_selement`, `random_individual` and `add_macro_to_bunch`, directly or through other helpers.

## Pseudocode

```text
if root is None: nodes ← all nodes of G                                    # (1)
else: nodes ← dfs_preorder(get_structure(G), root)                         # (2)
return [(n, p) for n in nodes for p in values(G.nodes[n]) if p is a ParameterABC]  # (3)
```

## Steps

1. Without `root`, scan every node of the genome, in graph order.
2. With `root`, scan the nodes reached by a depth-first, preorder visit of the structure tree (`FRAMEWORK` edges only) from `root`. The children of each node are visited in the order of their edges, which is the order of the phenotype.
3. Return a pair `(node, parameter)` for every node attribute that is a `ParameterABC`; frames and `NODE_ZERO` contribute nothing.
