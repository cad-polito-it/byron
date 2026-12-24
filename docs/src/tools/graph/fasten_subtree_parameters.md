# fasten_subtree_parameters

Function.

| | |
| --- | --- |
| Source | `tools/graph.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |

## Overview

Fastens all the structural parameters of a subtree: for each parameter in the subtree rooted at the node, if it is structural (a reference), it calls its `fasten` with the node that holds it, so that the reference points at a valid target in the genome.

## Implementation

```python
def fasten_subtree_parameters(node_reference: NodeReference) -> None:
    for n, p in get_node_parameters(node_reference.graph, node_reference.node):
        if isinstance(p, ParameterStructuralABC):
            p.fasten(NodeReference(node_reference.graph, n))
```
