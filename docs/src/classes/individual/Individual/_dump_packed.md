> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual._dump_packed

Static method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Writes the text of the packed tree of a frame parameter, the string that takes the place of the placeholder of the parameter in its macro. The text starts from `context`, the extra parameters of the frames around the macro; if the `STRIP` of the parameter is `'strip'` or `'sympy'`, the option `$stripped` is forced over them, while the elements of the tree may still set their own extra parameters. The text is then simplified by SymPy (see `_simplify_with_sympy`), or passed to the callable `STRIP` (see `frame_parameter`).

## Pseudocode

```text
P ← copy(context)                                                            # (1)
S ← parameter.STRIP                                                         # (2)
if S ∈ {'strip', 'sympy'}: P |= {$stripped: True} | STRIPPED_PARAMETERS     # (2)
L ← _recursive_flatten_frames(parameter.value, T, P, (), [])                 # (3)
X ← _dump_frame_list(L, T, P, packed)                                        # (4)
if S = 'sympy': X ← _simplify_with_sympy(X)                                 # (5)
else if S is callable: X ← S(X)                                              # (5)
return X                                                                     # (5)
```

## Steps

1. Start from the extra parameters of the frames around the macro, so that the tree inherits, e.g., the `_label` or the `_comment` of the program, and is stripped if an outer frame declares `$stripped`.
2. A parameter whose `STRIP` is `'strip'` (the default of `frame_parameter`) or `'sympy'` forces `$stripped` and the values of `STRIPPED_PARAMETERS`: no node information and nothing after the macros, so the tree becomes one string. With `None` or a callable, the options stay as they are around the macro.
3. Flatten the tree from its root. The paths start at the root, so the `EXTRA_PARAMETERS` of its elements apply over `P`, as in `dump`. `T` is the structure tree of `dump`, in which the packed roots have no parent.
4. Write the list with `_dump_frame_list`, which writes the nested frame parameters too.
5. With `'sympy'`, simplify the text as an expression with `_simplify_with_sympy`; with a callable, replace the text with its result. Return the text. Before 18-Dec-2026 the text went through `sympy.parse_expr` with the default settings, which gave SymPy's names their meaning and raised on some text.
