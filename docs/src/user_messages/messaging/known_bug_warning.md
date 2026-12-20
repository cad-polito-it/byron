# known_bug_warning

Function, defined in `src/byron/user_messages/messaging.py`.

## Overview

Warns that a feature has known bugs and should not be used, with a `ByronKnownBugWarning`, a subclass of `UserWarning` (exported as `byron.ByronKnownBugWarning`, so it can be filtered like `ByronFriendlyWarning`). The message is indented; the warning is attributed to the caller of the function that called it, or further up with `stacklevel_offset`, and Python shows it once per location. Unlike `syntax_warning_hint`, it is meant to be called directly, not inside an `assert`: it is shown with `-O` and under test too. It returns `True`. Nothing in Byron calls it since the old `as_lgp`, its only user, was deleted on 20-Dec-2026. Added on 20-Dec-2026.

## Pseudocode

```text
warnings.warn(_indent_msg(message), ByronKnownBugWarning, stacklevel = 3 + stacklevel_offset)  # (1)
return True                                                                  # (2)
```

## Steps

1. Emit the warning, with a stack level of 3 plus the offset, so that it points to the user's code rather than to Byron's.
2. Return `True`.
