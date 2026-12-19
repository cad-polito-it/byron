> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _log_progress

Function, defined in `src/byron/logging.py`.

## Overview

Logs the state of a progress bar, which is not drawn in a notebook: `start_progress` calls it with the event 'started', `stop_progress` with 'ended', and `progress` without an event, after 10% of the total or 60 seconds since the last message. The message, at the level of the bar (INFO by default), reads `Generations: started 0/100 (0%) ┈ 0:00:00`, `Generations: 37/100 (37%) ┈ 0:01:23`, or only the amount completed without a usable total. Added on 17-Dec-2026.

## Pseudocode

```text
state ← completed                                           # (1)
if bar.is_determinate: state += '/total (percentage)'       # (1)
log at bar.level: '<description>: [<event> ]<state> ┈ <elapsed>', markup off  # (2)
bar.logged_time, bar.logged_completed ← now, completed      # (3)
```

## Steps

1. Format the amount completed and, if the bar has a usable total, the total and the percentage, as the bar would show them.
2. Log the description, the event if any, the state, and the time elapsed since the bar started, at the level of the bar. Rich markup is off, since a description may hold brackets.
3. Record the time and the amount of this message, from which `progress` measures the next one.
