> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Byron.__getattr__

Method of `Byron`, defined in `src/byron/classes/byron.py`.

## Overview

Makes `Byron` a lazy, read-only view on information about the system: each supported attribute is computed when read. Unknown attributes do not raise `AttributeError` but return a placeholder string, so `hasattr()` is always true and `copy.deepcopy` fails (known bug L8). The `Info` macro uses it through `{_byron.…}` placeholders.

## Pseudocode

```text
try:
    if item ∈ {byron, version}: return __version__ + ' "' + __codename__ + '"'   # (1)
    if item ∈ {nx, networkx}: return networkx version                          # (1)
    if item = python: return sys.version                                       # (1)
    if item ∈ {system, os}: return platform.version()                          # (1)
    if item = machine:                                                         # (2)
        d ← machine (processor)                                                # (2)
        if psutil: d += physical/logical cores and RAM in MiB                  # (2)
        return d                                                               # (2)
    raise SyntaxError                                                          # (3)
on any exception: return '{_byron.' + item + '}'                               # (3)
```

## Steps

1. Python calls the method only for attributes not found normally. Return the version string for `byron` and `version`, the NetworkX version for `nx` and `networkx`, the full Python version for `python`, and the OS version for `system` and `os`.
2. For `machine`, return the machine type and processor; if `psutil` is installed, append the number of physical and logical cores and the total RAM in MiB.
3. For any other name, and if any of the computations fails, return the literal placeholder `{_byron.<item>}`. Special names such as `__deepcopy__` are answered too, with a string.
