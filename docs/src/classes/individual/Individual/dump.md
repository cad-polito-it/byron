# Individual.dump

Method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Renders the individual as text, its phenotype. The structure tree is flattened depth-first; each node is rendered with its own and inherited extra parameters (`_text_before_node`, `_label`, `_text_before_macro`, …), the macro text with its parameter values, optional debug comments, and the separators of bunches that define one. `extra_parameters` overrides the global defaults and options at call time. With the option `$dump_header` false, node 0, which holds the header written by `MacroZero`, is not dumped. With the option `$stripped`, the dump is the bare program: the values of `STRIPPED_PARAMETERS` (no header, no node information, nothing after the macros) are forced over the defaults and `extra_parameters`, but not over the extra parameters of the frames and macros. A frame or a macro may also declare `$stripped` in its own extra parameters: then it strips its subtree, and, if it is the top frame, drops the header too.

## Pseudocode

```text
extra_parameters ← DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS | extra_parameters  # (1)
if extra_parameters.$stripped: extra_parameters |= STRIPPED_PARAMETERS            # (1)
T ← copy of get_structure(G)                                                      # (2)
for each child c of NODE_ZERO in T whose element has FORCED_PARENT F:             # (3)
    move c under the first node whose element class is F                          # (3)
L ← _recursive_flatten_frames(NODE_ZERO, T, extra_parameters, (), [])             # (4)
if not _path_parameters(extra_parameters, path of the top frame).$dump_header:    # (4)
    remove NODE_ZERO from L                                                       # (4)
for each (nr, path) in L whose parent element has a SEPARATOR:                    # (5)
    children[parent of nr in T] += [nr.node]                                      # (5)
phenotype ← ''
for (nr, path) in L:                                                              # (6)
    P ← _path_parameters(extra_parameters, path)                                  # (6)
        | {_node: NodeView(nr), _byron: BYRON} | attributes of nr.node            # (6)
    if nr is not the first child of a bunch with a SEPARATOR:                     # (7)
        phenotype += SEPARATOR                                                    # (7)
    bag ← ValueBag(P)                                                             # (8)
    s ← bag._text_before_node                                                     # (8)
    if in_degree(nr.node) > 1: s += bag._label formatted with bag                 # (9)
    if nr.node is a MACRO:                                                        # (10)
        s += bag._text_before_macro + element.dump(bag)                           # (10)
        if bag.$dump_node_info and nr.node ≠ NODE_ZERO: s += '  ' + comment       # (10)
        s += bag._text_after_macro                                                # (10)
    else if nr.node is a FRAME:                                                   # (11)
        s += bag._text_before_frame                                               # (11)
        if bag.$dump_node_info: s += comment + bag._text_after_macro              # (11)
        s += bag._text_after_frame                                                # (11)
    s += bag._text_after_node                                                     # (12)
    if not bag.$omit_from_dump: phenotype += s                                    # (12)
return phenotype                                                                  # (13)
```

## Steps

1. Merge the current global defaults and options (see `set_global_parameter` and `set_global_option`) with `extra_parameters`, if given, which override them. A partial dictionary is enough: before 16-Dec-2026 it replaced the defaults, and the dump raised `KeyError`. If the option `$stripped` is true, after the merge, force the values of `STRIPPED_PARAMETERS`: `$dump_header` and `$dump_node_info` false, `_text_after_macro` empty. They win over `extra_parameters` too, because a population passes all the defaults to `dump`, which therefore cannot tell the values chosen by the caller; the `EXTRA_PARAMETERS` of the elements, merged in step 6, still win, since they are part of the syntax of the language (e.g., a space between tokens).
2. Copy the structure tree, which orders children by node id, not by the adjacency of the genome (PROBLEMS.md H5).
3. A subtree hung from `NODE_ZERO` whose element declares a `FORCED_PARENT` is moved, in the copy only, under the first node whose element is of that class, so that it is printed there (e.g., subroutines inside a given section).
4. Flatten the tree into a list of `(node reference, path)` in depth-first preorder, where `path` is the tuple of the selements from `NODE_ZERO` to the node (`_recursive_flatten_frames`). If the option `$dump_header` is false, drop `NODE_ZERO`, so neither the header nor the text after it is dumped. The option is read with the extra parameters of the path of the top frame, the first child of `NODE_ZERO`, so that a top frame that declares `$stripped` or `$dump_header` drops the header too; the subtrees hung from `NODE_ZERO` that are not under it, such as subroutines, do not inherit its extra parameters.
5. For every node whose parent element has a `SEPARATOR` (bunches can define one), record the node among the children of its parent, in flattening order.
6. For each node, merge into one dictionary, with later values winning: the extra parameters given, the `EXTRA_PARAMETERS` of every element along the path (so the closest element wins; see `_path_parameters` for `$stripped`), `_node` (a `NodeView` of the node), `_byron` (the `Byron` info object), and the node's own attributes, i.e., its parameters.
7. If the node is a child of a bunch with a separator and not its first child, append the separator.
8. Wrap the dictionary in a `ValueBag` and start the node's text with `_text_before_node`. Its value is inserted literally, not formatted, despite the documentation (PROBLEMS.md L17).
9. If the node is the target of a reference (more than one incoming edge), add its `_label`, formatted with the bag (e.g., `{_node} :`).
10. For a macro, add `_text_before_macro`, the macro text rendered by `Macro.dump`, an optional comment with the path and the type of the node if the option `$dump_node_info` is set (not for `NODE_ZERO`), and `_text_after_macro`.
11. For a frame, add `_text_before_frame`, the optional debug comment followed by `_text_after_macro`, and `_text_after_frame`.
12. Add `_text_after_node`, and append the node's text to the phenotype unless the option `$omit_from_dump` is set.
13. Return the phenotype.
