# _copy_global_targets

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Copies the trees that the global references of copied macros need. `new` are the copies in `G` of the macros `old` of the `donor`. A global reference of a copy whose target was not copied with it points, in the donor, either into the body (the tree of the top frame, which cannot be copied) or into another tree hung from `NODE_ZERO`, such as a procedure. That tree is copied under `NODE_ZERO` of `G`, once (`copies` maps donor roots to new roots), and the reference points to the copy of its target; references into the body stay unset, for [`_repair_references`](_repair_references.md).

## Pseudocode

```text
for (old_node, new_node) in zip(old, new):                              # [1]
    for each global reference of old_node with a target:                # [1]
        skip if the copy already has a target (copied together)         # [2]
        root ← the tree of the donor holding the target                 # [3]
        skip if root is the body (its element is the top frame)         # [3]
        if root not in copies: copy it, hang it from NODE_ZERO          # [4]
        point to the node of the copy at the same preorder position     # [5]
```

## Implementation

```python
def _copy_global_targets(donor, old, G, new, copies) -> None:
    # [step 1]
    for old_node, new_node in zip(old, new):
        for key, donor_param in donor.nodes[old_node].items():
            if not _is_global_reference(donor_param) or donor_param.value is None:
                continue
            param = G.nodes[new_node][key]
            # [step 2]
            if param.value is not None:  # its target was copied too
                continue
            # [step 3]
            root = _root(donor, donor_param.value)
            if type(donor.nodes[root]['_selement']) is donor.graph['top_frame']:
                continue
            # [step 4]
            if root not in copies:
                (copies[root],) = _copy_subtrees(donor, [root], G, copies=copies)
                G.add_edge(NODE_ZERO, copies[root], _type=FRAMEWORK)
            # [step 5]
            param.value = _subtree(G, copies[root])[_subtree(donor, root).index(donor_param.value)]
```
