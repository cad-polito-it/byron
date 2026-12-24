# IdCounters

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/ids.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/ids.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 12:56:45 |

## Overview

Counters of ids, one per key. `IDS`, the instance of the module, is the only source of ids in Byron: nodes (`'node'`), parameter keys (`'parameter'`), individuals (`'individual'`), syntactic element classes (`'selement'`), and the number of the automatic names of the classes, such as `FrameSequence#3` (`'name:<base name>'`). Each key counts on its own, from 1, and never goes back, so the ids of a kind are unique within the process and grow in order of creation. The ids of nodes, parameters and individuals end up in checkpoints: `to_json` saves their counters (`PERSISTENT`), and `from_json` moves them past the saved values, so a resumed run never reuses an id. The class ids and the names are never saved, as each process rebuilds its classes. The counters are protected by a lock, since evaluators run threads.

## \_\_init\_\_

Creates the counters, a `defaultdict` of integers, and the lock.

## next

Returns a new id for a key: the last one given, plus one; thread-safe.

```python
def next(self, key: str) -> int:
    with self._lock:
        self._counters[key] += 1
        return self._counters[key]
```

## last

Returns the last id given for a key, 0 if none.

## advance

Moves the counter of a key to at least `value`, never back; thread-safe. Used by [`state_from_json`](../../status/state_from_json.md) to move past the ids in use.

```python
def advance(self, key: str, value: int) -> None:
    with self._lock:
        self._counters[key] = max(self._counters[key], int(value))
```

## to\_json

The counters of the persistent keys, as JSON-able data.

```python
def to_json(self) -> dict:
    return {key: self.last(key) for key in IdCounters.PERSISTENT}
```

## from\_json

Moves each counter past the value saved in `data`: unknown keys are ignored and missing ones are left as they are. It raises [`SerializationError`](../jsonable/SerializationError.md) if a value is not an integer.

```python
def from_json(self, data: dict) -> None:
    try:
        for key in IdCounters.PERSISTENT:
            if key in data:
                self.advance(key, data[key])
    except (TypeError, ValueError) as problem:
        raise SerializationError(f"IdCounters: invalid counters {data!r}: expected integers") from problem
```
