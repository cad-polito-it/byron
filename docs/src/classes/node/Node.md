# Node

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/node.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/node.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* |
| **Doc time** | 25-Dec-2026 18:44:14 |

## Overview

A subclass of `int` that guarantees the uniqueness of the ids of the nodes: `Node()` takes a new id from the counters (`IDS.next('node')`), `Node(n)` wraps an existing one. Its `repr` is `n<id>`, as in the dump. `NODE_ZERO = Node(0)`, defined at the end of the module, is the root of every genome. It has two static methods that relabel the nodes of a genome.

## \_\_new\_\_

Returns the node with the given id, or a new one if none is given.

```python
def __new__(cls, node_id: int | None = None) -> Self:
    if node_id is not None:
        return int.__new__(cls, node_id)
    return int.__new__(cls, IDS.next('node'))  # NOTE[GX]: see ids.py (17-dec-2026)
```

## \_\_repr\_\_

Magic method: `n` and the id.

## reset\_labels

A static method: sets the labels of the nodes of a genome to new unique numbers (node zero keeps its label), in place. The order of the nodes and of the edges is kept, and so is the order of the children of each node in the syntactic tree. The old label is stored in the attribute `%old_label`, and the structural parameters are fastened again. Used when cloning, so that two individuals never share a node id.

### Pseudocode

```text
new_labels ← {k: Node() for k ∈ G.nodes, k ≠ NODE_ZERO}                          # [1]
_relabel_nodes_ordered(G, new_labels, G)                                         # [2]
for k, v ∈ new_labels: G.nodes[v]['%old_label'] ← k                              # [3]
fasten the parameters of the tree                                                # [4]
```

### Implementation

```python
@staticmethod
def reset_labels(G: nx.MultiDiGraph) -> None:
    from byron.classes.node_reference import NodeReference
    from byron.tools.graph import fasten_subtree_parameters

    # [step 1]
    new_labels = {k: Node() for k in G.nodes if k != NODE_ZERO}
    # [step 2]
    _relabel_nodes_ordered(G, new_labels, G)
    # [step 3]
    for k, v in new_labels.items():
        G.nodes[v]['%old_label'] = k
    # [step 4]
    fasten_subtree_parameters(NodeReference(G, NODE_ZERO))
```

## relabel\_to\_canonic\_form

A static method: returns a copy of the genome with canonical labels. The nodes are numbered in the depth-first preorder of the syntactic tree from `NODE_ZERO`, i.e., in the order of the phenotype, then the nodes it does not reach, if any, in graph order, so that the same structure always gets the same labels. The old label is stored in `%old_label`, and the structural parameters are fastened again. The canonic form is the basis of the fingerprint of an individual.

### Pseudocode

```text
order ← DFS preorder of the structure from NODE_ZERO (∅ if absent)                # [1]
order += the nodes not reached, in graph order                                    # [2]
new_labels ← {k: Node(i) for i, k ∈ order}                                        # [3]
H ← an empty graph with those nodes; G ← _relabel_nodes_ordered(G, new_labels, H) # [4]
for k, v ∈ new_labels: G.nodes[v]['%old_label'] ← k; fasten the parameters         # [5]
return G                                                                          # [6]
```

### Implementation

```python
@staticmethod
def relabel_to_canonic_form(G: nx.MultiDiGraph) -> nx.MultiDiGraph:
    from byron.classes.node_reference import NodeReference
    from byron.tools.graph import fasten_subtree_parameters, get_syntactic_tree

    # [step 1]
    # NOTE[GX]: number the nodes in the order of the phenotype, not in
    # graph order, so that the same structure gets the same labels (18-dec-2026)
    order = list(nx.dfs_preorder_nodes(get_syntactic_tree(G), NODE_ZERO)) if NODE_ZERO in G else list()
    # [step 2]
    reached = set(order)
    order += [n for n in G.nodes if n not in reached]
    # [step 3]
    new_labels = {k: Node(i) for i, k in enumerate(order)}
    # [step 4]
    H = G.__class__()
    H.add_nodes_from(new_labels.values())  # the copy lists nodes by label
    G = _relabel_nodes_ordered(G, new_labels, H)
    # [step 5]
    for k, v in new_labels.items():
        G.nodes[v]['%old_label'] = k
    fasten_subtree_parameters(NodeReference(G, NODE_ZERO))
    # [step 6]
    return G
```
