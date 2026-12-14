# _unroll_macro

Private function, defined in `/src/byron/operators/graph_tools.py`.

## Overview

Adds a `MACRO` node for a macro type, holding a fresh, uninitialized instance of each of its parameters. Macros are the leaves of the structure tree, so there is no recursion.

## Pseudocode

```text
n ← Node();  add n to G                                 # (1)
m ← macro_class()                                       # (2)
G.nodes[n] ← {_type: MACRO, _selement: m}               # (2)
for (name, P) in m.parameter_types:                     # (3)
    G.nodes[n][name] ← P()                              # (3)
return n                                                # (4)
```

## Steps

1. Create a new node with a fresh id and add it to the graph.
2. Instantiate the macro class, and store `_type = MACRO` and the instance as `_selement` in the node.
3. For each parameter of the macro, store a new instance of its parameter class under the parameter name. The values are left unset (`None`); shared parameters, though, all point to the same process-wide instance (known bug H3).
4. Return the new node.
