# _macro_text

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `d4a1383`, 2026-12-20, version 0.8a2.dev0 (feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids) |
| Page written | 2026-12-24 |

## Overview

Returns the text of a macro node, rebuilt from the description of the grammar saved in the checkpoint. The nodes are named as in the dump, `n` and their id in `ids`; a reference shows the name of its target (`?` if it has none), a choice its alternative, a plain parameter its value. A placeholder that cannot be filled is left as it is, and so is the whole text if the format fails. Used by [`_genome`](_genome.md).

## Pseudocode

```text
element ← the description of the element of the node                                 # [1]
values ← _Missing(_node = 'n<id>')                                                   # [2]
for each saved parameter:                                                            # [3]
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
        if 'target' in parameter:
            values[key] = (
                '?' if parameter['target'] is None else f"n{ids.get(parameter['target'], parameter['target'])}"
            )
        # [step 4]
        elif 'index' in parameter:
            ref = element.get('parameters', dict()).get(key)
            alternatives = elements[ref].get('alternatives') if isinstance(ref, int) else None
            values[key] = alternatives[parameter['index']] if alternatives else parameter['index']
        # [step 5]
        elif 'value' in parameter:
            values[key] = parameter['value']
    try:
        # [step 6]
        return element['text'].format_map(values)
    except KeyError, IndexError, ValueError, TypeError:
        # [step 7]
        return element['text']
```
