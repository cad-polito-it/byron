> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Node.__repr__

Method of `Node`, defined in `src/byron/classes/node.py`.

## Overview

Represents a node id as `n` followed by its value, e.g. `n42`; this is how nodes appear in dumps, labels and logs.

## Pseudocode

```text
return 'n' + str(int(self))  # (1)
```

## Steps

1. Return `n` followed by the integer value.
