> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Jsonable.save_status

Class method of `Jsonable`, defined in `src/byron/classes/jsonable.py`.

## Overview

Writes JSON-able data to a JSON file, gzip-compressed if the name ends with `.gz`, creating the parent directories. The data is written to a temporary file first and renamed only when complete, so a failure never leaves a truncated file nor replaces a good one. It is the only function, with `load_status`, that knows the file format: override both to change it.

## Pseudocode

```text
filepath ← Path(filepath);  create its parent directories              # (1)
tmp ← filepath with '.tmp' appended to its name                        # (2)
try:
    with _open(tmp, 'w', compressed = name ends with .gz) as f:        # (3)
        json.dump(data, f, ensure_ascii = False, indent = 1)           # (3)
    os.replace(tmp, filepath)                                          # (4)
finally: delete tmp if it still exists                                 # (5)
```

## Steps

1. Create the parent directories, if needed.
2. Choose a temporary name next to the file.
3. Write the data as indented JSON, keeping non-ASCII characters, through gzip if the final name ends with `.gz`.
4. Atomically replace the file with the temporary one.
5. Remove the temporary file if anything failed.
