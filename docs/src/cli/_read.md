# _read

Function, defined in `src/byron/cli.py`.

## Overview

Returns the data of a checkpoint, or None if the file is not one: its name must end with `.json` or `.json.gz`, it must be readable as JSON (`Jsonable.load_status`, which decompresses `.gz`), and its `format` must be `POPULATION_FORMAT`. Used by `list_checkpoints` to skip other files, and by `_load`.

## Pseudocode

```text
if name does not end with .json/.json.gz or not a file: return None   # (1)
try: data ← Jsonable.load_status(path)                                # (2)
except OSError, ValueError, EOFError: return None                     # (2)
return data if data is a dict with format POPULATION_FORMAT else None # (3)
```

## Steps

1. Skip files that cannot be checkpoints by their name, and directories.
2. Read the file as JSON; a file that cannot be read or parsed is not a checkpoint.
3. Accept only the data of a serialized population.
