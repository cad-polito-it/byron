# _unroll_frame

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/graph_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/graph_tools.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Adds a frame node and, recursively, the nodes of its successors under it, linked with `FRAMEWORK` edges in the order of `successors` (for an alternative, the random choice; for a bunch, a random number of random picks). Returns the new node. Used by [`_recursive_unroll`](_recursive_unroll.md).

## Pseudocode

```text
node ← new Node; instance ← frame_class()                      # [1]
store type FRAME and the instance in the node                   # [1]
for f in instance.successors:                                   # [2]
    child ← _recursive_unroll(f, G, depths); add FRAMEWORK edge node → child   # [2]
return node                                                     # [3]
```

## Implementation

```python
def _unroll_frame(frame_class, G, depths) -> int:
    # [step 1]
    node_id = Node()
    G.add_node(node_id)
    frame_instance = frame_class()
    G.nodes[node_id]['_type'] = FRAME
    G.nodes[node_id]['_selement'] = frame_instance
    # [step 2]
    for f in frame_instance.successors:
        new_node_id = _recursive_unroll(f, G, depths)
        G.add_edge(node_id, new_node_id, _type=FRAMEWORK)  # Checkout test/paranoia/networkx
    # [step 3]
    return node_id
```
