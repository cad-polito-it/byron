# NodeView.tree

Cached property of `NodeView`, defined in `/src/byron/classes/node_view.py`.

## Overview

The structure tree of the genome that contains the node (`FRAMEWORK` edges only), cached in the view at the first access.

## Pseudocode

```text
return get_structure(G)  # (1)
```

## Steps

1. Return the structure tree of the graph, which is itself shared through the cache of `get_structure`.
