> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.from_json

Method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Rebuilds, in place, an individual saved by `to_json`, using the elements of the current grammar matched by their number in its signature. The individual must be new, with only `NODE_ZERO`. The lineage keeps the operator, found by name among the built-in operators, but no parents: only a population can resolve them.

## Pseudocode

```text
assert nodes(G) = [NODE_ZERO]                                                  # (1)
elements ← signature(top_frame).elements;  structural ← []                     # (2)
for d in data.nodes:                                                           # (3)
    if d.element = 'zero': continue                                            # (3)
    if d.element is not a valid index: raise SerializationError                # (3)
    E ← elements[d.element]                                                    # (3)
    if E is neither a Macro nor a frame: raise SerializationError              # (3)
    add Node(d.id) with _type = MACRO or FRAME, _selement = E()                # (4)
    for (name, P) in E.PARAMETERS:                                             # (5)
        if name ∉ d.parameters: raise SerializationError                       # (5)
        G.nodes[d.id][name] ← P()                                              # (5)
        if P is structural: structural += [(the parameter, saved value)]       # (5)
        else: the parameter.from_json(saved value)                             # (5)
        (a shared parameter is bound to G first)                               # (5)
for d in data.nodes: for c in d.children:                                      # (6)
    if Node(c) ∉ G: raise SerializationError                                   # (6)
    add FRAMEWORK edge d.id → c                                                # (6)
fasten_subtree_parameters(NodeReference(G, NODE_ZERO))                         # (7)
for (p, saved) in structural: p.from_json(saved)                               # (7)
self._id ← data.id;  self._fitness ← fitness_from_json(data.fitness)           # (8)
self._age ← Age() restored from data.age                                       # (8)
self._lineage ← Lineage(operator named data.lineage.operator, or None, ())     # (9)
```

## Steps

1. In paranoia mode, check that the genome holds only `NODE_ZERO`.
2. Get the elements of the current grammar in signature order.
3. For each saved node other than `zero`, check that its element number is an integer within range and that the element is a macro or a frame; otherwise raise `SerializationError`.
4. Add the node with its saved id and a new instance of the element.
5. For each parameter declared by the element, raise `SerializationError` if the saved node has no value for it; otherwise create a new parameter instance. A shared parameter is bound to the genome first (`ParameterSharedABC.bind`), so that the first one owns the value and restores it. Non-structural parameters are restored at once; structural ones are set aside, because they need their node fastened and their targets in place.
6. Add the `FRAMEWORK` edges from each node to its children, in the saved order, after checking that every child exists.
7. Fasten all the structural parameters to their nodes, then restore their values, which recreates the `LINK` edges.
8. Restore the id, the fitness (through `fitness_from_json`) and the age. The individual counter is not advanced here: `Population.from_json` moves it past the loaded ids.
9. Set the lineage to the built-in operator with the saved name (from `get_operators()`), or `None` if there is none, with no parents.
