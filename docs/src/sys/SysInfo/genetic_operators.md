> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SysInfo.genetic_operators

Property of `SysInfo`, defined in `src/byron/sys.py`.

## Overview

Shows all the genetic operators, built-in and registered, as a `View` by name. Before 17-Dec-2026 it read the globals of `byron.sys`, so it listed only the built-in operators (known bug H4).

## Pseudocode

```text
return View({o.__name__: o for o in get_operators()})                 # (1)
```

## Steps

1. Collect the operators listed by `get_operators`, by name, and return them as a sorted view.
