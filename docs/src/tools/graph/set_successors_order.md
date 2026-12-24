# set_successors_order

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 18-Dec-2026 18:33:57 |
| **Commit** | [`f7298b6`](https://github.com/cad-polito-it/byron/commit/f7298b6b7caf7a1d689a4b83dcf1e77c1da2ce71) *fix(graph): honor the order of the children everywhere (H5)* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Reorders the children of a node in the structure tree. The order of the `FRAMEWORK` edges in the adjacency of the genome is the order of the children everywhere: in the structure tree, in the dump, in clones and in checkpoints. `new_order` must hold the current children, in the new order; in paranoia mode it asserts that the edges have key 0 and that the new order is a permutation of the current one. Used by `reorder`.

## Pseudocode

```text
assert new_order is a Sequence                                                 # [1]
edges ← out-edges of the node; current ← its FRAMEWORK children                # [1]
assert keys of FRAMEWORK edges = 0; assert sorted(current) = sorted(new_order)  # [2]
attributes ← attributes of the FRAMEWORK edges, by child                       # [3]
remove all the out-edges                                                       # [4]
add back the FRAMEWORK edges in the new order                                  # [5]
add back the other edges (LINK)                                                # [6]
```

## Implementation

```python
def set_successors_order(ref: NodeReference, new_order: Sequence[int]) -> None:
    # [step 1]
    assert check_valid_type(new_order, Sequence)
    G = ref.graph
    edges = list(G.out_edges(ref.node, keys=True, data=True))
    current = [v for _, v, k, d in edges if d['_type'] == FRAMEWORK]
    # [step 2]
    # paranoia only
    assert all(k == 0 for _, _, k, d in edges if d['_type'] == FRAMEWORK), ...
    assert sorted(current) == sorted(new_order), ...

    # [step 3]
    # NOTE[CC]: remove and add back all the out-edges, the LINK ones too: a
    # target keeps its place in the adjacency while any edge to it is left,
    # so removing only the FRAMEWORK edges might not move it (18-dec-2026)
    attributes = {v: d for _, v, _, d in edges if d['_type'] == FRAMEWORK}
    # [step 4]
    G.remove_edges_from([(u, v, k) for u, v, k, _ in edges])
    # [step 5]
    G.add_edges_from((ref.node, v, 0, attributes[v]) for v in new_order)
    # [step 6]
    G.add_edges_from((u, v, k, d) for u, v, k, d in edges if d['_type'] != FRAMEWORK)
```
