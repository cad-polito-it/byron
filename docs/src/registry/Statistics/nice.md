> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Statistics.nice

Static method of `Statistics`, defined in `src/byron/registry.py`.

## Overview

Formats a count with its noun in the right number: `no calls`, `1 call`, `1,234 calls`.

## Pseudocode

```text
if number = 0: return 'no ' + tag + 's'      # (1)
if number = 1: return '1 ' + tag             # (1)
return number with separators + ' ' + tag + 's'  # (1)
```

## Steps

1. Return the phrase for zero, one, or many, with thousands separators. The plural is always formed by appending `s`.
