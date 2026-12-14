# hesitant_log

Function, defined in `/src/byron/user_messages/messaging.py`, installed as `logger.hesitant_log`.

## Overview

Logs a message only if at least `lapse` seconds passed since the last message logged this way at the same level; otherwise drops it. The EAs use it for the "end of generation" messages, to avoid flooding the log.

## Pseudocode

```text
now ← time()                                       # (1)
if now − LOG_LAPSES[level] ≥ lapse:                # (2)
    logger.log(level, *args, **kwargs)             # (2)
    LOG_LAPSES[level] ← now                        # (2)
```

## Steps

1. Read the current time.
2. If enough time passed since the last such message at this level (tracked in the global `LOG_LAPSES`), log the message and record the time; otherwise drop it.
