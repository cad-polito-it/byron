# picker

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | — |
| **Commit** | — *not committed* |
| **Doc time** | 24-Dec-2026 12:54:46 |

## Overview

The command `byron picker`: shows the status of the operator picker saved in a checkpoint ([`OperatorPicker.table`](../ea/operator_picker/OperatorPicker.md)), with `--inactive` also the operators that cannot be picked. It rebuilds the picker with `OperatorPicker.from_saved`, from the operators of this version of Byron that are in the saved state, and the arguments saved with the population. It fails if the checkpoint has no state of the picker, i.e., was not saved by [`simple_ea`](../ea/simple_ea/simple_ea.md).

## Implementation

```python
@app.command('picker')
def picker(checkpoint: _CHECKPOINT = None, inactive: bool = False) -> None:
    from byron.ea.operator_picker import OperatorPicker
    from byron.status import get_operators

    path, data = _load(checkpoint)
    ea_state = data.get('ea_state', dict())
    state = ea_state.get('operator_picker')
    if not state:
        _fail(f"No state of the operator picker in {path}: expected a checkpoint saved by simple_ea")
    known = {op.__name__: op for op in get_operators()}
    operators = [known[name] for name in state['arms'] if name in known]
    saved = OperatorPicker.from_saved(operators, ea_state.get('operator_picker_init', dict()), state)
    byron_logging._console.print(saved.table(inactive=inactive))
```
