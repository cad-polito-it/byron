# _genome_lgp_columns

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 21-Dec-2026 12:17:15 |
| **Commit** | [`8394282`](https://github.com/cad-polito-it/byron/commit/8394282835a1ac6dddeb7626d975030927ea4dd5) *feat(tools)!: add a generic selector of genome nodes* |
| **Doc time** | 25-Dec-2026 18:44:14 |

## Overview

Computes the layout of the LGP figure from a genome alone: one column per tree hung from `NODE_ZERO` (macros in depth-first preorder; trees without macros give no column), and the list of references as `(source, target)` pairs of macros. A reference to a frame becomes a reference to its first macro; it is dropped if the frame has no macro or if it would point to its own source. Repetitions are removed and the order of the `LINK` edges is kept. Used by [`_lgp_columns`](_lgp_columns.md) and [`lgp_figure`](lgp_figure.md).

## Pseudocode

```text
T ← syntactic tree of G                                         # [1]
columns ← [macros within head, for each child head of 0]        # [2]
columns ← non-empty columns                                     # [2]
links ← unique (u, first_macro(v)) for each LINK edge (u, v)    # [3]
return columns, [(u, v) ∈ links | v ≠ ∅ ∧ u ≠ v]                # [4]
```

## Implementation

```python
def _genome_lgp_columns(G):
    # [step 1]
    T = get_syntactic_tree(G)

    # [step 2]
    # one column per child of NODE_ZERO, in the order of the children
    columns = [list(select_nodes(G, kind=MACRO, within=head)) for _, head in T.edges(NODE_ZERO)]
    columns = [c for c in columns if c]

    # [step 3]
    # dict.fromkeys drops the repetitions and keeps the order
    links = dict.fromkeys((u, _get_first_macro(v, G)) for u, v, k in G.edges(data='_type') if k == LINK)
    # [step 4]
    return columns, [(u, v) for u, v in links if v is not None and u != v]
```
