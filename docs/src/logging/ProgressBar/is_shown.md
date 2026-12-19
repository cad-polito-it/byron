> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ProgressBar.is_shown

Property of `ProgressBar`, defined in `src/byron/logging.py`.

## Overview

Checks whether the bar is shown, drawn in a terminal or logged in a notebook: false if its level was below the threshold of the logger when it started. Since 17-Dec-2026 it is a flag set by `start_progress`, since a bar shown in a notebook has no Rich task.

## Pseudocode

```text
return _shown  # (1)
```

## Steps

1. Return the flag.
