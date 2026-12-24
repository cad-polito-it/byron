# _choose_pair

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/macro_bunch_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/macro_bunch_xovers.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Draws a pair of compatible macro bunches, one in each genome. Two bunches are compatible if they have the same context ([`_context`](../xover_tools/_context.md)) and `accept` takes their numbers of macros and their legal range of sizes (the context ends with the class of the bunch, so the two bunches have the same range). The pairs are listed in the preorder of the two genomes and one is drawn uniformly. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) ("No compatible pair of macro bunches") if there is none. Used by [`_crossover`](_crossover.md).

## Pseudocode

```text
describe(G) ← [(bunch, context, number of children)] for each macro bunch in preorder   # [1]
pairs ← [(b1, b2) | contexts equal and accept(n1, n2, size of b1)]                      # [2]
if none: fail                                                                           # [3]
return a uniformly random pair                                                          # [4]
```

## Implementation

```python
def _choose_pair(
    G1: nx.MultiDiGraph,
    G2: nx.MultiDiGraph,
    limit_context: int | None,
    accept: Callable[[int, int, tuple[int, int]], bool],
) -> tuple[int, int]:
    # [step 1]
    def describe(G: nx.MultiDiGraph) -> list[tuple[int, tuple[type, ...], int]]:
        return [(b, _context(G, b, limit_context), len(_children(G, b))) for b in select_nodes(G, element=MacroBunch)]

    # [step 2]
    pairs = [
        (b1, b2)
        for b1, c1, n1 in describe(G1)
        for b2, c2, n2 in describe(G2)
        if c1 == c2 and accept(n1, n2, _size(G1, b1))
    ]
    # [step 3]
    if not pairs:
        raise ByronOperatorFailure("No compatible pair of macro bunches")
    # [step 4]
    return rrandom.choice(pairs)
```
