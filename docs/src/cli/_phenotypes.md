# _phenotypes

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `dc9183f`, 2026-12-20, version 0.8a2.dev0 (feat(cli): add the byron command to list, show and export checkpoints) |
| Page written | 2026-12-24 |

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
