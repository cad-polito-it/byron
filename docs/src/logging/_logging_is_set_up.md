# _logging_is_set_up

Function, defined in `src/byron/logging.py`.

## Overview

Tells whether the application has set up logging before `import byron`, which then does not call `setup_logger`. Logging is set up if the root logger, the logger `'byron'` or the logger `'py.warnings'` has a handler, as after `logging.basicConfig()` or `logging.config.dictConfig(...)`. Added on 18-Dec-2026, for `M18`.

## Pseudocode

```text
return any of '', 'byron', 'py.warnings' has a handler  # (1)
```

## Steps

1. Look at the handlers of the root logger (named `''`), of `'byron'` and of `'py.warnings'`.
