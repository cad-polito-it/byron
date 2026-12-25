# _change_frame_form

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Gives another form to an alternative of frames, including the rules made by [`bnf`](../../framework/bnf/bnf.md): the subtree of the current form is replaced by a new random one, of a form drawn uniformly among the others. The new subtree is nested in the same frames as far as `DEPTH_LIMIT` is concerned, so a recursive rule respects its limit. The references into the old subtree are left without a target, and the caller then calls [`_repair_references`](_repair_references.md). Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if there is no other form, or if the new subtree would be nested too deep. Used by the genetic operator [`frame_alternative_mutation`](../mutations/frame_alternative_mutation.md), and by the frame parameters ([`_mutate_packed_tree`](../../framework/parameter_structural_global/_mutate_packed_tree.md)).

## Pseudocode

```text
options ← the forms but the current one; if none: fail           # [1]
depths ← instances of frames with DEPTH_LIMIT from the node up   # [2]
remove the subtree of the current form                           # [3]
unroll a random option in its place, and initialize it           # [4]
```

## Implementation

```python
def _change_frame_form(G: nx.MultiDiGraph, node: int) -> None:
    # [step 1]
    options = _other_frame_forms(G, node)
    if not options:
        raise ByronOperatorFailure("No other form for an alternative of frames")

    # [step 2]
    # the frames from the node up to the root of its tree, both included,
    # enclose the new subtree
    depths = dict()
    ancestor = node
    while ancestor != NODE_ZERO:
        frame = type(G.nodes[ancestor]['_selement'])
        if frame.DEPTH_LIMIT is not None:
            depths[frame] = depths.get(frame, 0) + 1
        ancestor = get_predecessor(NodeReference(G, ancestor))

    # [step 3]
    (child,) = _children(G, node)
    remove_nodes(G, _subtree(G, child))
    # [step 4]
    new_child = unroll_selement(rrandom.choice(options), G, depths)
    G.add_edge(node, new_child.node, _type=FRAMEWORK)
    initialize_subtree(new_child)
```
