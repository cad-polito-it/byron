> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SysInfo.fitness_functions

Property of `SysInfo`, defined in `src/byron/sys.py`.

## Overview

Shows all the fitness functions registered by `@fitness_function`, as a `View` by name. Before 17-Dec-2026 it read the globals of `byron.sys`, where no fitness function is defined, so it was always empty (known bug H4).

## Pseudocode

```text
return View({f.__name__: f for f in values(registry.FITNESS_FUNCTIONS)})  # (1)
```

## Steps

1. Collect the registered fitness functions, by name, and return them as a sorted view.
