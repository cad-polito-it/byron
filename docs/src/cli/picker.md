# picker

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

`byron checkpoint --picker`: shows the status of the operator picker saved in a checkpoint ([`OperatorPicker.table`](../ea/operator_picker/OperatorPicker.md)). It rebuilds the picker with `OperatorPicker.from_saved`, from the operators of this version of Byron that are in the saved state, and the arguments saved with the population. It fails if the checkpoint has no state of the picker, i.e., was not saved by [`simple_ea`](../ea/simple_ea/simple_ea.md).

## Implementation

```python
def picker(file: Path | None = None) -> None:
    from byron.ea.operator_picker import OperatorPicker
    from byron.registry import match_operators
    from byron.status import get_operators

    path, data = _load(file)
    ea_state = data.get('ea_state', dict())
    state = ea_state.get('operator_picker')
    if not state:
        _fail(f"No state of the operator picker in {path}: expected a checkpoint saved by simple_ea")
    operators = list(match_operators(state['arms'], get_operators()).values())
    saved = OperatorPicker.from_saved(operators, ea_state.get('operator_picker_init', dict()), state)
    byron_logging._console.print(saved.table())
```
