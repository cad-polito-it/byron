> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Macro.is_name_valid

Static method of `Macro`, defined in `src/byron/classes/macro.py`.

## Overview

Tells whether a string can be used as the name of a macro parameter: it must start with a letter and contain only letters, digits and underscores (case-insensitive). Names starting with `_` are reserved for extra parameters.

## Pseudocode

```text
if name is not a str: return False                     # (1)
return name fully matches [a-z][a-z_0-9]* (ignore case) # (2)
```

## Steps

1. Return `False` for anything that is not a string.
2. Return whether the whole string matches `USER_PARAMETER`, i.e., `[a-z][a-z_0-9]*` ignoring case.
