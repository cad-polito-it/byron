# _log_progress

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 17-Dec-2026 20:58:53 |
| **Commit** | [`1539e1b`](https://github.com/cad-polito-it/byron/commit/1539e1ba912aa82dcc489a269649a82e48aaf18b) *feat(logging): log progress in notebooks, full-width bars in terminals* |
| **Doc time** | 27-Dec-2026 12:55:00 |

## Overview

Logs the state of a bar that is not drawn: the description, the amount completed, with the total and the percentage if the bar is determinate, the time elapsed, the estimated time to complete the total (ETA), and the speed, i.e., the mean time of a step (or the steps per second, if a step takes less than a second). The last two count only the steps done by this bar, not those it started with, e.g., in a resumed run; there is no ETA without a total, or on the last message. The speed is followed by the trend of the number printed: `↑` or `↓` if, since the last message with new steps, it is more than 5% above or below the mean, otherwise `≈`; hence `↑` means slower steps with a time per step, and faster ones with steps per second. There is no trend on the first message with steps done, nor without new steps. It goes through [`hesitant_log`](hesitant_log.md), with the bar as its clock: the message is dropped if the previous one of the same bar is less than 10 seconds old, unless it is the last one, which is always logged. The markup of the description is rendered, as in a drawn bar.

## Pseudocode

```text
state ← completed                                                    # [1]
if the bar is determinate: state += "/total (percentage)"            # [2]
done ← completed − completed at the start                            # [3]
if done > 0 ∧ elapsed > 0:                                           # [3]
    if ¬last ∧ determinate ∧ completed < total: add the ETA          # [3]
    speed ← mean time of a step, or steps per second                 # [3]
    if new steps since the reference ∧ reference has steps:          # [3]
        add to speed ↑, ↓ or ≈, comparing recent and mean            # [3]
hesitant_log "description: state ┈ times" on the clock of the bar    # [4]
if logged ∧ done has changed: reference ← (elapsed, done)            # [5]
```

## Implementation

```python
def _log_progress(bar: ProgressBar, last: bool = False) -> None:
    # [step 1]
    state = _format_number(bar.completed)
    # [step 2]
    if bar.is_determinate:
        assert bar.total, f"{PARANOIA_SYSTEM_ERROR}: a determinate bar has no total"
        state += f"/{_format_number(bar.total)} ({bar.completed / bar.total:.0%})"
    # [step 3]
    elapsed = time.monotonic() - bar.start_time
    # NOTE[GX]: add the ETA and the mean step; only the steps done by this bar
    # count, not those it started with, e.g., in a resumed run (27-dec-2026)
    times = [f"Elapsed: {timedelta(seconds=int(elapsed))}"]
    done = bar.completed - bar.start_completed
    last_elapsed, last_done = bar.logged
    if done > 0 and elapsed > 0:
        if not last and bar.total and bar.completed < bar.total:
            eta = elapsed / done * (bar.total - bar.completed)
            times.append(f"ETA: {timedelta(seconds=round(eta))}")
        fast = done > elapsed
        speed = f"{done / elapsed:,.1f} steps/s" if fast else f"{elapsed / done:,.2f} s/step"
        # NOTE[GX]: add the trend: the pace since the last message with new
        # steps, compared with the mean one just printed (27-dec-2026)
        if done > last_done > 0 and elapsed > last_elapsed:
            seconds, steps = elapsed - last_elapsed, done - last_done
            # the recent value over the printed one, a rate or a time per step
            ratio = steps * elapsed / (seconds * done) if fast else seconds * done / (steps * elapsed)
            speed += " ↑" if ratio > 1 + _TREND_MARGIN else " ↓" if ratio < 1 - _TREND_MARGIN else " ≈"
        times.append(f"Speed: {speed}")
    # [step 4]
    # NOTE[GX]: a `hesitant_log` on the clock of the bar, instead of a message
    # at the start, at the end, and every 10% or 60 s; the markup is rendered,
    # as in the drawn bar (27-dec-2026)
    previous = LOG_LAPSES.get(bar)
    hesitant_log(
        0 if last else _LOG_LAPSE,
        bar.level,
        "%s: %s ┈ %s",
        bar.description,
        state,
        " ┈ ".join(times),
        clock=bar,
    )
    # [step 5]
    # only a message that was logged, with new steps, is a reference
    if LOG_LAPSES.get(bar) != previous and done != last_done:
        bar.logged = (elapsed, done)
```
