# base_name

Function.

| | |
| --- | --- |
| Source | `tools/names.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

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
