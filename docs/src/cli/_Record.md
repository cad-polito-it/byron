# _Record

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

An individual saved in a file, of either type: its data, its fitness, and the list of its problems, empty in a checkpoint. Created by [`_records`](_records.md).

## Implementation

```python
@dataclass(kw_only=True, slots=True)
class _Record:

    individual: dict
    fitness: FitnessABC | None
    problems: list[dict] = field(default_factory=list)
```
