# _requested_profile

Function, defined in `src/byron/profiles.py`.

## Overview

Returns the explicit profile being imported, `'notebook'`, `'debug'` or `'production'`, or None. Python imports a package before its submodules, so `from byron.debug import byron` runs `src/byron/__init__.py`, which applies `'auto'`, before `debug`; `apply_profile('auto')` uses this function so that its warnings follow the profile applied in the end (`_paranoia_warning`, `_package_warnings`). The modules being imported come from `_modules_being_imported`; if the frames cannot be read, it returns None, as for a plain `import byron`. Added on 19-Dec-2026, as `_explicit_profile_requested`, which returned only whether there was one.

## Pseudocode

```text
explicit ← {'byron.' + p: p for p in PROFILES}                      # (1)
for m in _modules_being_imported():                                 # (2)
    if m ∈ explicit: return explicit[m]                             # (2)
return None                                                         # (3)
```

## Steps

1. Map the modules of the explicit profiles to their names.
2. Look for one of them among the modules being imported (`_modules_being_imported`), and return its profile.
3. Without one, or if the frames cannot be read, no explicit profile is being imported.
