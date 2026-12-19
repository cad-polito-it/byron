> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# set_notebook_width

Function, exported as `byron.logging.set_notebook_width`, defined in `src/byron/logging.py`.

## Overview

Sets the width of the output in a notebook when the environment gives none: `_notebook_width` uses it after `JUPYTER_COLUMNS` and `COLUMNS`. The default is 115, as in Rich's own notebook output; the profile `'notebook'` sets it to 160 (see `byron.profiles`). It takes effect at the next output, and has no effect in a terminal. Added on 19-Dec-2026.

## Pseudocode

```text
assert columns ≥ 1                  # (1)
notebook default width ← columns    # (2)
```

## Steps

1. Check the width (paranoia check).
2. Store it for `_notebook_width`.
