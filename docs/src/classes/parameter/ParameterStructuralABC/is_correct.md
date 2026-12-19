> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterStructuralABC.is_correct

Method of `ParameterStructuralABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Tells whether the reference is acceptable: it must be fastened and have a target. The argument should be the value to check, but the method checks the current target in the graph instead, and only checks the type of the argument; a `TODO` marks it as incomplete. The reference factories add their own checks on top.

## Pseudocode

```text
if not self.is_fastened: return False   # (1)
if self.value is None: return False     # (2)
assert obj is an int                    # (3)
return True                             # (4)
```

## Steps

1. An unfastened parameter is not correct.
2. A parameter without a current target is not correct.
3. In paranoia mode, check that `obj` is an `int` (a node id); otherwise `ByronError` is raised.
4. Return `True`.
