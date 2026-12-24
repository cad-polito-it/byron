# _draw_forest

Function.

| | |
| --- | --- |
| Source | `classes/_individual_as.py` |
| Code last changed | `6ea3aff`, 2026-12-20, version 0.8a2.dev0 (refactor(classes): draw forests and LGP figures from a plain genome) |
| Page written | 2026-12-24 |


## Overview

Draws the individual with [`forest_figure`](forest_figure.md), after checking that its structure tree is an arborescence. Used by `as_forest`.

## Pseudocode

```text
assert structure tree is an arborescence           # [1]
return forest_figure(G, node colors, zoom)         # [2]
```

## Implementation

```python
def _draw_forest(self, zoom: float) -> Any:
    # [step 1]
    # paranoia check
    assert nx.is_arborescence(self.structure_tree), f"{PARANOIA_SYSTEM_ERROR}: Structure tree is not a tree!?"
    # [step 2]
    # colors come from the class of each element
    return forest_figure(self.G, get_node_color_dict(self.G), zoom)
```
