# _phenotypes

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the phenotype of each individual of a checkpoint, by id. Every checkpoint holds them; a file without them was written by an older version of Byron, which could leave them out, and the command fails with a hint to load and save it again.

## Implementation

```python
def _phenotypes(path: Path, data: dict) -> dict[int, str]:
    if not all('phenotype' in i for i in data['individuals']):
        _fail(
            f"Checkpoint {path} holds no phenotypes: expected a complete checkpoint"
            + " — load it and save it again with 'byron.ea.save_checkpoint'"
        )
    return {i['id']: i['phenotype'] for i in data['individuals']}
```
