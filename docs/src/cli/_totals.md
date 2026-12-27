# _totals

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns how many problems of each kind occurred, the most frequent first, e.g., `exit-status: 643 (only 100 saved)`; the part in brackets is there if some were only counted, because of `max_per_kind` in [`ProblemLog`](../classes/problems/ProblemLog.md). Empty for a checkpoint. Used by [`list_individuals`](list_individuals.md).

## Implementation

```python
def _totals(data: dict) -> list[str]:
    # NOTE[GX]: the list showed the problems saved only (27-dec-2026)
    totals = list()
    for kind, total in sorted(data.get('counts', dict()).items(), key=lambda kt: -kt[1]):
        # an entry stands for all the occurrences of the same problem
        saved = [e['count'] for e in data['problems'] if e['kind'] == kind]
        totals.append(f"{kind}: {total}" + (f" (only {len(saved)} saved)" if sum(saved) < total else ''))
    return totals
```
