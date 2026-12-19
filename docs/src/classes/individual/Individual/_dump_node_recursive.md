> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual._dump_node_recursive

Private static method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

An older, recursive way to render a subtree as text, superseded by `dump`, which flattens the tree first. Nothing in Byron calls it. It differs from `dump` in the precedence of the extra parameters (the element's `EXTRA_PARAMETERS` override the node's own attributes), and it supports neither forced parents, nor separators, nor `$omit_from_dump`.

## Pseudocode

```text
P ← extra_parameters | attributes of nr.node                         # (1)
P ← P | {_node: NodeView(nr), _byron: BYRON}                         # (1)
P ← P | G.nodes[nr.node]._selement.EXTRA_PARAMETERS                  # (1)
bag ← ValueBag(P)                                                    # (2)
s ← render the node as dump does (before node, label, macro or frame text, after node)  # (2)
dump ← dump + s                                                      # (3)
for each child c of nr.node in T:                                    # (4)
    dump ← _dump_node_recursive(NodeReference(G, c), T, P, dump)     # (4)
return dump                                                          # (5)
```

## Steps

1. Merge the inherited parameters, the node's attributes, `_node`, `_byron` and the `EXTRA_PARAMETERS` of the node's element, in this order.
2. Render the node like `dump`: `_text_before_node`, the label if the node is referenced, the macro text with `_text_before_macro`/`_text_after_macro` and the optional debug comment, or the frame texts, then `_text_after_node`.
3. Append the text to the accumulated string.
4. Recurse on the children, passing down the merged parameters, so the node's own parameter values are inherited by its descendants.
5. Return the accumulated text.
