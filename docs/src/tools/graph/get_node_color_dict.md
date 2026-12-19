> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# get_node_color_dict

Function, defined in `src/byron/tools/graph.py`.

## Overview

Assigns each node of a genome a small integer, the same for all the nodes whose syntactic element has the same class name. The plot helpers of `Individual` use it to color the nodes.

## Pseudocode

```text
labels ← {};  colors ← {}                                  # (1)
for n in G:                                                # (2)
    name ← class name of G.nodes[n]._selement              # (2)
    if name ∉ labels: labels[name] ← len(labels)           # (2)
    colors[n] ← labels[name]                               # (2)
return colors                                              # (3)
```

## Steps

1. Start with no known class names.
2. For each node, in graph order, read the class name of its selement; a new name gets the next integer. Store the integer of the name as the color of the node.
3. Return the dictionary `{node: color}`.
