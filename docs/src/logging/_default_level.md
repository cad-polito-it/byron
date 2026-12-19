> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _default_level

Function, defined in `src/byron/logging.py`.

## Overview

Returns the level that `setup_logger` gives to the logger `'byron'` when it has none. Added on 18-Dec-2026, when the level moved from the import into `setup_logger`.

## Pseudocode

```text
if test_mode: return WARNING      # (1)
if notebook_mode: return INFO     # (2)
return DEBUG if __debug__ else INFO  # (3)
```

## Steps

1. Under pytest, only warnings and errors are shown.
2. In a notebook, INFO.
3. Otherwise DEBUG in paranoia mode, i.e., without `-O`, and INFO with it.
