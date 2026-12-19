> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Randy.to_json

Method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Returns the state of the generator as JSON-able data, for checkpoints: the state of `random.Random` (a version, a tuple of integers and a Gaussian cache) and the number of calls.

## Pseudocode

```text
(g, calls) ← self.state                 # (1)
return {generator: g, calls: calls}     # (2)
```

## Steps

1. Read the state.
2. Return it; the tuples become JSON arrays when saved.
