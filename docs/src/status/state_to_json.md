# state_to_json

| 🖌️ |  |
| --- | --- |
| **Source** | [`status.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/status.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 12:54:46 |

## Overview

Returns the state of the process as JSON-able data, to resume a run: the random generator, the counters of the ids (`IDS`) and the statistics of the operators, by name. Nothing in it belongs to a population: a checkpoint saves it with the population, under `state`. Restored by [`state_from_json`](state_from_json.md).

## Known bugs

- **M8** (Medium): the statistics of the operators are keyed by `__name__`, so two operators with the same name collapse into one.

## Implementation

```python
def state_to_json() -> dict:
    # NOTE[CC]: the state of the process in one place, not in Population
    # (17-dec-2026)
    return {
        'rrandom': rrandom.to_json(),
        'counters': IDS.to_json(),
        'operators': {op.__name__: op.stats.to_json() for op in get_operators()},
    }
```
