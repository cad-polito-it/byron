# discard_useless_components

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Removes the unconnected and the unreached components of a genome: the nodes that are not descendants of the first tree, nor part of the subroutines (the trees called through references) that the first tree reaches. The subtrees that are reached are attached to `NODE_ZERO`, so that the tree structure stays valid. It changes the graph in place. The `@genetic_operator` wrapper does not call it, but the method of [`Individual`](../../classes/individual/Individual.md) with the same name.

## Pseudocode

```text
H ← the genome's edges, with NODE_ZERO connected only to the first tree               # [1]
H_framework ← the same, with the FRAMEWORK edges only                                 # [1]
remove from G the nodes that are not in H                                             # [2]
while some node is reachable in H but not in H_framework:                             # [3]
    for n ∈ sorted(those nodes):                                                      # [4]
        tree_parent ← the root of its framework tree, or n if it has none             # [4]
        connect NODE_ZERO to tree_parent in H and in H_framework                      # [5]
remove from G the nodes that NODE_ZERO does not reach in H                            # [6]
```

## Known bugs

- **L12** (Low): a second, unused implementation of [`Individual.discard_useless_components`](../../classes/individual/Individual.md).

## Implementation

```python
def discard_useless_components(G: nx.MultiDiGraph) -> None:
    # [step 1]
    # generate a MultiDiGraph with the provided edges and unconnect all the
    # tree except the first
    def multi_di_graph_with_unconnected_zero(edges: Iterable[tuple]) -> nx.MultiDiGraph:
        h = nx.MultiDiGraph()
        h.add_edges_from(edges)
        h.remove_node(NODE_ZERO)
        node_zero, first_tree = next((u, v) for u, v in G.edges(NODE_ZERO))
        h.add_edge(node_zero, first_tree)
        return h

    H = multi_di_graph_with_unconnected_zero(G.out_edges(keys=False))
    H_framework = multi_di_graph_with_unconnected_zero(
        (u, v) for u, v, d in G.out_edges(keys=False, data='_type') if d == FRAMEWORK
    )

    # [step 2]
    # remove unconnected nodes
    G.remove_nodes_from(G.nodes - H.nodes)

    # [step 3]
    # add recursively the connections to the subroutine subtrees
    while len(nodes_to_connect := nx.descendants(H, NODE_ZERO) - nx.descendants(H_framework, NODE_ZERO)) != 0:
        # [step 4]
        # NOTE[CC]: fix, the nodes were visited in the order of a set, and the
        # tree parent was an arbitrary ancestor, so the order of the subtrees
        # depended on how the sets were built; now the nodes are sorted, and
        # the tree parent is the root of the framework tree (18-dec-2026)
        for n in sorted(nodes_to_connect):
            if n in H_framework.nodes:
                # the ancestors form a chain, with a single root with no
                # framework parent, but NODE_ZERO, once it is connected
                (tree_parent,) = [
                    a
                    for a in nx.ancestors(H_framework, n) | {n}
                    if a != NODE_ZERO and not set(H_framework.predecessors(a)) - {NODE_ZERO}
                ]
            else:
                tree_parent = n
            # [step 5]
            H.add_edge(NODE_ZERO, tree_parent)
            H_framework.add_edge(NODE_ZERO, tree_parent)

    # [step 6]
    # removes the nodes not useful (not descendants of the first tree, nor
    # part of subroutines called by it)
    nodes_to_remove = H.nodes - (nx.descendants(H, NODE_ZERO) | {NODE_ZERO})
    G.remove_nodes_from(sorted(nodes_to_remove))
```
