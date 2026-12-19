> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _elapsed

Private function, defined in `src/byron/ea/simple_ea.py`.

## Overview

Formats the time elapsed since the start of a run, for the log messages of the EA: the wall-clock time marked `[t]`, optionally the average time per step (e.g., per fitness call), and optionally the CPU time of the process marked `[byron]`, each truncated to hundredths of a second. `start` is the pair `(perf_counter_ns, process_time_ns)` taken at the start.

## Pseudocode

```text
end ← (perf_counter_ns(), process_time_ns())                                # (1)
data ← ['⌛ ' + format(end[0] − start[0]) + ' [t]']                           # (2)
if steps: data += ['🏃 ' + format((end[0] − start[0]) / steps)]              # (3)
if process: data += ['🕙 ' + format(end[1] − start[1]) + ' [byron]']          # (4)
return join(data, ' / ')                                                    # (5)
```

## Steps

1. Read the wall-clock and process counters, in the same order as `start` (the code builds the list in the opposite order and reverses it).
2. Format the elapsed wall-clock time as a `timedelta` in microseconds, truncated after two decimals of a second (padding with zeros when there are none).
3. With `steps`, add the average wall-clock time per step.
4. With `process`, add the CPU time used by the process.
5. Join the parts with ` / `.
