# Node.__new__

Method of `Node`, defined in `/src/byron/classes/node.py`.

## Overview

Creates a node id. `Node` is an `int` subclass used to label the nodes of every genome: `Node()` returns the next value of a process-wide counter, so ids are unique across all individuals, while `Node(k)` wraps an explicit value (`NODE_ZERO` is `Node(0)`). The counter is not saved in checkpoints (known bug L6).

## Pseudocode

```text
if node_id is not None: return int.__new__(Node, node_id)  # (1)
_LAST_BYRON_NODE ← _LAST_BYRON_NODE + 1                    # (2)
return int.__new__(Node, _LAST_BYRON_NODE)                 # (2)
```

## Steps

1. With an explicit `node_id`, return a `Node` with that value, without touching the counter.
2. Otherwise, increment the class-wide counter (it starts at 0, so the first automatic id is 1) and return a `Node` with the new value.
