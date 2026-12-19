> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _check_assert

Private function, defined in `src/byron/global_symbols.py`.

## Overview

Detects paranoia mode: it sets the global `paranoia_mode` to `True`, and is called inside an `assert` at import time, so it runs only when assertions are enabled, i.e., when Python is not run with `-O`.

## Pseudocode

```text
global paranoia_mode ← True  # (1)
return None                  # (2)
```

## Steps

1. Set the global flag. The module first sets it to `False`, then runs `assert _check_assert() or True`.
2. Return `None`; the `or True` keeps the assertion from failing.
