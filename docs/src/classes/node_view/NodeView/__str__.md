# NodeView.__str__

Method of `NodeView`, defined in `/src/byron/classes/node_view.py`.

## Overview

A `NodeView` prints as its node, e.g. `n42`. This is what `{_node}` produces in macro texts and labels.

## Pseudocode

```text
return str(self.node)  # (1)
```

## Steps

1. Return `str()` of the node id. `Node` defines only `__repr__`, which `str()` falls back to, so the result is `n` followed by the id.
