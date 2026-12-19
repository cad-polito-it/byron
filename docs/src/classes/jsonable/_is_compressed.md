> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _is_compressed

Private function, defined in `src/byron/classes/jsonable.py`.

## Overview

Tells whether a file is compressed with gzip, from its name: whether it ends with `.gz`.

## Pseudocode

```text
return filepath.name ends with '.gz'  # (1)
```

## Steps

1. Check the suffix of the file name only; the content is not inspected.
