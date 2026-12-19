> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _unroll_macro

Private function, defined in `src/byron/operators/graph_tools.py`.

## Overview

Adds a `MACRO` node for a macro type, holding a fresh, uninitialized instance of each of its parameters. Macros are the leaves of the structure tree, so there is no recursion.

Used by the genetic operators `random_individual` and `add_macro_to_bunch`, directly or through other helpers.

## Pseudocode

```text
n ← Node();  add n to G                                 # (1)
m ← macro_class()                                       # (2)
G.nodes[n] ← {_type: MACRO, _selement: m}               # (2)
for (name, P) in m.parameter_types:                     # (3)
    G.nodes[n][name] ← P()                              # (3)
    if it is a shared parameter: bind it to G           # (3)
return n                                                # (4)
```

## Steps

1. Create a new node with a fresh id and add it to the graph.
2. Instantiate the macro class, and store `_type = MACRO` and the instance as `_selement` in the node.
3. For each parameter of the macro, store a new instance of its parameter class under the parameter name. The values are left unset (`None`). A shared parameter is bound to the genome, so it shares the value of the other instances of its class in this genome, and of no other (`ParameterSharedABC.bind`; before 17-Dec-2026 the value was shared by the whole process, known bug H3).
4. Return the new node.
