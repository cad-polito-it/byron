# GrammarSignature

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/signature.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/signature.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

The signature of a grammar: a frozen dataclass with the `digest` (the SHA-256 of the canonical description, in hexadecimal), the `description` (the format, the global extra parameters and the description of each element, by number) and the `elements` (the classes of the current process, by number; empty for a signature rebuilt from a saved description). Two signatures are equal when their digests are equal; description and elements do not take part in the comparison. Elements are numbered by a depth-first visit from the top frame, and refer to each other by number, never by their `BYRON_CLASS_ID`, which depends on the order of creation: the same grammar built again, in another process or in a different order, has the same signature. Checkpoints and individuals record it to detect a changed grammar.

## `__str__`

Magic method.

## `from_description`

Static method: rebuilds a signature from a saved description, computing its digest; the element list is empty.

```python
@staticmethod
def from_description(description: dict) -> GrammarSignature:
    return GrammarSignature(_digest(description), description)
```

## `diff`

Lists the differences from this grammar to the other one, one readable line per difference (empty if the grammars are the same): global parameters that differ, elements removed or added (by number), elements whose kind changed, and the keys that differ in elements of the same kind.

### Pseudocode

```text
for each global parameter key (sorted): if values differ: line                  # [1]
for i in range(max(len(mine), len(theirs))):                                    # [2]
    if i ≥ len(theirs): "removed"; elif i ≥ len(mine): "added"                  # [2]
    elif kinds differ: "kind → kind"                                            # [3]
    else: for each key whose value differs: "key old → new"                     # [4]
return the lines                                                                # [5]
```

### Implementation

```python
def diff(self, other: GrammarSignature) -> list[str]:
    lines = list()
    # [step 1]
    mine, theirs = self.description['globals'], other.description['globals']
    for key in sorted(mine.keys() | theirs.keys()):
        if mine.get(key) != theirs.get(key):
            lines.append(f"global parameter {key!r}: {mine.get(key)!r} → {theirs.get(key)!r}")
    mine, theirs = self.description['elements'], other.description['elements']
    # [step 2]
    for i in range(max(len(mine), len(theirs))):
        if i >= len(theirs):
            lines.append(f"#{i} {_label(mine[i])}: removed")
        elif i >= len(mine):
            lines.append(f"#{i} {_label(theirs[i])}: added")
        # [step 3]
        elif mine[i]['kind'] != theirs[i]['kind']:
            lines.append(f"#{i}: {_label(mine[i])} → {_label(theirs[i])}")
        else:
            # [step 4]
            for key in sorted(mine[i].keys() | theirs[i].keys()):
                if mine[i].get(key) != theirs[i].get(key):
                    lines.append(f"#{i} {_label(mine[i])}: {key} {mine[i].get(key)!r} → {theirs[i].get(key)!r}")
    # [step 5]
    return lines
```

## `summarize_diff`

Describes the differences in a few lines, indented, for a warning: at most `MAX_DIFF_LINES` (10) lines, then a line that counts the others.

```python
def summarize_diff(self, other: GrammarSignature) -> str:
    lines = self.diff(other)
    if len(lines) > MAX_DIFF_LINES:
        lines = lines[:MAX_DIFF_LINES] + [f"… and {len(lines) - MAX_DIFF_LINES} more differences"]
    return '\n'.join(f"  {line}" for line in lines)
```
