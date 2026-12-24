# _symbols

Function.

| | |
| --- | --- |
| Source | `ea/checkpoint.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

## Overview

Returns the values of the symbols of a checkpoint name for a population: generation, size, the current time in several formats, process id, host name and Byron version. The keys must match `CHECKPOINT_SYMBOLS` in order, checked by an `assert` (paranoia only). Used by [`_numbered`](_numbered.md).

## Pseudocode

```text
now ← current time                                                  # [1]
symbols ← {generation, size, now, date, time, datetime, timestamp, pid, host, version}   # [2]
assert keys(symbols) = CHECKPOINT_SYMBOLS                           # [3]
return symbols                                                      # [4]
```

## Implementation

```python
def _symbols(population: Population) -> dict[str, object]:
    # [step 1]
    # one reading of the clock, so that all the time symbols agree
    now = datetime.now()
    # [step 2]
    symbols = {
        'generation': population.generation,
        'size': len(population),
        'now': now,
        'date': now.strftime('%Y-%m-%d'),
        'time': now.strftime('%H-%M-%S'),
        'datetime': now.strftime('%Y-%m-%d_%H-%M-%S'),
        'timestamp': int(now.timestamp()),
        'pid': os.getpid(),
        'host': platform.node(),
        'version': __version__,
    }
    # [step 3]
    # paranoia only
    assert tuple(symbols) == CHECKPOINT_SYMBOLS, f"{PARANOIA_SYSTEM_ERROR}: Symbols out of sync with CHECKPOINT_SYMBOLS"
    # [step 4]
    return symbols
```
