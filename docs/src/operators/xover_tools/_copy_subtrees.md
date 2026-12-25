# _copy_subtrees

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | 25-Dec-2026 14:39:08 |
| **Commit** | [`f5cb4ca`](https://github.com/cad-polito-it/byron/commit/f5cb4ca7b3dc9e1badb1d80ceface7455c5d0ad5) *feat(framework)!: type alternatives by their members, add the + notation (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:28 |

## Overview

Copies some subtrees of the donor genome `G2` into `G1` (which may be `G2` itself) and returns the new roots, not linked to any node. New nodes are created in preorder, and the children of each node are linked in the order of the donor, which is the order of the phenotype. Elements, with the current form of an alternative of macros, and plain parameters are copied; shared parameters are bound to `G1` (the first in `G1` takes the state of the donor's, through `to_json` and `from_json`: value, standard deviation of a float, form of an alternative); structural parameters, and those that are the form of an alternative, are rebuilt, fastened to the new nodes, and point to the copy of their target if it was copied too, otherwise they stay unset. Derived tags such as `_path` are not copied.

With `copy_packed` (the default), the packed tree of a frame parameter of the copy is copied too, recursively, hung from `NODE_ZERO` of `G1`, and the parameter points to it; each tree is copied once (`copies` maps donor roots to new roots, and is shared among calls), so frame parameters that share a tree in `G2` share its copy. It is off when copying inside one genome, where the copy may share the trees of the original ([`_copy_packed_tree`](../../framework/parameter_structural_global/_copy_packed_tree.md)). Used by the crossovers and by `_copy_packed_tree`.

## Pseudocode

```text
old_nodes ← preorder nodes of all the subtrees; mapping ← {old: new Node}   # [1]
for each old node: copy the element class, plain and shared parameters,     # [2]
    rebuild structural parameters and alternatives (remember the targets)   # [2]
link the copies with FRAMEWORK edges, in the donor's order                  # [3]
fasten them; set those whose target was copied         # [4]
if copy_packed: for each frame parameter whose tree was not copied:         # [5]
    copy that tree once (recursively), hang it from NODE_ZERO, point to it  # [5]
return the new roots                                                        # [6]
```

## Implementation

```python
def _copy_subtrees(
    G2: nx.MultiDiGraph,
    roots: Sequence[int],
    G1: nx.MultiDiGraph,
    *,
    copy_packed: bool = True,
    copies: dict[int, int] | None = None,
) -> list[int]:
    # [step 1]
    old_nodes = [n for r in roots for n in _subtree(G2, r)]
    mapping = {old: Node() for old in old_nodes}
    references = list()
    # [step 2]
    for old in old_nodes:
        new = mapping[old]
        G1.add_node(new)
        for key, value in G2.nodes[old].items():
            if key == '_selement':
                G1.nodes[new][key] = value.__class__()
                if isinstance(value, MacroAlternative):
                    G1.nodes[new][key].form_path = value.form_path
            elif isinstance(value, (ParameterStructuralABC, ParameterAlternative)):
                # NOTE[CC]: an alternative is fastened too, as its form may be
                # a reference; only a reference has a target, while the value
                # of another form may equal a node by chance (25-dec-2026)
                param = value.unfastened_copy()
                G1.nodes[new][key] = param
                references.append((new, param, None if value.reference is None else value.value))
            elif isinstance(value, ParameterSharedABC):
                G1.nodes[new][key] = value.__class__()
                G1.nodes[new][key].bind(G1)
                if G1.nodes[new][key].is_owner:  # the first in G1: the donor's value
                    # NOTE[CC]: fix, only the value was copied, so the sigma of
                    # a shared float, the symbols of a shared array and the
                    # form of a shared alternative were lost (25-dec-2026)
                    G1.nodes[new][key].from_json(value.to_json())
            elif key == '_type' or isinstance(value, ParameterABC):
                G1.nodes[new][key] = deepcopy(value)
    # [step 3]
    for old in old_nodes:
        for child in _children(G2, old):
            G1.add_edge(mapping[old], mapping[child], _type=FRAMEWORK)
    # [step 4]
    for node, param, target in references:
        param.fasten(NodeReference(G1, node))
        if target in mapping:
            param.value = mapping[target]
    # [step 5]
    if copy_packed:
        copies = dict() if copies is None else copies
        for node, param, target in references:
            if not isinstance(param, ParameterFrameABC) or target is None or target in mapping:
                continue
            if target not in copies:
                # a packed tree never reaches its own frame parameter, so the
                # recursion ends
                (copies[target],) = _copy_subtrees(G2, [target], G1, copies=copies)
                G1.add_edge(NODE_ZERO, copies[target], _type=FRAMEWORK)
            param.value = copies[target]
    # [step 6]
    return [mapping[r] for r in roots]
```
