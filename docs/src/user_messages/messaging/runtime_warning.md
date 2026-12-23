# runtime_warning

> **OUTDATED:** the code changed after this note was written. Run `/describe-function runtime_warning` to update it.

Function, defined in `src/byron/user_messages/messaging.py`.

## Overview

Emits a `RuntimeWarning` through the `warnings` module, about a problem at run time, e.g., a checkpoint that could not be saved. The message is indented; the warning is attributed to the caller of the function that called it, or further up with `stacklevel_offset`. It returns `True`, so it can be used inside `assert`.

## Pseudocode

```text
warnings.warn(_indent_msg(message), RuntimeWarning, stacklevel = 3 + stacklevel_offset)  # (1)
return True                                                                  # (2)
```

## Steps

1. Emit the warning, with a stack level of 3 plus the offset, so that it points to the user's code rather than to Byron's.
2. Return `True`.
