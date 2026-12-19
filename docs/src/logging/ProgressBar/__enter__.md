> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ProgressBar.__enter__

Method of `ProgressBar`, defined in `src/byron/logging.py`.

## Overview

Lets the bar returned by `start_progress` be used in a `with` statement.

## Pseudocode

```text
return self  # (1)
```

## Steps

1. Return the bar.
