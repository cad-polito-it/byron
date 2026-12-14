# syntax_warning_hint

Function, defined in `/src/byron/user_messages/messaging.py`.

## Overview

Emits a friendly suggestion (`ByronFriendlyWarning`) about a likely mistake in the grammar, such as a half-open range of one value, followed by a note explaining when such hints are shown. Hints are shown only if the Byron logger is at INFO level or below and not under test; the note says DEBUG, which is wrong (PROBLEMS.md L29). Each hint is shown once per location. It returns `True`, so it can be used inside `assert`, i.e., only in paranoia mode.

## Pseudocode

```text
if logger.level ≤ INFO and not test_mode:                                       # (1)
    warnings.warn(_indent_msg(message), ByronFriendlyWarning, stacklevel = 3 + offset)  # (2)
    if not notebook_mode: warnings.warn(note about friendly suggestions, ByronFriendlyWarning)  # (3)
return True                                                                     # (4)
```

## Steps

1. Do nothing unless the logger shows INFO messages and the code is not running under a test.
2. Emit the hint, attributed to the user's code.
3. Outside a notebook, add a note that suggestions are shown only without optimization and at DEBUG level.
4. Return `True`.
