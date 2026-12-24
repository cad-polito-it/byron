# _paranoia_warning

| 🖌️ |  |
| --- | --- |
| **Source** | [`profiles.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/profiles.py) |
| **Code time** | 19-Dec-2026 13:55:10 |
| **Commit** | [`9eeb930`](https://github.com/cad-polito-it/byron/commit/9eeb930437dd8fd236118c9178e47e8313e7c965) *feat(profiles): add profiles for notebook, debug and production* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Warns once that the paranoia checks are on, when no profile was chosen. Called by [`apply_profile('auto')`](apply_profile.md). The warning ([`ByronPerformanceWarning`](../user_messages/messaging/ByronPerformanceWarning.md)) is shown only if the checks are on, the user is importing the package or `byron.auto` and not an explicit profile (`explicit` is false), and never under pytest or outside the main process. It points at the line of the import, and suggests `-O` outside notebooks.

## Pseudocode

```text
if already warned ∨ ¬paranoia_mode ∨ test_mode ∨ ¬main_process ∨ explicit: return    # [1]
warned ← True                                                                        # [2]
message ← the notebook text or the script text                                       # [3]
warn(message + the URL, ByronPerformanceWarning, skipping Byron's frames)            # [4]
```

## Implementation

```python
def _paranoia_warning(*, explicit: bool) -> None:
    # [step 1]
    # NOTE[CC]: the warning shown by 'import byron' until 19-dec-2026, now
    # skipped when the user imports an explicit profile (19-dec-2026)
    if (
        _state.paranoia_warned
        or not global_symbols.paranoia_mode
        or global_symbols.test_mode
        or not global_symbols.main_process
        or explicit
    ):
        return
    # [step 2]
    _state.paranoia_warned = True
    # [step 3]
    if global_symbols.notebook_mode:
        message = "Paranoia checks are enabled in this notebook: performances can be significantly impaired"
    else:
        message = "Paranoia checks are enabled: performances can be significantly impaired — consider using '-O'"
    # [step 4]
    warnings.warn(
        _indent_msg(message + f"\n[see {PARANOIA_URL} for details]"),
        ByronPerformanceWarning,
        skip_file_prefixes=_SKIPPED_FRAMES,
    )
```
