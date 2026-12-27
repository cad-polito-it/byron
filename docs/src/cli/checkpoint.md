# checkpoint

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

The command `byron checkpoint`, or `byron cp`: runs the action of its flag ([`_action`](_action.md), [`_run_action`](_run_action.md)), or shows one of the statistics that only a checkpoint holds ([`operators`](operators.md), [`picker`](picker.md), [`time_`](time_.md), [`fitness`](fitness.md)).

## Implementation

```python
@app.command('checkpoint', epilog=_CHECKPOINT_HELP)
@app.command('cp', epilog=_CHECKPOINT_HELP, hidden=True)
def checkpoint(
    ctx: typer.Context,
    do_list: _List = False,
    do_export: _Export = None,
    do_export_all: _ExportAll = False,
    do_export_lgp: _ExportLgp = None,
    do_export_forest: _ExportForest = None,
    do_operators: Annotated[bool, _flag('--operators', text="Show the statistics of the genetic operators.")] = False,
    do_picker: Annotated[bool, _flag('--picker', text="Show the status of the operator picker.")] = False,
    do_time: Annotated[bool, _flag('--time', text="Show the statistics of the evaluation times.")] = False,
    do_fitness: Annotated[bool, _flag('--fitness', text="Show the statistics of the fitness values.")] = False,
    file: _File = None,
    output: _Output = None,
    output_dir: _OutputDir = Path('.'),
    force: _Force = False,
) -> None:
    statistics = {'operators': operators, 'picker': picker, 'time': time_, 'fitness': fitness}
    action = _action(ctx, {**_ACTIONS, **dict.fromkeys(statistics, ('file',))})
    if action in statistics:
        statistics[action](file)
        return
    number = do_export or do_export_lgp or do_export_forest
    _run_action(action, POPULATION_FORMAT, number, file, output, output_dir, force)
```
