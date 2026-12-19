> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# hesitant_log

Function, defined in `src/byron/logging.py`, exported as `byron.logging.hesitant_log` and also installed as `logger.hesitant_log` by `src/byron/user_messages/messaging.py`.

## Overview

Logs a message only if at least `lapse` seconds passed since the last message logged this way at the same level; otherwise drops it. The EAs use it for the "end of generation" messages, to avoid flooding the log.

## Pseudocode

```text
now ← time()                                       # (1)
if now − LOG_LAPSES[level] ≥ lapse:                # (2)
    logger.log(level, message, *args, stacklevel=2) # (2)
    LOG_LAPSES[level] ← now                        # (2)
```

## Steps

1. Read the current time.
2. If enough time passed since the last such message at this level (tracked in the global `LOG_LAPSES`), log the message, naming the caller in the record, and record the time; otherwise drop it.
