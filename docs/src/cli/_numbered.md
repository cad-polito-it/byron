# _numbered

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns the option of an action on an individual, whose value is `NUM`, shown in the panel of the actions in the help.

## Implementation

```python
def _numbered(*names: str, text: str) -> Any:  # (Any: typer.Option returns it)
    return typer.Option(*names, metavar='NUM', help=text, rich_help_panel=_ACTIONS_PANEL)
```
