# _log_progress

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `1539e1b`, 2026-12-17, version 0.8a1.dev68 (feat(logging): log progress in notebooks, full-width bars in terminals) |
| Page written | 2026-12-24 |

## Overview

Logs the state of a bar, which is not drawn in a notebook: the description, the event (such as `started` or `ended`, none for an update), the amount completed, with the total and the percentage if the bar is determinate, and the time elapsed. The markup of the description is not interpreted, since it may hold `[brackets]`. It records the time and the amount logged, so that [`progress`](progress.md) logs again after 10% of the total or 60 seconds.

## Pseudocode

```text
now ← monotonic time; state ← completed                              # [1]
if the bar is determinate: state += "/total (percentage)"            # [2]
log "description: event state ┈ elapsed" at the level of the bar      # [3]
logged_time, logged_completed ← now, completed                       # [4]
```

## Implementation

```python
def _log_progress(bar: ProgressBar, event: str = '') -> None:
    # [step 1]
    now = time.monotonic()
    state = _format_number(bar.completed)
    # [step 2]
    if bar.is_determinate:
        assert bar.total, f"{PARANOIA_SYSTEM_ERROR}: a determinate bar has no total"
        state += f"/{_format_number(bar.total)} ({bar.completed / bar.total:.0%})"
    # [step 3]
    logger.log(
        bar.level,
        "%s: %s%s ┈ %s",
        bar.description,
        f"{event} " if event else '',
        state,
        timedelta(seconds=int(now - bar.start_time)),
        extra={'markup': False},  # a description may hold [brackets]
    )
    # [step 4]
    bar.logged_time = now
    bar.logged_completed = bar.completed
```
