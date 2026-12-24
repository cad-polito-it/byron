# get_siblings

Function.

| | |
| --- | --- |
| Source | `tools/graph.py` |
| Code last changed | `6a2f294`, 2026-12-17, version 0.8a1.dev68 (feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more) |
| Page written | 2026-12-24 |

## Overview

Returns all the successors of the only predecessor of a node, i.e., the node itself and its siblings, as a tuple of node ids. In paranoia mode it is an error to ask for `NODE_ZERO`, which has no siblings. For the siblings without the node, see [`get_context`](get_context.md).

## Implementation

```python
def get_siblings(ref: NodeReference) -> tuple[int]:
    assert ref.node != NODE_ZERO, f"{PARANOIA_VALUE_ERROR}: NODE_ZERO has no siblings"
    return get_successors(NodeReference(ref.graph, get_predecessor(ref)))
```
