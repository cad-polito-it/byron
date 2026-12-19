> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _without_header

Function, defined in `src/byron/classes/evaluator.py`.

## Overview

Returns a dump without its first line, if that line is the header written by `MacroZero`; otherwise, returns the dump as it is. The header is recognized by the module constant `_HEADER`, a regular expression of the line `MacroZero` writes, whatever the comment token, the version and the date. Used by `EvaluatorABC.strip_phenotypes` and `EvaluatorABC.tokenize`, which can then take a dump with or without the header.

## Pseudocode

```text
first, rest ← raw_dump split at the first '\n'      # (1)
return rest if _HEADER matches the whole first      # (2)
       else raw_dump                                # (2)
```

## Steps

1. Split the first line from the rest of the dump.
2. If the whole first line matches the header, return the rest; otherwise, return the dump unchanged.
