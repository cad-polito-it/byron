> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# is_enabled_for

Function, exported as `byron.logging.is_enabled_for`, defined in `src/byron/logging.py`.

## Overview

Checks whether a message at `level` would be shown, as `logging.Logger.isEnabledFor`; use it to skip costly arguments.

## Pseudocode

```text
return logger.isEnabledFor(level)  # (1)
```

## Steps

1. Ask the logger `'byron'`.
