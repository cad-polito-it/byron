> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual._dump_frame_list

Static method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Writes the text of a flattened list of nodes, each a `(node reference, path)` pair in the order of the phenotype: the body of `dump`, and the trees of the frame parameters for `_dump_packed`. Each node is rendered with its own and inherited extra parameters (`_text_before_node`, `_label`, `_text_before_macro`, …), the macro text with its parameter values, optional debug comments, and the separators of bunches that define one. A frame parameter writes the text of its packed tree; the root of a packed tree never gets a label.

## Pseudocode

```text
for each (nr, path) in L whose parent element has a SEPARATOR:                    # (1)
    children[parent of nr in T] += [nr.node]                                      # (1)
phenotype ← ''
for (nr, path) in L:                                                              # (2)
    P ← _path_parameters(extra_parameters, path)                                  # (2)
        | {_node: NodeView(nr), _byron: BYRON} | attributes of nr.node            # (2)
    for each frame parameter p of nr.node, named k:                               # (3)
        C ← _path_parameters(extra_parameters, path without nr)                   # (3)
        P[k] ← _dump_packed(G, T, p, C, packed)                                   # (3)
    if nr is not the first child of a bunch with a SEPARATOR:                     # (4)
        phenotype += SEPARATOR                                                    # (4)
    bag ← ValueBag(P)                                                             # (5)
    s ← bag._text_before_node                                                     # (5)
    if in_degree(nr.node) > 1 and nr.node ∉ packed:                               # (6)
        s += bag._label formatted with bag                                        # (6)
    if nr.node is a MACRO:                                                        # (7)
        s += bag._text_before_macro + element.dump(bag)                           # (7)
        if bag.$dump_node_info and nr.node ≠ NODE_ZERO: s += '  ' + comment       # (7)
        s += bag._text_after_macro                                                # (7)
    else if nr.node is a FRAME:                                                   # (8)
        s += bag._text_before_frame                                               # (8)
        if bag.$dump_node_info: s += comment + bag._text_after_macro              # (8)
        s += bag._text_after_frame                                                # (8)
    s += bag._text_after_node                                                     # (9)
    if not bag.$omit_from_dump: phenotype += s                                    # (9)
return phenotype                                                                  # (10)
```

## Steps

1. For every node whose parent element has a `SEPARATOR` (bunches can define one), record the node among the children of its parent, in flattening order.
2. For each node, merge into one dictionary, with later values winning: the extra parameters given, the `EXTRA_PARAMETERS` of every element along the path (so the closest element wins; see `_path_parameters` for `$stripped`), `_node` (a `NodeView` of the node), `_byron` (the `Byron` info object), and the node's own attributes, i.e., its parameters.
3. Replace each frame parameter of the node with the text of its packed tree, written by `_dump_packed`. The text starts from the extra parameters of the frames around the macro, that is, along its path without the macro itself, whose own extra parameters (e.g., its `_text_after_macro`) concern only the macro. Nested frame parameters are written in the same way, recursively; the recursion ends because a packed tree never reaches itself (see `_frame_parameter`). Added on 17-Dec-2026.
4. If the node is a child of a bunch with a separator and not its first child, append the separator.
5. Wrap the dictionary in a `ValueBag` and start the node's text with `_text_before_node`. Its value is inserted literally, not formatted, despite the documentation (L17).
6. If the node is the target of a reference (more than one incoming edge), add its `_label`, formatted with the bag (e.g., `{_node} :`). The root of a packed tree is the target of its frame parameters, but it is written inside their macros, so it gets no label.
7. For a macro, add `_text_before_macro`, the macro text rendered by `Macro.dump`, an optional comment with the path and the type of the node if the option `$dump_node_info` is set (not for `NODE_ZERO`), and `_text_after_macro`.
8. For a frame, add `_text_before_frame`, the optional debug comment followed by `_text_after_macro`, and `_text_after_frame`.
9. Add `_text_after_node`, and append the node's text to the phenotype unless the option `$omit_from_dump` is set.
10. Return the phenotype.
