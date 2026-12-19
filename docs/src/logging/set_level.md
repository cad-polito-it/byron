> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# set_level

Function, exported as `byron.logging.set_level`, defined in `src/byron/logging.py`.

## Overview

Sets the threshold of the logger `'byron'`: messages below it are dropped. Mimics `logging.Logger.setLevel`, and also takes the name of the level in any case, such as `'info'`. `setup_logger` sets the threshold only when the logger has none (see `_default_level`), so a level set with this function is kept.

## Pseudocode

```text
if level is a str: level ← upper(level)  # (1)
logger.setLevel(level)                    # (2)
```

## Steps

1. Turn a level name to upper case, as the standard `logging` expects it.
2. Set the level of the logger `'byron'`.
