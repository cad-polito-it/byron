> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# auto_profile

Function, defined in `src/byron/profiles.py`.

## Overview

Returns the profile that `'auto'` picks for the interpreter: `'notebook'` in a notebook, `'production'` with `-O` or `-OO`, `'debug'` otherwise. A plain `import byron` applies it (see [profiles](https://cad-polito-it.github.io/byron/profiles)). It reads the flags from `global_symbols` at each call. Added on 19-Dec-2026.

## Pseudocode

```text
if notebook_mode: return 'notebook'                     # (1)
return 'debug' if paranoia_mode else 'production'       # (2)
```

## Steps

1. In a notebook, the profile is `'notebook'`, whether or not the paranoia checks are on.
2. Otherwise the profile follows the interpreter: `'debug'` when the asserts are on, `'production'` with `-O` or `-OO`.
