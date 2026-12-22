# _choose_pair

Private function, defined in `src/byron/operators/frame_xovers.py`.

## Overview

Draws a pair of nodes with the same context, one in each genome. The candidates are the nodes that `_is_candidate` accepts, listed with `select_nodes(G)` in preorder and grouped by their context (`_context`), the last `limit_context` classes of their TypePath. The pair is drawn uniformly among all the pairs with the same context, without listing them: a context is drawn with a weight equal to its number of pairs, then a node of each genome with that context. The contexts are taken in the preorder of the first genome, never in the order of a set, so that a seed always gives the same pair. Since the context ends with the class of the node, the two nodes are of the same class. Aborts if no pair is compatible. Used by the genetic operators `swap_frame_*`, through `_swap_frame`.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
group(G) ← {c: [n for n in select_nodes(G)                              # (1)
                if _is_candidate(G, n) and _context(G, n) = c]}         # (1)
g1 ← group(G1); g2 ← group(G2)                                          # (1)
weights ← [(c, |g1[c]| × |g2[c]|) for c in g1 if c in g2]               # (2)
if Σ weights = 0: fail                                                  # (3)
c ← a context drawn with probability weight / Σ weights                 # (4)
return choice(g1[c]), choice(g2[c])                                     # (5)
```

## Steps

1. Group the candidates of each genome by their context, keeping the preorder in each group and the order of first appearance of the contexts.
2. Weigh each context of the first genome that the second genome shares by its number of pairs.
3. Abort if no context is shared.
4. Draw a context: an integer below the total weight, then the context whose cumulative weight passes it.
5. Draw a node of each genome with that context, uniformly; each pair of that context is then equally likely, and so is every compatible pair overall.
