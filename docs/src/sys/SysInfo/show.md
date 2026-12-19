> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SysInfo.show

Method of `SysInfo`, defined in `src/byron/sys.py`.

## Overview

Prints some information about a Byron object: for a genetic operator, its name and statistics; for anything else, its Python type. The object may be given by the name of a genetic operator or of a registered fitness function. Before 17-Dec-2026 names were looked up among the globals of `byron.sys` (known bug H4).

## Pseudocode

```text
if object is a str:                                                  # (1)
    K ← {o.__name__: o for o in get_operators() + registered fitness functions}  # (1)
    if object ∉ K: raise KeyError                                    # (1)
    object ← K[object]                                               # (1)
if object has _byron_ and object.type = GENETIC_OPERATOR:            # (2)
    print 'Genetic operator: ' + object;  print stats                # (2)
else: print 'Python object: ' + type(object)                         # (3)
```

## Steps

1. Resolve a name among the genetic operators and the registered fitness functions; an unknown name raises `KeyError`.
2. For a genetic operator, print it and its statistics.
3. Otherwise print its type. Nothing is returned.
