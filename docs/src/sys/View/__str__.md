> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# View.__str__

Method of `View`, defined in `src/byron/sys.py`.

## Overview

Shows only the keys of the view, comma-separated, between `⟦` and `⟧`.

## Pseudocode

```text
return '⟦' + join(keys, ', ') + '⟧'  # (1)
```

## Steps

1. Join the keys, which must be strings.
