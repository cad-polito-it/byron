# hesitant_log

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 27-Dec-2026 11:55:00 |

## Overview

Logs `message % args` at `level`, unless it comes too soon: the message is dropped if another one was logged this way on the same clock less than `lapse` seconds before; with `lapse=0` it is always logged. The clock is the argument `clock` or, without it, the level. The time of the last message of each clock is kept in `LOG_LAPSES`. It is also installed as `logger.hesitant_log` by `user_messages`. [`simple_ea`](../ea/simple_ea/simple_ea.md) uses it for the line of each generation, and [`_log_progress`](_log_progress.md) for the progress bars in a notebook, each bar on its own clock.

## Pseudocode

```text
key ← clock, or level; now ← monotonic time                       # [1]
if key is new ∨ now − LOG_LAPSES[key] ≥ lapse:                    # [2]
    log the message; LOG_LAPSES[key] ← now                        # [3]
```

## Implementation

```python
def hesitant_log(
    lapse: float, level: int, message: str, *args: object, clock: Hashable | None = None, **kwargs: Any
) -> None:
    # NOTE[GX]: moved from user_messages/messaging.py, where it is still
    # installed as logger.hesitant_log (16-dec-2026)
    # NOTE[GX]: `clock` keeps apart messages of the same level; the time is
    # monotonic, so that no change of the system clock holds them back
    # (27-dec-2026)
    # [step 1]
    key = level if clock is None else clock
    now = time.monotonic()
    # [step 2]
    if key not in LOG_LAPSES or now - LOG_LAPSES[key] >= lapse:
        # [step 3]
        kwargs.setdefault('stacklevel', 2)
        logger.log(level, message, *args, **kwargs)
        LOG_LAPSES[key] = now
```
