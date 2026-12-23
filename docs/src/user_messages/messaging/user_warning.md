# user_warning

> **OUTDATED:** the code changed after this note was written. Run `/describe-function user_warning` to update it.

Function, defined in `src/byron/user_messages/messaging.py`.

## Overview

Emits a `UserWarning` through the `warnings` module, about a problem the user should know about, e.g., individuals dropped when loading a checkpoint. The message is indented; the warning is attributed to the caller of the function that called it, or further up with `stacklevel_offset`. It returns `True`, so it can be used inside `assert`.

## Pseudocode

```text
warnings.warn(_indent_msg(message), UserWarning, stacklevel = 3 + stacklevel_offset)  # (1)
return True                                                                  # (2)
```

## Steps

1. Emit the warning, with a stack level of 3 plus the offset, so that it points to the user's code rather than to Byron's.
2. Return `True`.
