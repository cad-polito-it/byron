# fasten_subtree_parameters

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:29 |

## Overview

Fastens the parameters of a subtree: for each parameter in the subtree rooted at the node, it calls its `fasten` with the node that holds it, so that a reference points at a valid target in the genome. Only the structural parameters, and the alternatives of parameters that may take their form, keep the node; the `fasten` of the others does nothing.

## Implementation

```python
def fasten_subtree_parameters(node_reference: NodeReference) -> None:
    for n, p in get_node_parameters(node_reference.graph, node_reference.node):
        p.fasten(NodeReference(node_reference.graph, n))
```
