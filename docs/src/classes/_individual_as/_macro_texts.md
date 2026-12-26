# _macro_texts

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 26-Dec-2026 12:23:50 |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 12:23:50 |

## Overview

Returns the text (safe dump) of every macro of an individual, by node, `NODE_ZERO` included. Used by [`_draw_forest`](_draw_forest.md) and [`_draw_lgp`](_draw_lgp.md) to label the macros. It dumps the individual first, so that the counters show the numbers of the phenotype.

## Pseudocode

```text
individual.create_phenotype(real_nodes=True)   # numbers the counters                  # [1]
return {n: safe_dump(n) for macros n, NODE_ZERO included}   # [2]
```

## Implementation

```python
def _macro_texts(individual: Any) -> dict[int, str]:
    # [step 1]
    individual.create_phenotype(real_nodes=True)
    # [step 2]
    return {
        n: NodeView(NodeReference(individual.genome, n)).safe_dump
        for n in select_nodes(individual.G, kind=MACRO, include_zero=True, order='genome')
    }
```
