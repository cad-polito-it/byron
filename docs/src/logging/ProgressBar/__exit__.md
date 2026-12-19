> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ProgressBar.__exit__

Method of `ProgressBar`, defined in `src/byron/logging.py`.

## Overview

Stops the bar when the `with` block ends, normally or with an exception, together with the bars nested in it that are still running.

## Pseudocode

```text
stop_progress(self)  # (1)
```

## Steps

1. Stop the bar and the bars nested in it; the exception, if any, propagates.
