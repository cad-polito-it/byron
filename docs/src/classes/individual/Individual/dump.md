> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.dump

Method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Renders the individual as text, its phenotype. The structure tree is flattened depth-first; each node is rendered with its own and inherited extra parameters (`_text_before_node`, `_label`, `_text_before_macro`, …), the macro text with its parameter values, optional debug comments, and the separators of bunches that define one. `extra_parameters` overrides the global defaults and options at call time. With the option `$dump_header` false, node 0, which holds the header written by `MacroZero`, is not dumped. With the option `$stripped`, the dump is the bare program: the values of `STRIPPED_PARAMETERS` (no header, no node information, nothing after the macros) are forced over the defaults and `extra_parameters`, but not over the extra parameters of the frames and macros. A frame or a macro may also declare `$stripped` in its own extra parameters: then it strips its subtree, and, if it is the top frame, drops the header too. The trees of frame parameters are not written on their own: each one is written inside the macros of the parameters that reference it (`_dump_frame_list`, `_dump_packed`).

## Pseudocode

```text
extra_parameters ← DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS | extra_parameters  # (1)
if extra_parameters.$stripped: extra_parameters |= STRIPPED_PARAMETERS            # (1)
T ← copy of get_structure(G)                                                      # (2)
packed ← _packed_roots(G);  remove from T the edges that enter packed             # (3)
for each child c of NODE_ZERO in T whose element has FORCED_PARENT F:             # (4)
    move c under the first node whose element class is F                          # (4)
L ← _recursive_flatten_frames(NODE_ZERO, T, extra_parameters, (), [])             # (5)
if not _path_parameters(extra_parameters, path of the top frame).$dump_header:    # (5)
    remove NODE_ZERO from L                                                       # (5)
return _dump_frame_list(L, T, extra_parameters, packed)                           # (6)
```

## Steps

1. Merge the current global defaults and options (see `set_global_parameter` and `set_global_option`) with `extra_parameters`, if given, which override them. A partial dictionary is enough: before 16-Dec-2026 it replaced the defaults, and the dump raised `KeyError`. If the option `$stripped` is true, after the merge, force the values of `STRIPPED_PARAMETERS`: `$dump_header` and `$dump_node_info` false, `_text_after_macro` empty. They win over `extra_parameters` too, because a population passes all the defaults to `dump`, which therefore cannot tell the values chosen by the caller; the `EXTRA_PARAMETERS` of the elements, merged by `_dump_frame_list`, still win, since they are part of the syntax of the language (e.g., a space between tokens).
2. Copy the structure tree, whose children are in the order of the edges of the genome, the order set by `set_successors_order`. Before 18-Dec-2026 the structure tree sorted them by node id, so the dump ignored that order (H5).
3. Cut from the copy the edges that enter the roots of the packed trees, the trees referenced by frame parameters (`_packed_roots`), so that the flattening never reaches them. Their nodes stay in the copy: `_dump_packed` flattens each tree from its root when a macro writes it.
4. A subtree hung from `NODE_ZERO` whose element declares a `FORCED_PARENT` is moved, in the copy only, under the first node whose element is of that class, so that it is printed there (e.g., subroutines inside a given section).
5. Flatten the tree into a list of `(node reference, path)` in depth-first preorder, where `path` is the tuple of the selements from `NODE_ZERO` to the node (`_recursive_flatten_frames`). If the option `$dump_header` is false, drop `NODE_ZERO`, so neither the header nor the text after it is dumped. The option is read with the extra parameters of the path of the top frame, the first child of `NODE_ZERO`, so that a top frame that declares `$stripped` or `$dump_header` drops the header too; the subtrees hung from `NODE_ZERO` that are not under it, such as subroutines, do not inherit its extra parameters.
6. Write the text of the list with `_dump_frame_list`, which also writes the packed trees inside their macros, and return it. Before 17-Dec-2026 the loop of `_dump_frame_list` was part of this method.
