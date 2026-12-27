# _make_log

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/problems.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/problems.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | not committed yet |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

Turns the option `problems` of an evaluator into a [`ProblemLog`](ProblemLog.md), or `None` if there is nothing to save: `True` gives the default file, a string or a `Path` names it, and a log is returned as it is, so evaluators can share it.

## Implementation

```python
def _make_log(problems: ProblemLog | str | Path | bool | None) -> ProblemLog | None:
    if problems is None or problems is False:
        return None
    if isinstance(problems, ProblemLog):
        return problems
    assert problems is True or isinstance(problems, (str, Path)), (
        f"{PARANOIA_VALUE_ERROR}: invalid problems {problems!r}: expected True, a file name or a ProblemLog"
    )
    return ProblemLog(None if problems is True else problems)
```
