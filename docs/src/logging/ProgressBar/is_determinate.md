> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ProgressBar.is_determinate

Property of `ProgressBar`, defined in `src/byron/logging.py`.

## Overview

Checks whether the bar can show a percentage: true if the total is usable (neither None nor 0) and not below the amount completed.

## Pseudocode

```text
return bool(total) and completed ≤ total  # (1)
```

## Steps

1. Check the total.
