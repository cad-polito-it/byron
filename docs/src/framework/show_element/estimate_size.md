> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# estimate_size

Function, defined in `src/byron/framework/show_element.py`, exported as `byron.f.estimate_size`.

## Overview

Prints the approximate memory used by an individual, given as it is or generated from an element of a grammar, with a binary prefix (KiB, MiB, …); the size is `Individual.size`. Before 18-Dec-2026 it never worked: for an individual it assigned to a misspelled variable and raised `UnboundLocalError`, and for an element `Individual.size` raised `AttributeError` (known bug L7).

## Pseudocode

```text
if element is an Individual: individual ← element                     # (1)
else: individual ← _generate_random_individual(element, seed)         # (1)
size ← individual.size                                                # (2)
i ← 0;  while size > 1024: i += 1;  size /= 1024                      # (3)
print '≈' + round(size) + prefix[i] + 'B'                             # (3)
```

## Steps

1. Take the individual, or generate one from the element, with seed 42 by default.
2. Read its size in bytes.
3. Divide by 1,024 until the value is at most 1,024, and print it rounded with the corresponding binary prefix. Nothing is returned.
