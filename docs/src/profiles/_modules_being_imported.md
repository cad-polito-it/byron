# _modules_being_imported

Function, defined in `src/byron/profiles.py`.

## Overview

Returns the names of the modules being imported, innermost first, e.g. `['byron', 'byron.debug']` during `from byron.debug import byron`. It walks the frames on the stack: those of the import machinery (from files named `<frozen importlib…>`) hold, in their local `name`, the name of the module being imported. This is an implementation detail of CPython: if the frames cannot be read, the list is empty. Used by `_requested_profile`, and by `apply_profile` to skip the paranoia warning while the command line (`byron.cli`) is imported. Split from `_requested_profile` on 20-Dec-2026.

## Pseudocode

```text
modules ← []                                                     # (1)
for frame on the stack, innermost first:                         # (2)
    if frame is of the import machinery and frame.name is a str: # (2)
        modules += frame.name                                    # (2)
return modules                                                   # (3)
```

## Steps

1. Start with no module.
2. Collect the local `name` of each frame of the import machinery; stop quietly if the frames cannot be read.
3. Return the names.
