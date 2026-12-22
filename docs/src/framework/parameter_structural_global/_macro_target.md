# _macro_target

Private function, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Returns the macro class that a global reference targets, or `None` if the target is a frame, or a name not defined yet. A class is returned if it is a macro. Macros are not listed in `SE_DIRECTORY`, so a name is a macro only if a macro bunch of the directory holds a macro with that name in its pool. Used by `global_reference` and by the `mutate` of its class, to choose where a new target is created.

## Pseudocode

```text
if target is a str:                                                            # (1)
    return the first m in the pools of the MacroBunch of SE_DIRECTORY with m = target, else None  # (1)
return target if target is a class and a subclass of Macro, else None          # (2)
```

## Steps

1. For a name, scan the pools of the macro bunches in `SE_DIRECTORY` and return the first macro equal to the name (a class equals its id, see `SElementMeta`). A frame, or a name not defined yet, gives `None`.
2. Otherwise return the target if it is a macro class. Anything that is not a class, such as a test double, gives `None`.
