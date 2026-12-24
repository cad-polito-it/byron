# current_profile

Function.

| | |
| --- | --- |
| Source | `profiles.py` |
| Code last changed | `9eeb930`, 2026-12-19, version 0.8a1.dev68 (feat(profiles): add profiles for notebook, debug and production) |
| Page written | 2026-12-24 |

## Overview

Returns the profile applied last, e.g., `production` or `debug (auto)` (with `(auto)` if `auto` picked it), or `None` before any profile is applied.

## Implementation

```python
def current_profile() -> str | None:
    if _state.name is None:
        return None
    return f"{_state.name} (auto)" if _state.auto else _state.name
```
