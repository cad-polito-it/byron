# _show_warning

Function, defined in `src/byron/logging.py`, installed as `warnings.showwarning` when the module is imported.

## Overview

Logs a Python warning on the logger `'py.warnings'`, whose handler is the Rich handler of Byron, instead of printing it on the standard error: warnings then share the console of the messages and of the progress bars, and scroll above the bars. The filters of `warnings` still decide which warnings are shown (e.g., Byron's `'once'` filters), since they run before `showwarning`, and `warnings.catch_warnings` still records them, since it replaces `showwarning` while it is active. Added on 17-Dec-2026.

## Pseudocode

```text
if file is not None: Python's original showwarning(...);  return          # (1)
log WARNING on 'py.warnings': '<category>: <message> ┈ <file name>:<line>', markup off  # (2)
```

## Steps

1. A warning written to an explicit file is left to the original function.
2. Otherwise, log it at WARNING level, on one record: the name of the category, the message without the leading and trailing white space (Byron's messages start with a newline), and the name of the file and the line that raised it. Rich markup is turned off for the record, since a message may hold brackets. The level of `'py.warnings'` does not depend on `byron.logging.set_level`.
