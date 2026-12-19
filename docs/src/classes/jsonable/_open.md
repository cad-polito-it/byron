> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _open

Private function, defined in `src/byron/classes/jsonable.py`.

## Overview

Opens a UTF-8 text file for reading or writing, through gzip if it is compressed.

## Pseudocode

```text
if compressed: return gzip.open(filepath, mode + 't', encoding = 'utf-8')  # (1)
return open(filepath, mode, encoding = 'utf-8')                           # (2)
```

## Steps

1. For a compressed file, open it with `gzip` in text mode.
2. Otherwise open it as a plain text file.
