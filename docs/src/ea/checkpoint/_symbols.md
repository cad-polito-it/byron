> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _symbols

Private function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Returns the values of the symbols of a checkpoint name for a population, at the time of the call: `generation` and `size` of the population; `now`, the current `datetime`, for custom formats such as `{now:%Y%m%d}`; `date` (`2026-12-16`), `time` (`13-05-59`) and `datetime` (`2026-12-16_13-05-59`), without characters that some file systems refuse; `timestamp`, the Unix time in whole seconds; `pid`, the process id; `host`, the network name of the computer; `version`, the version of Byron.

## Pseudocode

```text
now ← datetime.now()                                                       # (1)
symbols ← {generation, size, now, date, time, datetime, timestamp, pid, host, version}  # (2)
assert keys(symbols) = CHECKPOINT_SYMBOLS                                   # (3)
return symbols                                                              # (3)
```

## Steps

1. Read the clock once, so that all the time symbols agree.
2. Build the dictionary of the values.
3. In paranoia mode, check that it lists exactly `CHECKPOINT_SYMBOLS`, in order; return it.
