# Lineage

Class.

| | |
| --- | --- |
| Source | `classes/individual.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |


## Overview

An immutable record of how an individual was born: the genetic operator that created it (`None` for a clone or an initial individual), the tuple of its parents (weak references are possible, so a parent may be gone), and the [`Brood`](Brood.md) it shares with its siblings. Used by [`Individual.fitness`](Individual.md) to update the statistics of the operator, and by `Individual.to_json`.

## `__str__`

Writes the operator name and the parents as `name(parent, ...)`; a parent that has been garbage collected (`ReferenceError`) is shown as ☠.

### Implementation

```python
def __str__(self) -> str:
    parents = list()
    for p in self.parents:
        try:
            parents.append(str(p))
        except ReferenceError:
            # ☠ ⚰ (coffin) ⚱ (urn) 💀 ✝
            parents.append("☠")
    name = self.operator.__name__ if self.operator is not None else "None"
    return name + "(" + ", ".join(parents) + ")"
```
