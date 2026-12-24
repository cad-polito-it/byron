# state_from_json

Function.

| | |
| --- | --- |
| Source | `status.py` |
| Code last changed | `6a2f294`, 2026-12-17, version 0.8a1.dev68 (feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more) |
| Page written | 2026-12-24 |

## Overview

Restores the state of the process saved by [`state_to_json`](state_to_json.md). The counters of the ids always move past the saved values and past the ids already in use (`nodes` and `individuals`, e.g., those of the loaded individuals), so that new ids never collide with the loaded ones; they never move back. The random generator and the statistics of the operators are restored only if `state` holds them, so that a partial state is accepted; operators not in the state keep their statistics.

## Pseudocode

```text
IDS.from_json(state.counters or {})                                    # [1]
IDS.advance(node, max(nodes)); IDS.advance(individual, max(individuals))   # [2]
if rrandom ∈ state: rrandom.from_json(state.rrandom)                   # [3]
for op ∈ get_operators(): if its name ∈ state.operators: op.stats.from_json(...)   # [4]
```

## Known bugs

- **M8** (Medium): the statistics of the operators are keyed by `__name__`, so two operators with the same name collapse into one.

## Implementation

```python
def state_from_json(state: dict, *, nodes: Iterable[int] = (), individuals: Iterable[int] = ()) -> None:
    # [step 1]
    IDS.from_json(state.get('counters', dict()))
    # [step 2]
    IDS.advance('node', max(nodes, default=0))
    IDS.advance('individual', max(individuals, default=0))
    # [step 3]
    if 'rrandom' in state:
        rrandom.from_json(state['rrandom'])
    # [step 4]
    # the operators are matched by name
    saved = state.get('operators', dict())
    for op in get_operators():
        if op.__name__ in saved:
            op.stats.from_json(saved[op.__name__])
```
