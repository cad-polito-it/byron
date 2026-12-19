# _logging_is_set_up

Function, defined in `src/byron/logging.py`.

## Overview

Tells whether the application has set up logging before `import byron`, which then does not call `setup_logger`. Logging is set up if the root logger or the logger `'byron'` has a handler, as after `logging.basicConfig()` or `logging.config.dictConfig(...)`. Added on 18-Dec-2026, for `M18`; until 19-Dec-2026 it also looked at `'py.warnings'`, when Byron routed the Python warnings there.

## Pseudocode

```text
return any of '', 'byron' has a handler  # (1)
```

## Steps

1. Look at the handlers of the root logger (named `''`) and of `'byron'`.
