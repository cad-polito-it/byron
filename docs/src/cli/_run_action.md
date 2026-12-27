# _run_action

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Runs one of the actions that both commands have, or, without an action, lists the files. Used by [`checkpoint`](checkpoint.md) and [`problems`](problems.md).

## Implementation

```python
def _run_action(
    action: str | None,
    format_: str,
    number: str | None,
    file: Path | None,
    output: str | None,
    output_dir: Path,
    force: bool,
    reason: str | None = None,
) -> None:
    match action:
        case None:
            list_files(format_)
        case 'list':
            list_individuals(file, format_)
        case 'export' | 'export_all':
            export(file, format_, number, output, output_dir, force, reason)
        case 'export_lgp' | 'export_forest':
            assert number is not None
            kind = action.removeprefix('export_')
            export_image(kind, number, file, format_, output, output_dir, force)
```
