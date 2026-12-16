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
