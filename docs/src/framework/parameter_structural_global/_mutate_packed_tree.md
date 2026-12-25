# _mutate_packed_tree

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 18-Dec-2026 10:48:25 |
| **Commit** | [`6d842ca`](https://github.com/cad-polito-it/byron/commit/6d842cac01edba6d45c2a819e02abf475a050cf3) *feat(framework): mutate the tree of a frame parameter by strength (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Applies one step of the partial mutation of a frame parameter. The step is drawn uniformly among those the tree allows: a macro mutates one of its parameters with the given strength ([`_mutate_one`](_mutate_one.md)); an alternative of macros with more than one form takes another one in its node ([`change_macro_form`](../../operators/graph_tools/change_macro_form.md)); an alternative of frames with more than one form replaces its subtree with a new random one ([`_change_frame_form`](../../operators/xover_tools/_change_frame_form.md)). An alternative of macros whose form has parameters thus counts twice. After a change of form, the references left without a legal target get a new one ([`_repair_references`](../../operators/xover_tools/_repair_references.md)). Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if nothing can change or if the new subtree would be nested too deep.

## Pseudocode

```text
candidates ← for each node of the tree:                          # [1]
    change_macro_form, for each alternative of macros with other forms   # [1]
    _mutate_one, if the node has parameters                      # [1]
    _change_frame_form, if it is an alternative of frames with other forms   # [1]
if none: fail                                                    # [2]
run a random candidate                                           # [3]
if it changed a form: repair the references                      # [4]
```

## Implementation

```python
def _mutate_packed_tree(G: nx.MultiDiGraph, root: int, strength: float) -> None:
    # [step 1]
    candidates: list[partial[None]] = list()
    for node in _subtree(G, root):
        parameters = [p for p in G.nodes[node].values() if isinstance(p, ParameterABC)]
        # NOTE[CC]: the alternatives of macros are single nodes, which may have
        # parameters too: they can change in two ways (25-dec-2026)
        for alternative in _macro_alternatives(G, node):
            candidates.append(partial(change_macro_form, NodeReference(G, node), alternative))
        if parameters:
            candidates.append(partial(_mutate_one, parameters, strength))
        elif _other_frame_forms(G, node):
            candidates.append(partial(_change_frame_form, G, node))
    # [step 2]
    if not candidates:
        raise ByronOperatorFailure("Nothing to mutate in the packed tree")

    # [step 3]
    step = rrandom.choice(candidates)
    step()
    # [step 4]
    if step.func is not _mutate_one:  # a new form may break the references
        _repair_references(G)
```
