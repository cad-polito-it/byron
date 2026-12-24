# current_profile

| 🖌️ |  |
| --- | --- |
| **Source** | [`profiles.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/profiles.py) |
| **Code time** | 19-Dec-2026 13:55:10 |
| **Commit** | [`9eeb930`](https://github.com/cad-polito-it/byron/commit/9eeb930437dd8fd236118c9178e47e8313e7c965) *feat(profiles): add profiles for notebook, debug and production* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the profile applied last, e.g., `production` or `debug (auto)` (with `(auto)` if `auto` picked it), or `None` before any profile is applied.

## Implementation

```python
def current_profile() -> str | None:
    if _state.name is None:
        return None
    return f"{_state.name} (auto)" if _state.auto else _state.name
```
