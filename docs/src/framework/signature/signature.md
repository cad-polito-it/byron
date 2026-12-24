# signature

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/signature.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/signature.py) |
| **Code time** | 13-Dec-2026 15:00:35 |
| **Commit** | [`e44a049`](https://github.com/cad-polito-it/byron/commit/e44a049fd900e1d86d6cdfc0b12b34b3797fcbe2) *feat(checkpoint)!: save every run as resumable JSON checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Computes the signature of the grammar of a top frame (or of any other element). The grammar must be complete: changes made after creating individuals, such as `force_parent` or `add_node_check`, change the signature. Used by [`Individual`](../../classes/individual/Individual.md) (to record the grammar), [`Population.to_json`](../../classes/population/Population.md) and `Population.from_json`.

## Pseudocode

```text
elements ← _visit(top_frame)                                    # [1]
index ← {id(e): i}                                              # [2]
ref(e) ← index of the resolved e, or its name if unresolved     # [2]
description ← {format, globals, elements described by _describe}   # [3]
return GrammarSignature(_digest(description), description, elements)   # [4]
```

## Implementation

```python
def signature(top_frame: type[SElement]) -> GrammarSignature:
    # [step 1]
    elements = _visit(top_frame)
    # [step 2]
    index = {id(e): i for i, e in enumerate(elements)}

    def ref(element: Any) -> int | str:
        element = _resolve(element)
        return index[id(element)] if id(element) in index else str(element)

    # [step 3]
    description = {
        'format': SIGNATURE_FORMAT,
        'globals': _jsonable(DEFAULT_EXTRA_PARAMETERS),
        'elements': [_describe(e, ref) for e in elements],
    }
    # [step 4]
    return GrammarSignature(_digest(description), description, tuple(elements))
```
