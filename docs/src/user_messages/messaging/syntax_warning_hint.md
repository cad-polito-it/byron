# syntax_warning_hint

| 🖌️ |  |
| --- | --- |
| **Source** | [`user_messages/messaging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/user_messages/messaging.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Shows a friendly suggestion about a likely mistake in the grammar. Suggestions are [`ByronFriendlyWarning`](ByronFriendlyWarning.md)s, shown once per location and never under test; they are meant to be called inside an `assert`, so they are never shown with `-O`. The first one is followed by a note on how to silence them with a warnings filter (not in notebooks). Always returns `True`, for the `assert`.

## Pseudocode

```text
if ¬test_mode:                                                             # [1]
    warn(message, ByronFriendlyWarning)                                    # [2]
    if ¬notebook_mode: warn how to silence the suggestions                 # [3]
return True                                                                # [4]
```

## Implementation

```python
def syntax_warning_hint(message: str, stacklevel_offset: int = 0) -> bool:
    # [step 1]
    # NOTE[GX]: shown whatever the level of the logger, silenced with a warnings
    # filter; the note says how (15-dec-2026)
    if not test_mode:
        # [step 2]
        warnings.warn(f"{_indent_msg(message)}", ByronFriendlyWarning, stacklevel=BASE_STACKLEVEL + stacklevel_offset)
        # [step 3]
        # shown once, because of the "once" filter
        silence_hint = (
            "\n  To silence the friendly suggestions:"
            + " warnings.filterwarnings('ignore', category=byron.ByronFriendlyWarning)"
        )
        if not notebook_mode:
            warnings.warn(silence_hint, ByronFriendlyWarning)
    # [step 4]
    return True
```
