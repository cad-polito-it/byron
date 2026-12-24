# _requested_profile

| 🖌️ |  |
| --- | --- |
| **Source** | [`profiles.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/profiles.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the explicit profile being imported, if any: `from byron.debug import byron` imports the package first, and so applies `auto` before [`debug`](../logging/debug.md). The names of the modules being imported come from the frames of the import machinery ([`_modules_being_imported`](_modules_being_imported.md)). Returns `notebook`, `debug` or `production` if `byron.<profile>` is being imported, `None` otherwise. Used by [`apply_profile`](apply_profile.md).

## Implementation

```python
def _requested_profile() -> str | None:
    explicit = {f'byron.{name}': name for name in PROFILES}
    return next((explicit[m] for m in _modules_being_imported() if m in explicit), None)
```
