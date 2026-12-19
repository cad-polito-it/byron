> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Jsonable.load_json

Method of `Jsonable`, defined in `src/byron/classes/jsonable.py`.

## Overview

Restores the state saved by `save_json` into this object: reads the data with `load_status` and unmarshals it with `from_json`.

## Pseudocode

```text
filepath ← filepath or self.DEFAULT_FILENAME                                 # (1)
data ← self.load_status(filepath)                                            # (2)
try: self.from_json(data)                                                    # (3)
on NotImplementedError p: raise NotImplementedError("Can't load … from …: " + p)  # (3)
```

## Steps

1. Default the file name.
2. Read the data; a missing file raises `FileNotFoundError`, an invalid one a JSON decoding error.
3. Unmarshal it into the object, adding the class and the file name to a `NotImplementedError`.
