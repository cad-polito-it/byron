# _indent_msg

Private function, defined in `/src/byron/user_messages/messaging.py`.

## Overview

Formats a warning message for display: starts it on a new line and indents every line by two spaces.

## Pseudocode

```text
return '\n  ' + message with every '\n' replaced by '\n  '  # (1)
```

## Steps

1. Prefix a newline and two spaces, and indent each following line the same way.
