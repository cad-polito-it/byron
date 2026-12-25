# _current_form

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:10:56 |

## Overview

Returns the number in the grammar and the saved data of the current form of a parameter. A checkpoint saves an alternative of parameters as `{'form': i, 'parameter': {...}}`, the index of its form and the data of that parameter ([`ParameterAlternative.to_json`](../classes/parameter/ParameterAlternative.md)), and the form may be an alternative too; any other parameter is returned as it is. Without the number of the parameter (`ref` is `None`), only the data are followed. Used by [`_macro_text`](_macro_text.md) and [`_genome`](_genome.md).

## Implementation

```python
def _current_form(elements: list[dict], ref: Any, parameter: dict) -> tuple[Any, dict]:
    while 'form' in parameter:
        alternatives = elements[ref].get('alternatives') if isinstance(ref, int) else None
        ref = alternatives[parameter['form']] if alternatives and parameter['form'] is not None else None
        parameter = parameter.get('parameter', dict())
    return ref, parameter
```
