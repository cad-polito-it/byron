# _select

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 23:57:50 |
| **Commit** | [`d4a1383`](https://github.com/cad-polito-it/byron/commit/d4a13833d97a77b587bd03c1beca39881e57b571) *feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Returns the individuals asked for, as `(rank, individual, fitness)`, best first: all of them, the `best` ones, or those with the given `ids`. It fails if both `best` and `ids` are given, or if an id is not in the checkpoint. Used by [`export`](export.md).

## Pseudocode

```text
if best ≠ None ∧ ids: fail                                                         # [1]
ranked ← [(rank, i, f)] in the order of _ranked, ranks from 1                      # [2]
if ids: missing ← ids not in the checkpoint; if any: fail; return the ones asked   # [3]
return ranked if best = None else ranked[:best]                                    # [4]
```

## Implementation

```python
def _select(
    path: Path, data: dict, best: int | None, ids: list[int] | None
) -> list[tuple[int, dict, FitnessABC | None]]:
    # [step 1]
    if best is not None and ids:
        _fail("Both '--best' and '--id' given: expected at most one of them")
    # [step 2]
    ranked = [(rank, i, f) for rank, (i, f) in enumerate(_ranked(data['individuals']), start=1)]
    # [step 3]
    if ids:
        missing = sorted(set(ids) - {i['id'] for _, i, _ in ranked})
        if missing:
            _fail(f"No individual {', '.join(map(str, missing))} in {path}: expected the id of an individual")
        return [r for r in ranked if r[1]['id'] in ids]
    # [step 4]
    return ranked if best is None else ranked[:best]
```
