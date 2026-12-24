# _choose_pair

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/frame_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/frame_xovers.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Draws a pair of nodes with the same context, one in each genome. The candidates are the nodes accepted by [`_is_candidate`](_is_candidate.md), in preorder, grouped by their context ([`_context`](../xover_tools/_context.md)). The pair is drawn uniformly among all the pairs with the same context without listing them: a context is drawn with a weight equal to its number of pairs, then a node of each genome with that context. Contexts follow the preorder of the first genome, never the order of a set (classes hash by their ids, which are strings), so the draw is reproducible. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no pair is compatible.

## Pseudocode

```text
groups1, groups2 ← candidates of each genome grouped by context      # [1]
weights ← [(c, |groups1[c]| · |groups2[c]|) for c in groups1 ∩ groups2]   # [2]
if the total is 0: fail                                              # [3]
k ← random int in [0, total); walk the weights until k < weight      # [4]
return random node of groups1[c], random node of groups2[c]          # [5]
```

## Implementation

```python
def _choose_pair(G1: nx.MultiDiGraph, G2: nx.MultiDiGraph, limit_context: int | None) -> tuple[int, int]:
    def group(G: nx.MultiDiGraph) -> dict[tuple[type, ...], list[int]]:
        groups: dict[tuple[type, ...], list[int]] = dict()
        for node in select_nodes(G):
            if _is_candidate(G, node):
                groups.setdefault(_context(G, node, limit_context), list()).append(node)
        return groups

    # [step 1]
    groups1, groups2 = group(G1), group(G2)
    # [step 2]
    weights = [(c, len(nodes) * len(groups2[c])) for c, nodes in groups1.items() if c in groups2]
    total = sum(w for _, w in weights)
    # [step 3]
    if not total:
        raise ByronOperatorFailure("No compatible pair of nodes")
    # [step 4]
    k = rrandom.random_int(0, total)
    for context, weight in weights:
        if k < weight:
            break
        k -= weight
    # [step 5]
    return rrandom.choice(groups1[context]), rrandom.choice(groups2[context])
```
