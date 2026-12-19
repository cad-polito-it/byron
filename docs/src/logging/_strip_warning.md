> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _strip_warning

Function, defined in `src/byron/logging.py`, installed as a filter of the handler of the logger `'py.warnings'`.

## Overview

Removes the white space around a Python warning before Rich shows it. `logging.captureWarnings(True)`, called by `setup_logger`, logs each warning on `'py.warnings'` as the text of `warnings.formatwarning`, which ends with a newline; Byron's own warnings also start with one. Rich would show both as empty lines. The handler of `'py.warnings'` is a `RichHandler` on the console shared with the messages and the progress bars, without markup, since a warning may hold brackets. Added on 17-Dec-2026.

## Pseudocode

```text
record.msg = the message of record, with its arguments, stripped   # (1)
record.args = ()                                                    # (2)
return True                                                         # (3)
```

## Steps

1. Format the message with its arguments (`captureWarnings` logs `'%s'` with the formatted warning) and remove the leading and trailing white space; the indentation inside the message is kept.
2. Clear the arguments, since the message is already formatted.
3. Keep the record.
