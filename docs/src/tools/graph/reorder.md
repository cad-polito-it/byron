# reorder

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 20-Dec-2026 11:35:58 |
| **Commit** | [`cba49b4`](https://github.com/cad-polito-it/byron/commit/cba49b497dced24ed1feae3319ef4f47ddf2f112) *feat(framework)!: cast strings to Auto# macros, default first_macro by target* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Sorts the children of every node of the structure tree by the extra parameter `_order` of their own element (e.g., [`byron.f.macro('nop', _order=1)`](../../framework/macro/macro.md), or [`byron.f.sequence([...], _order=1)`](../../framework/framework/sequence.md) on a frame); the values inherited from the ancestors and the defaults are ignored. The sort is stable: children with an `_order` come first, in increasing order; children without one come after; ties keep their order. The genome is changed in place.

The `_order` values are not checked: values that cannot be compared, such as `'A'` and `(2, 3)`, make `sorted` raise `TypeError`. The order of the children of a [`FrameSequence`](../../classes/frame/FrameSequence.md) and the direction of local references are not checked either, so `_order` values on those elements can give individuals the grammar would not generate (the `@genetic_operator` wrapper drops those that are invalid).

## Pseudocode

```text
stack ← [NODE_ZERO]                                                              # [1]
while stack ≠ ∅:                                                                 # [2]
    node ← pop; children ← get_successors(node)                                  # [2]
    if |children| > 1:                                                           # [3]
        new_order ← children with an _order, sorted by it, then those without      # [3]
        if new_order ≠ children: set_successors_order(node, new_order)           # [4]
    push the children                                                            # [5]
```

## Implementation

```python
def reorder(G: nx.MultiDiGraph) -> None:
    # [step 1]
    # an explicit stack instead of recursion: deep trees do not hit the
    # recursion limit, and the order of the visit does not matter
    stack: list[int] = [NODE_ZERO]
    # [step 2]
    while stack:
        ref = NodeReference(G, stack.pop())
        children = get_successors(ref)
        if len(children) > 1:
            # [step 3]
            # `sorted` is stable; `None` is kept out of the comparisons
            order_value = {c: G.nodes[c]['_selement'].EXTRA_PARAMETERS.get('_order') for c in children}
            first = sorted((c for c in children if order_value[c] is not None), key=order_value.get)
            last = [c for c in children if order_value[c] is None]
            new_order = first + last
            # [step 4]
            if new_order != list(children):
                set_successors_order(ref, new_order)
        # [step 5]
        stack.extend(children)
```
