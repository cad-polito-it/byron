# _load

Function, defined in `src/byron/cli.py`.

## Overview

Returns the file and the data of the checkpoint given on the command line, after `_resolve`; fails if the file does not exist or is not a checkpoint (`_read`). Used by `show` and `export`.

## Pseudocode

```text
path ← _resolve(checkpoint)                          # (1)
if path does not exist: _fail("No such file")        # (2)
data ← _read(path)                                   # (3)
if data is None: _fail("Not a Byron checkpoint")     # (3)
return path, data                                    # (4)
```

## Steps

1. Find the file.
2. Fail if it does not exist.
3. Read it, and fail if it is not a checkpoint.
4. Return the file and its data.
