> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# user_warning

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
