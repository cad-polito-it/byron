# _macros_by_typepath

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Maps each TypePath to the macros that have it. The TypePath of a node lists the types of the elements from `NODE_ZERO` down to the node itself, as the `_typepath` tag does; it is computed here, with `NodeView.typepath`, since the tags of a clone may be stale. Macros without swappable parameters (`_is_swappable`) are skipped, since swapping them changes nothing, and so is `NODE_ZERO`. TypePaths appear in the preorder of the structure tree, never in the order of a set: classes hash by their ids, strings whose hashes Python randomizes in each process, so that order would differ between processes.

Used by the genetic operator `swap_selement`, directly or through other helpers.

## Pseudocode

```text
macros ← {}                                                                # (1)
for n ∈ select_nodes(G, element=Macro, parameter=ParameterABC):           # (2)
    if n has a swappable parameter:                                       # (3)
        append n to macros[NodeView(n).typepath]                          # (3)
return macros                                                              # (4)
```

## Steps

1. Start with an empty dictionary, which keeps the insertion order.
2. Select with `select_nodes` the macros that hold a parameter, in the preorder of the structure tree, following `FRAMEWORK` edges only, with the children in phenotype order; `NODE_ZERO` is skipped.
3. Record each macro with at least one swappable parameter under its TypePath.
4. Return the map.
