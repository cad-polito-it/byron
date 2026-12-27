# problems

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

The command `byron problems`, or `byron p`: runs the action of its flag ([`_action`](_action.md), [`_run_action`](_run_action.md)), or shows the slowest individuals ([`slowest_problems`](slowest_problems.md)).

## Implementation

```python
@app.command('problems', epilog=_PROBLEMS_HELP)
@app.command('p', epilog=_PROBLEMS_HELP, hidden=True)
def problems(
    ctx: typer.Context,
    do_list: _List = False,
    do_export: _Export = None,
    do_export_all: _ExportAll = False,
    do_export_lgp: _ExportLgp = None,
    do_export_forest: _ExportForest = None,
    do_slowest: Annotated[bool, _flag('--slowest', text="Show the slowest individuals, with the outliers.")] = False,
    file: _File = None,
    output: _Output = None,
    output_dir: _OutputDir = Path('.'),
    force: _Force = False,
    reason: Annotated[
        str | None,
        typer.Option(
            '--reason',
            '-r',
            metavar='HOW',
            callback=_reason,
            rich_help_panel=_OPTIONS_PANEL,
            help="Save the reason: txt, json, embed, none, or just t, j, e, n (default: show it).",
        ),
    ] = None,
) -> None:
    with_reason = (*_OUTPUT, 'reason')
    action = _action(ctx, {**_ACTIONS, 'export': with_reason, 'export_all': with_reason, 'slowest': ('file',)})
    if action == 'slowest':
        slowest_problems(file)
        return
    number = do_export or do_export_lgp or do_export_forest
    _run_action(action, PROBLEMS_FORMAT, number, file, output, output_dir, force, reason)
```
