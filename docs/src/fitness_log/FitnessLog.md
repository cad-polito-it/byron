# FitnessLog

Class.

| | |
| --- | --- |
| Source | `fitness_log.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |

## Overview

A log of the fitness evaluations, optionally limited in size (`max_size`, 10,000 entries by default; `None` for unlimited, not recommended). Each entry is a pair of the time and the value. When the limit is reached the oldest entries are discarded, so that memory does not grow without bound. Only the backend `'list'` exists.

## \_\_init\_\_

Creates the log with a `deque` limited to `max_size` entries, and raises `NotImplementedError` for any backend other than `'list'`.

```python
def __init__(self, backend: str, max_size: int | None = DEFAULT_MAX_SIZE) -> None:
    if backend == "list":
        if max_size is not None:
            self._log = deque(maxlen=max_size)
        else:
            self._log = deque()
        self._max_size = max_size
    else:
        raise NotImplementedError
```

## \_\_iadd\_\_

Appends a value, with the current time, so that `log += value` works; returns the log itself.

```python
def __iadd__(self, value: object) -> Self:
    self._log.append((datetime.now(), value))
    return self  # Fix: __iadd__ must return self
```

## \_\_str\_\_

Magic method.

## \_\_len\_\_

Magic method.

## clear

Clears all the entries.
