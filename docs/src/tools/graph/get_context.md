# get_context

Function.

| | |
| --- | --- |
| Source | `tools/graph.py` |
| Code last changed | `84735bf`, 2026-12-13, version 0.8a1.dev67 (feat(tools): add get_context, the neighborhood of a node) |
| Page written | 2026-12-24 |

## Overview

Returns the neighborhood of a node in the tree and in the graph, as a [`NodeContext`](NodeContext.md). `NODE_ZERO` has no siblings.

## Pseudocode

```text
T ← get_structure(G)                                                           # [1]
siblings ← ∅ if the node is NODE_ZERO else the children of its parent − {node}  # [2]
return NodeContext(ancestors, descendants, siblings, LINK sources, LINK targets)   # [3]
```

## Implementation

```python
def get_context(ref: NodeReference) -> NodeContext:
    # [step 1]
    G = ref.graph
    T = get_structure(G)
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
