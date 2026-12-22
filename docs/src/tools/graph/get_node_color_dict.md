# get_node_color_dict

Function, defined in `src/byron/tools/graph.py`.

## Overview

Assigns each node of a genome a small integer, the same for all the nodes whose syntactic element has the same class, by its `BYRON_CLASS_ID` (until 20-Dec-2026 it used the class name, which the factories make the same for all macros, `M`, and for all frames, `T`). The plot helpers of `Individual` use it to color the nodes.

## Pseudocode

```text
labels ← {};  colors ← {}                                     # (1)
for n in G:                                                   # (2)
    name ← BYRON_CLASS_ID of the class of G.nodes[n]._selement # (2)
    if name ∉ labels: labels[name] ← len(labels)              # (2)
    colors[n] ← labels[name]                                  # (2)
return colors                                                 # (3)
```

## Steps

1. Start with no known classes.
2. For each node, in graph order, read the class id of its selement; a new id gets the next integer. Store the integer of the id as the color of the node.
3. Return the dictionary `{node: color}`.
