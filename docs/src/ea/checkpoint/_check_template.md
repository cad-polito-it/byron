> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _check_template

Private function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Checks that the name of a checkpoint is a well-formed `str.format` template whose symbols are all in `CHECKPOINT_SYMBOLS`. It runs when a name is given, so that a mistake stops the run at once rather than at the first checkpoint.

## Pseudocode

```text
try: unknown ← [f ∈ _fields(template) | f ∉ CHECKPOINT_SYMBOLS]   # (1)
except ValueError: raise ByronError('Malformed name …')            # (1)
if unknown: raise ByronError('Unknown symbol …')                     # (2)
```

## Steps

1. Parse the template and collect the unknown symbols; a malformed template, e.g. a single brace, raises `ByronError` with the hint to double literal braces.
2. If any symbol is unknown, raise `ByronError` naming the first one and listing the known symbols.
