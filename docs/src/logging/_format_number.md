> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _format_number

Function, defined in `src/byron/logging.py`.

## Overview

Formats an amount of a progress bar: without decimals if it is an integer, with two otherwise.

## Pseudocode

```text
return '%.0f' if number is integer else '%.2f'  # (1)
```

## Steps

1. Format the number.
