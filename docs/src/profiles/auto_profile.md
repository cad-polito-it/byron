# auto_profile

| 🖌️ |  |
| --- | --- |
| **Source** | [`profiles.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/profiles.py) |
| **Code time** | 19-Dec-2026 13:55:10 |
| **Commit** | [`9eeb930`](https://github.com/cad-polito-it/byron/commit/9eeb930437dd8fd236118c9178e47e8313e7c965) *feat(profiles): add profiles for notebook, debug and production* |
| **Doc time** | 24-Dec-2026 10:08:27 |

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
