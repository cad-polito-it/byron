> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _indent_msg

Private function, defined in `src/byron/user_messages/messaging.py`.

## Overview

Formats a warning message for display: starts it on a new line and indents every line by two spaces.

## Pseudocode

```text
return '\n  ' + message with every '\n' replaced by '\n  '  # (1)
```

## Steps

1. Prefix a newline and two spaces, and indent each following line the same way.
