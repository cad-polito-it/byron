> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# View.__repr__

Method of `View`, defined in `src/byron/sys.py`.

## Overview

Shows the content of the view, pretty-printed, between `⟦` and `⟧` instead of braces.

## Pseudocode

```text
return '⟦' + pformat(self._data)[1:−1] + '⟧'  # (1)
```

## Steps

1. Pretty-print the dictionary and replace its outer braces.
