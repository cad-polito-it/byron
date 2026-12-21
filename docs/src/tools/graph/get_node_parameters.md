# get_node_parameters

Function, defined in `src/byron/tools/graph.py`.

## Overview

Returns all the parameters stored in the nodes of a genome, as a list of `(node, parameter)` pairs. With `root`, only the nodes of the subtree rooted there are scanned, following the structure tree only (not the references). It is the standard way to enumerate the parameters of an individual or of a subtree.

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover`, `swap_selement`, `random_individual` and `add_macro_to_bunch`, directly or through other helpers.

## Pseudocode

```text
if root is None: nodes ← select_nodes(G, parameter=ParameterABC, include_zero=True, order='genome')  # (1)
else: nodes ← select_nodes(G, parameter=ParameterABC, within=root, include_zero=True)               # (2)
return [(n, p) for n ∈ nodes for p ∈ values(G.nodes[n]) if p is a ParameterABC]                     # (3)
```

## Steps

1. Without `root`, select with `select_nodes` the nodes of the genome that hold a parameter, in graph order.
2. With `root`, select those of the subtree of `root`, in the preorder of the structure tree (`FRAMEWORK` edges only). The children of each node are visited in the order of their edges, which is the order of the phenotype.
3. Return a pair `(node, parameter)` for every node attribute that is a `ParameterABC`.
