# _is_within

Function, defined in `src/byron/tools/selector.py`.

## Overview

Tells whether a path holds an element instance, compared by identity, or an element of a class, or of a class with a given name. The path includes the node itself, so an instance of the class is within itself. Used by `select_nodes` for the filter `within`, when it is not a node.

## Pseudocode

```text
if within is an SElement: return any(e is within for e ∈ path)  # (1)
return any(type(e) = within for e ∈ path)                         # (2)
```

## Steps

1. An element instance is looked for by identity, e.g., the enclosing frame that bounds the scope of a global reference.
2. A class, or a name, is compared with `==` to the class of each element (see `SElementMeta`).
