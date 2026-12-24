# auto_profile

Function.

| | |
| --- | --- |
| Source | `profiles.py` |
| Code last changed | `9eeb930`, 2026-12-19, version 0.8a1.dev68 (feat(profiles): add profiles for notebook, debug and production) |
| Page written | 2026-12-24 |

## Overview

Returns the profile that `auto` picks for the interpreter: `notebook` in a notebook, `production` with `-O` or `-OO` (no paranoia mode), [`debug`](../logging/debug.md) otherwise. Used by [`apply_profile`](apply_profile.md).

## Pseudocode

```text
if notebook_mode: return 'notebook'                                  # [1]
return 'debug' if paranoia_mode else 'production'                    # [2]
```

## Implementation

```python
def auto_profile() -> str:
    # [step 1]
    if global_symbols.notebook_mode:
        return 'notebook'
    # [step 2]
    # asserts enabled means paranoia mode
    return 'debug' if global_symbols.paranoia_mode else 'production'
```
