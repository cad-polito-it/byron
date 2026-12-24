# hesitant_log

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Logs `message % args` at `level`, unless it comes too soon: the message is dropped if another one was logged this way at the same level less than `lapse` seconds before. The time of the last message of each level is kept in `LOG_LAPSES`. It is also installed as `logger.hesitant_log` by `user_messages`. [`simple_ea`](../ea/simple_ea/simple_ea.md) uses it for the line of each generation.

## Pseudocode

```text
now ← time()                                                      # [1]
if now − LOG_LAPSES[level] ≥ lapse:                               # [2]
    log the message; LOG_LAPSES[level] ← now                      # [3]
```

## Implementation

```python
def hesitant_log(lapse: float, level: int, message: str, *args: object, **kwargs: Any) -> None:
    # NOTE[CC]: moved from user_messages/messaging.py, where it is still
    # installed as logger.hesitant_log (16-dec-2026)
    # [step 1]
    now = time.time()
    # [step 2]
    if now - LOG_LAPSES[level] >= lapse:
        # [step 3]
        kwargs.setdefault('stacklevel', 2)
        logger.log(level, message, *args, **kwargs)
        LOG_LAPSES[level] = now
```
