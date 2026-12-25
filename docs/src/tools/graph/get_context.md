# get_context

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 13-Dec-2026 15:00:14 |
| **Commit** | [`84735bf`](https://github.com/cad-polito-it/byron/commit/84735bfe1ab781621164b1f9a8a7a372a78fa9aa) *feat(tools): add get_context, the neighborhood of a node* |
| **Doc time** | 25-Dec-2026 18:44:14 |

## Overview

Returns the neighborhood of a node in the tree and in the graph, as a [`NodeContext`](NodeContext.md). `NODE_ZERO` has no siblings.

## Pseudocode

```text
T ← get_syntactic_tree(G)                                                           # [1]
siblings ← ∅ if the node is NODE_ZERO else the children of its parent − {node}  # [2]
return NodeContext(ancestors, descendants, siblings, LINK sources, LINK targets)   # [3]
```

## Implementation

```python
def get_context(ref: NodeReference) -> NodeContext:
    # [step 1]
    G = ref.graph
    T = get_syntactic_tree(G)
    # [step 2]
    if ref.node == NODE_ZERO:
        siblings = frozenset()
    else:
        siblings = frozenset(get_successors(NodeReference(G, get_predecessor(ref)))) - {ref.node}
    # [step 3]
    return NodeContext(
        parents=frozenset(nx.ancestors(T, ref.node)),
        descendants=frozenset(nx.descendants(T, ref.node)),
        siblings=siblings,
        referenced=frozenset(u for u, _, d in G.in_edges(ref.node, data='_type') if d == LINK),
        references=frozenset(v for _, v, d in G.out_edges(ref.node, data='_type') if d == LINK),
    )
```
