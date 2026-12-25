# change_macro_form

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/graph_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/graph_tools.py) |
| **Code time** | 25-Dec-2026 14:39:08 |
| **Commit** | [`f5cb4ca`](https://github.com/cad-polito-it/byron/commit/f5cb4ca7b3dc9e1badb1d80ceface7455c5d0ad5) *feat(framework)!: type alternatives by their members, add the + notation (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:28 |

## Overview

Gives another form to an alternative of macros, in its node: `alternative` is the element of the node, or an alternative nested in its forms. The new form is drawn uniformly among the others, and its parameters, with random values, replace those of the old one. The node keeps its id and its place, so the references to it stay; some may not accept the new form as a target, and the caller then calls [`_repair_references`](../xover_tools/_repair_references.md). Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if there is no other form, or if a new reference has no target. Used by the genetic operator [`macro_alternative_mutation`](../mutations/macro_alternative_mutation.md), and by the frame parameters ([`_mutate_packed_tree`](../../framework/parameter_structural_global/_mutate_packed_tree.md)).

## Pseudocode

```text
assert alternative is in the node                                # [1]
others ← the forms but the current one; if none: fail            # [2]
for each parameter of the node:                                  # [3]
    if reference: remove its LINK edge                           # [3]
    remove the parameter; if shared: pass its ownership on       # [3]
_draw_form(alternative, others)                                  # [4]
add the parameters of the new form, fasten and initialize them   # [5]
```

## Implementation

```python
def change_macro_form(node_reference: NodeReference, alternative: MacroAlternative) -> None:
    # [step 1]
    G, node = node_reference.graph, node_reference.node
    attributes = G.nodes[node]
    assert any(alternative is face for face in attributes['_selement'].faces), (
        f"{PARANOIA_VALUE_ERROR}: {alternative!r} is not in node {node}"
    )
    # [step 2]
    others = [a for a in alternative.ALTERNATIVES if a is not type(alternative.form)]
    if not others:
        raise ByronOperatorFailure("No other form for an alternative of macros")

    # [step 3]
    # take away the old parameters, with their edges and their ownerships
    for key in [k for k, p in attributes.items() if isinstance(p, ParameterABC)]:
        if attributes[key].reference is not None:
            attributes[key].reference.value = None
        parameter = attributes.pop(key)
        if isinstance(parameter, ParameterSharedABC):
            parameter.pass_ownership(G)

    # [step 4]
    _draw_form(alternative, others)
    # [step 5]
    _add_parameters(G, node)
    fasten_subtree_parameters(node_reference)
    initialize_subtree(node_reference)
```
