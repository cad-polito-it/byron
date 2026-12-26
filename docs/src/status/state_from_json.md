# state_from_json

| 🖌️ |  |
| --- | --- |
| **Source** | [`status.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/status.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 12:54:46 |

## Overview

Restores the state of the process saved by [`state_to_json`](state_to_json.md). The counters of the ids always move past the saved values and past the ids already in use (`nodes` and `individuals`, e.g., those of the loaded individuals), so that new ids never collide with the loaded ones; they never move back. The random generator and the statistics of the operators are restored only if `state` holds them, so that a partial state is accepted; operators not in the state keep their statistics. The saved operators are found by [`match_operators`](../registry/match_operators.md), which also accepts the plain names of older checkpoints.

## Pseudocode

```text
IDS.from_json(state.counters or {})                                    # [1]
IDS.advance(node, max(nodes)); IDS.advance(individual, max(individuals))   # [2]
if rrandom ∈ state: rrandom.from_json(state.rrandom)                   # [3]
for key, op ∈ match_operators(state.operators): op.stats.from_json(state.operators[key])   # [4]
```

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
    # the operators are matched by module and qualified name
    saved = state.get('operators', dict())
    for key, op in registry.match_operators(saved, get_operators()).items():
        op.stats.from_json(saved[key])
```
