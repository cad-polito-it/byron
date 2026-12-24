# get_siblings

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns all the successors of the only predecessor of a node, i.e., the node itself and its siblings, as a tuple of node ids. In paranoia mode it is an error to ask for `NODE_ZERO`, which has no siblings. For the siblings without the node, see [`get_context`](get_context.md).

## Implementation

```python
def get_siblings(ref: NodeReference) -> tuple[int]:
    assert ref.node != NODE_ZERO, f"{PARANOIA_VALUE_ERROR}: NODE_ZERO has no siblings"
    return get_successors(NodeReference(ref.graph, get_predecessor(ref)))
```
