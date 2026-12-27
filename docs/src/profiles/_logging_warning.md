# _logging_warning

| 🖌️ |  |
| --- | --- |
| **Source** | [`profiles.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/profiles.py) |
| **Code time** | 27-Dec-2026 |
| **Commit** | *not committed yet* |
| **Doc time** | 27-Dec-2026 13:40:00 |

## Overview

Warns once that the application had set up logging before the import of Byron, so that Byron's messages go to its handlers. Called by [`setup_logger(force=False)`](../logging/setup_logger.md) inside an `assert`, as for any friendly warning, hence never with `-O`, and only after a [bare `import byron`](../__init__/_is_bare_import.md). The warning ([`ByronFriendlyWarning`](../user_messages/messaging/ByronFriendlyWarning.md)) is shown only if `import byron` [found logging set up](../logging/_logging_is_set_up.md) and so did not take control of it, leaving the flag `_rich_is_active` False, and never in production, under pytest or outside the main process. It points at the line of the import, and suggests [`byron.setup_logger()`](../logging/setup_logger.md).

## Pseudocode

```text
if already warned ∨ rich_is_active ∨ profile = 'production' ∨ test_mode ∨ ¬main_process: return True   # [1]
warned ← True                                                                                                     # [2]
warn(message, ByronFriendlyWarning, skipping Byron's frames); return True                                         # [3]
```

## Implementation

```python
def _logging_warning(profile: str) -> bool:
    # [step 1]
    # NOTE[GX]: new (27-dec-2026)
    if (
        _state.logging_warned
        or byron_logging._rich_is_active
        or profile == 'production'
        or global_symbols.test_mode
        or not global_symbols.main_process
    ):
        return True
    # [step 2]
    _state.logging_warned = True
    # [step 3]
    message = (
        "Logging is already set up: Byron's messages go to the handlers of the application"
        + " — call 'byron.setup_logger()' to use Byron's console"
    )
    warnings.warn(_indent_msg(message), ByronFriendlyWarning, skip_file_prefixes=_SKIPPED_FRAMES)
    return True
```
