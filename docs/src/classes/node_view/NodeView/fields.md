# NodeView.fields

Property of `NodeView`, defined in `/src/byron/classes/node_view.py`.

## Overview

The sorted list of the public attribute names of the view (`children`, `graph`, `node`, `p`, …), to discover what can be used in placeholders such as `{_node.path_string}`.

## Pseudocode

```text
return sorted(k ∈ dir(self) | k does not start with '_')  # (1)
```

## Steps

1. List the names returned by `__dir__`, drop those starting with `_`, and sort them.
