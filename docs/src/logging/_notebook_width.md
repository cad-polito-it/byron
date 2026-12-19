> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _notebook_width

Function, defined in `src/byron/logging.py`.

## Overview

Returns the width of the console in a notebook: the variable `JUPYTER_COLUMNS`, or `COLUMNS`, or the width set by `set_notebook_width` (115 by default, as in Rich's own notebook output). The kernel of a notebook cannot read the width of the browser, so the environment is the only source. Added on 18-Dec-2026; the fallback became settable on 19-Dec-2026.

## Pseudocode

```text
return int(JUPYTER_COLUMNS or COLUMNS or notebook default width)  # (1)
```

## Steps

1. Read the variables of the environment at every call, the first one that is set and not empty wins; without them, the width set by `set_notebook_width`.
