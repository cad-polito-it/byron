# _macro_text

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 23:57:50 |
| **Commit** | [`d4a1383`](https://github.com/cad-polito-it/byron/commit/d4a13833d97a77b587bd03c1beca39881e57b571) *feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:27 |

## Overview

Returns the text of a macro node, rebuilt from the description of the grammar saved in the checkpoint. The nodes are named as in the dump, `n` and their id in `ids`; a reference shows the name of its target (`?` if it has none), a choice its alternative, a plain parameter its value, an alternative of parameters its current form ([`_current_form`](_current_form.md)). A placeholder that cannot be filled is left as it is, and so is the whole text if the format fails. Used by [`_genome`](_genome.md).

## Pseudocode

```text
element ← the description of the element of the node                                 # [1]
values ← _Missing(_node = 'n<id>')                                                   # [2]
for each saved parameter, or its current form if an alternative:                     # [3]
    reference: the name of its target, or '?'                                        # [3]
    choice: the alternative of the element at its index, or the index                # [4]
    value: the value                                                                 # [5]
try: return element.text.format_map(values)                                          # [6]
on KeyError, IndexError, ValueError, TypeError: return element.text                  # [7]
```

## Implementation

```python
def _macro_text(elements: list[dict], node: dict, ids: dict[int, int]) -> str:
    # [step 1]
    element = elements[node['element']]
    # [step 2]
    values = _Missing(_node=f"n{ids[node['id']]}")
    for key, parameter in node.get('parameters', dict()).items():
        # [step 3]
        # NOTE[GX]: the alternatives of parameters were left as they are
        # (25-dec-2026)
        ref, parameter = _current_form(elements, element.get('parameters', dict()).get(key), parameter)
        if 'target' in parameter:
            values[key] = (
                '?' if parameter['target'] is None else f"n{ids.get(parameter['target'], parameter['target'])}"
            )
        # [step 4]
        elif 'index' in parameter:
            alternatives = elements[ref].get('alternatives') if isinstance(ref, int) else None
            values[key] = alternatives[parameter['index']] if alternatives else parameter['index']
        # [step 5]
        elif 'value' in parameter:
            values[key] = parameter['value']
    try:
        # [step 6]
        return element['text'].format_map(values)
    # NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
    except (KeyError, IndexError, ValueError, TypeError):
        # [step 7]
        return element['text']
```
