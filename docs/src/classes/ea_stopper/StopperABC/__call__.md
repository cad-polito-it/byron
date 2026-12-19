> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# StopperABC.__call__

Method of `StopperABC`, defined in `src/byron/classes/ea_stopper.py`.

## Overview

Makes a stopper callable: calling it is the same as calling its `stop` method with the same arguments. The EAs accept either a plain function or a stopper object as `stopper`.

## Pseudocode

```text
return self.stop(*args, **kwargs)  # (1)
```

## Steps

1. Forward all the arguments to `stop` and return its result.
