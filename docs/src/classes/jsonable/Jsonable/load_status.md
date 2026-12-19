> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Jsonable.load_status

Class method of `Jsonable`, defined in `src/byron/classes/jsonable.py`.

## Overview

Reads the data written by `save_status`, decompressing it if the name ends with `.gz`.

## Pseudocode

```text
filepath ← Path(filepath)                                                 # (1)
with _open(filepath, 'r', compressed = name ends with .gz) as f:          # (2)
    return json.load(f)                                                   # (2)
```

## Steps

1. Convert the name to a `Path`.
2. Open the file, through gzip if needed, and return the decoded JSON data.
