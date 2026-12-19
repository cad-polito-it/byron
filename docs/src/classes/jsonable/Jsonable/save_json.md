> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Jsonable.save_json

Method of `Jsonable`, defined in `src/byron/classes/jsonable.py`.

## Overview

Saves the object to a file, by marshaling it with `to_json` and writing the data with `save_status` (JSON, compressed if the name ends with `.gz`). The file defaults to `DEFAULT_FILENAME`, `byron-status.json`.

## Pseudocode

```text
filepath ← filepath or self.DEFAULT_FILENAME                                 # (1)
try: data ← self.to_json()                                                   # (2)
on NotImplementedError p: raise NotImplementedError("Can't save … to …: " + p)  # (2)
self.save_status(filepath, data)                                             # (3)
```

## Steps

1. Default the file name.
2. Marshal the object; if it, or an object it holds, does not define `to_json`, re-raise the error with the class and the file name. A `SerializationError` propagates unchanged.
3. Write the data.
