> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SElement._is_valid_debug

Private method of `SElement`, defined in `src/byron/classes/selement.py`.

## Overview

A debugging version of `is_valid`: it runs all the checks, even after a failure, and logs each failing one at DEBUG level. Nothing calls it: install it in place of `is_valid` by hand, while debugging a grammar.

## Pseudocode

```text
ok ← True                                      # (1)
for f in class.NODE_CHECKS:                    # (2)
    if not f(node_ref):                        # (2)
        log debug the node and the check       # (2)
        ok ← False                             # (2)
return ok                                      # (3)
```

## Steps

1. Assume the node is valid.
2. Run every check; for each failure, log the node and the check and remember the failure.
3. Return whether all the checks passed.
