# _set_own_level

Function, defined in `src/byron/logging.py`.

## Overview

Sets the level of the logger `'byron'`, unless the application set it. The module variable `_own_level` holds the level that Byron set last: `setup_logger` records it when it gives `'byron'` its default level, and this function when it changes it. The level belongs to Byron only while it is still that one: if the application set the level of `'byron'` before the import, `setup_logger` keeps it and records nothing; if the application set up logging before the import, `setup_logger` is not called; if it changed the level after the import, the level differs from `_own_level`. In all these cases the level is kept. `apply_profile` calls it with the level of an explicit profile. Added on 19-Dec-2026.

## Pseudocode

```text
if _own_level is None or level of 'byron' ≠ _own_level: return  # (1)
_own_level ← level;  set the level of 'byron' to level            # (2)
```

## Steps

1. Leave the level alone if Byron never set it, or if someone changed it since.
2. Set the new level, and remember it as Byron's.
