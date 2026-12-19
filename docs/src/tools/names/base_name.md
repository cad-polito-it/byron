> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# base_name

Function, defined in `src/byron/tools/names.py`.

## Overview

Extracts the base name of a syntactic element from its decorated name: the text between the first pair of brackets `❰…❱`, `❬…❭` or `<…>`, tried in this order, without the `#n` instance counter unless `keep_number` is true. For example, `Frame❬Body#3❭` gives `Body`. `bnf` uses it to name the frames it builds.

## Pseudocode

```text
if name contains ❰ and ❱: base ← text between them          # (1)
else if name contains ❬ and ❭: base ← text between them     # (1)
else if name contains < and >: base ← text between them     # (1)
else: raise ValueError(name)                                # (2)
if base contains # and not keep_number: base ← text before # # (3)
return base                                                 # (4)
```

## Steps

1. Look for the first matching pair of brackets, in the order `❰❱`, `❬❭`, `<>`, and take the text between the first opening and the first closing one.
2. If no pair is present, raise `ValueError` with the name.
3. Unless `keep_number` is true, cut the base at the first `#`, removing the instance counter.
4. Return the base. The module-level `_name_counter` and `_used_names` are not used.
