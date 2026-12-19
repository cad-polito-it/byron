> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Macro.__init__

Method of `Macro`, defined in `src/byron/classes/macro.py`.

## Overview

Initializes a macro instance, i.e., the syntactic element stored in a `MACRO` node of the genome. Macro classes are created by the `macro` factory, which sets `TEXT`, `PARAMETERS` and `EXTRA_PARAMETERS`; the parameter values live in the node, not in the instance.

## Pseudocode

```text
super().__init__()  # (1)
```

## Steps

1. Call the initializer of the parent classes; there is no state of its own.
