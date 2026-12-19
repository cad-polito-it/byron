> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _label

Private function, defined in `src/byron/framework/signature.py`.

## Overview

Returns a short, readable name for an element description, used in the lines of `GrammarSignature.diff`: the text of a macro, the type and range of a numeric parameter, or the kind of any other element.

## Pseudocode

```text
if kind = 'macro': return 'macro ' + repr(text)                       # (1)
if kind = 'numeric': return type + ' [' + min + ', ' + max + ')'      # (2)
return kind with '_' replaced by ' '                                  # (3)
```

## Steps

1. Name a macro by its text.
2. Name a numeric parameter by its type and range.
3. Name anything else by its kind, e.g. `macro bunch` or `global reference`.
