> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _requested_profile

Function, defined in `src/byron/profiles.py`.

## Overview

Returns the explicit profile being imported, `'notebook'`, `'debug'` or `'production'`, or None. Python imports a package before its submodules, so `from byron.debug import byron` runs `src/byron/__init__.py`, which applies `'auto'`, before `debug`; `apply_profile('auto')` uses this function so that its warnings follow the profile applied in the end (`_paranoia_warning`, `_package_warnings`). It walks the frames on the stack: those of the import machinery (from files named `<frozen importlib…>`) hold, in their local `name`, the name of the module being imported. This is an implementation detail of CPython: if the frames cannot be read, it returns None, as for a plain `import byron`. Added on 19-Dec-2026, as `_explicit_profile_requested`, which returned only whether there was one.

## Pseudocode

```text
explicit ← {'byron.' + p: p for p in PROFILES}                      # (1)
for frame on the stack, innermost first:                            # (2)
    if frame is of the import machinery and frame.name ∈ explicit:  # (2)
        return explicit[frame.name]                                 # (2)
return None                                                         # (3)
```

## Steps

1. Map the modules of the explicit profiles to their names.
2. Look for an import of one of them among the frames of the import machinery, and return its profile.
3. Without one, or if the frames cannot be read, no explicit profile is being imported.
