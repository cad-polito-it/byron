> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Randy.from_json

Method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Restores the state saved by `to_json`, converting the JSON arrays back into the tuple `random.Random` expects. Invalid data raises `SerializationError`.

## Pseudocode

```text
try:
    (version, internal, gauss) ← data.generator                         # (1)
    self.state ← ((version, tuple(internal), gauss), data.calls)        # (2)
on KeyError, TypeError or ValueError p: raise SerializationError(p)     # (3)
```

## Steps

1. Unpack the three parts of the generator state.
2. Rebuild the tuple and assign it, with the counter, through the `state` setter.
3. Turn missing keys or malformed data into `SerializationError`.
