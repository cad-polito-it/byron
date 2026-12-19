> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.describe

Method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns a one-line human-readable description of the individual, with its fitness, a summary of its structure, its age and its lineage, each optional. With `max_recursion` greater than 0 (or `None`, for no limit) it also describes the parents, indented, recursively.

## Pseudocode

```text
items ← []                                                                       # (1)
if include_fitness: items += ['fitness: ' + fitness]                             # (1)
if include_structure:                                                            # (2)
    count frames, macros (but NODE_ZERO), non-FRAMEWORK edges, macro parameters  # (2)
    items += ['F frames and M macros (P parameters total, L structural)']        # (2)
if include_age: items += [str(age)]                                              # (3)
if include_lineage: items += [str(lineage)]                                      # (3)
d ← indent + str(self) + ' ⇨ ' + join(items, ' / ')                              # (4)
if max_recursion is None or max_recursion > 0:                                   # (5)
    if max_recursion is not None: max_recursion −= 1                             # (5)
    for p in (lineage.parents if lineage else ()):                               # (5)
        try: d += newline + p.describe(…, indent + '  ')                         # (5)
        on ReferenceError: skip                                                  # (5)
return d                                                                         # (6)
```

## Steps

1. Start from `str(self)`; if requested, add the fitness, which requires the individual to be evaluated.
2. If requested, add the structure: the number of frames, of macros (excluding `NODE_ZERO`), of parameters declared by the macros, and of structural edges (edges that are not `FRAMEWORK`). Each word takes the plural from its own count (until 17-Dec-2026, "macro" used the number of frames, known bug L16).
3. If requested, add the age and the lineage.
4. Join the items with ` / ` after the description and an arrow, prefixed by the current indentation.
5. If recursion is allowed, describe each parent with one more level of indentation and one less level of recursion, appending each on a new line; dead weak proxies are skipped. An individual without a lineage, such as one built directly instead of by an operator, has no parents to describe (until 19-Dec-2026, it raised `AttributeError`). `include_age` is not passed down, so parents always show their age.
6. Return the text.
