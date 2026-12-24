# _requested_profile

Function.

| | |
| --- | --- |
| Source | `profiles.py` |
| Code last changed | `dc9183f`, 2026-12-20, version 0.8a2.dev0 (feat(cli): add the byron command to list, show and export checkpoints) |
| Page written | 2026-12-24 |

## Overview

Returns the explicit profile being imported, if any: `from byron.debug import byron` imports the package first, and so applies `auto` before [`debug`](../logging/debug.md). The names of the modules being imported come from the frames of the import machinery ([`_modules_being_imported`](_modules_being_imported.md)). Returns `notebook`, `debug` or `production` if `byron.<profile>` is being imported, `None` otherwise. Used by [`apply_profile`](apply_profile.md).

## Implementation

```python
def _requested_profile() -> str | None:
    explicit = {f'byron.{name}': name for name in PROFILES}
    return next((explicit[m] for m in _modules_being_imported() if m in explicit), None)
```
