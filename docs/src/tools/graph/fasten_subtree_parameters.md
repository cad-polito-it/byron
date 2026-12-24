# fasten_subtree_parameters

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Fastens all the structural parameters of a subtree: for each parameter in the subtree rooted at the node, if it is structural (a reference), it calls its `fasten` with the node that holds it, so that the reference points at a valid target in the genome.

## Implementation

```python
def fasten_subtree_parameters(node_reference: NodeReference) -> None:
    for n, p in get_node_parameters(node_reference.graph, node_reference.node):
        if isinstance(p, ParameterStructuralABC):
            p.fasten(NodeReference(node_reference.graph, n))
```
