# _mutate_packed_tree

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Applies one step of the partial mutation of a frame parameter. The step picks a node of the tree among the macros with parameters and the alternatives with more than one option. A macro mutates one of its parameters with the given strength. An alternative takes another option: the subtree of the old one is replaced by a new random one, nested in the same frames as far as `DEPTH_LIMIT` is concerned; the references left without a legal target get a new one ([`_repair_references`](../../operators/xover_tools/_repair_references.md)). Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no node can change or if the new subtree would be nested too deep.

## Pseudocode

```text
candidates ← macros with parameters, alternatives with other options    # [1]
if none: fail                                                           # [2]
node, options ← random choice                                           # [3]
if node is a macro: mutate a random parameter; return                   # [4]
depths ← instances of frames with DEPTH_LIMIT on the path root → node   # [5]
replace the child by a new random option, initialized                   # [6]
repair the references                                                   # [7]
```

## Implementation

```python
def _mutate_packed_tree(G, root, strength) -> None:
    # [step 1]
    candidates = list()
    for node in _subtree(G, root):
        selement = G.nodes[node]['_selement']
        parameters = [p for p in G.nodes[node].values() if isinstance(p, ParameterABC)]
        if parameters:
            candidates.append((node, parameters))
        elif isinstance(selement, FrameAlternative):
            (child,) = _children(G, node)
            options = [a for a in type(selement).ALTERNATIVES if a is not type(G.nodes[child]['_selement'])]
            if options:
                candidates.append((node, options))
    # [step 2]
    if not candidates:
        raise ByronOperatorFailure("Nothing to mutate in the packed tree")
    # [step 3]
    node, options = rrandom.choice(candidates)
    # [step 4]
    if G.nodes[node]['_type'] == MACRO:
        rrandom.choice(options).mutate(strength)
        return
    # [step 5]
    # the frames along the path from the root, including the node, enclose the
    # new subtree
    depths = dict()
    ancestor = node
    while True:
        frame = type(G.nodes[ancestor]['_selement'])
        if frame.DEPTH_LIMIT is not None:
            depths[frame] = depths.get(frame, 0) + 1
        if ancestor == root:
            break
        ancestor = get_predecessor(NodeReference(G, ancestor))
    # [step 6]
    (child,) = _children(G, node)
    remove_nodes(G, _subtree(G, child))
    new_child = unroll_selement(rrandom.choice(options), G, depths)
    G.add_edge(node, new_child.node, _type=FRAMEWORK)
    initialize_subtree(new_child)
    # [step 7]
    _repair_references(G)
```
