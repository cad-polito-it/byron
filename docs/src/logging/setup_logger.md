> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# setup_logger

Function, exported as `byron.setup_logger` and `byron.logging.setup_logger`, defined in `src/byron/logging.py`.

## Overview

Sets up the logging of Byron. The logger `'byron'` gets Byron's `RichHandler`, which writes on the console shared with the progress bars and renders Byron's markup, and stops propagating to the root logger. The root logger, the other loggers of the application and the Python warnings are never touched: until 19-Dec-2026 the warnings were captured (`logging.captureWarnings(True)`) on the logger `'py.warnings'`, with a handler of Byron, and now Python shows them as usual.

`import byron` calls it at the end of `src/byron/logging.py`, but only if `_logging_is_set_up` is false, i.e., if the application has not set up logging yet; otherwise Byron's messages propagate to the handlers of the application, at its levels. An application that has set up logging may still call it to use Byron's console. It is idempotent: a second call adds no handler, and keeps a level set in the meantime, for instance with `set_level`. It fixes `M18`: until 18-Dec-2026, the import called `logging.basicConfig()`, which set up the root logger of the application, and replaced the handlers of `'py.warnings'`. The test suite calls it in `pytest_configure` of `test/conftest.py`, since pytest gives handlers to the root logger once the tests are collected.

## Pseudocode

```text
if _handler not in handlers of 'byron': add _handler                         # (1)
'byron'.propagate ← False                                                    # (2)
if level of 'byron' is NOTSET: set it to _default_level()                    # (3)
```

## Steps

1. Add the handler of Byron's messages, unless it is already there; other handlers of `'byron'` are kept.
2. Stop the propagation, so that a handler of the root logger does not show each message twice.
3. Set the default level only if none was set, the level of the profile that `'auto'` picks: INFO in paranoia mode or in a notebook, WARNING with `-O` or under pytest (`_default_level`).
