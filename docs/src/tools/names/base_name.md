# base_name

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/names.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/names.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Returns the base name of a node name written as `❰name#n❱`, `❬name#n❭` or `<name#n>`: the text between the brackets, without the `#number` suffix unless `keep_number` is true. It raises `ValueError` with the name if no pair of brackets is found.

## Pseudocode

```text
if '❰' and '❱' ∈ name: base ← text between them                          # [1]
elif '❬' and '❭' ∈ name: base ← text between them                        # [1]
elif '<' and '>' ∈ name: base ← text between them                        # [1]
else: fail ValueError(name)                                              # [2]
if '#' ∈ base ∧ ¬keep_number: base ← base up to the '#'                  # [3]
return base                                                              # [4]
```

## Implementation

```python
def base_name(name: str, keep_number: bool = False) -> str:
    # [step 1]
    if '❰' in name and '❱' in name:
        base = name[name.index('❰') + 1 : name.index('❱')]
    elif '❬' in name and '❭' in name:
        base = name[name.index('❬') + 1 : name.index('❭')]
    elif '<' in name and '>' in name:
        base = name[name.index('<') + 1 : name.index('>')]
    else:
        # [step 2]
        raise ValueError(name)
    # [step 3]
    if '#' in base and not keep_number:
        base = base[: base.index('#')]
    # [step 4]
    return base
```
