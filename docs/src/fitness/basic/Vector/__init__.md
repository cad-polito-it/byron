> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Vector.__init__

Method of `Vector`, defined in `src/byron/fitness/basic.py`.

## Overview

Creates a fitness made of several fitness values, compared lexicographically: the first element decides, then the second, and so on. The elements must already be fitness objects; `Lexicographic` converts plain numbers.

## Pseudocode

```text
self._values ← tuple(values)  # (1)
```

## Steps

1. Store the elements as a tuple; they are not checked.
