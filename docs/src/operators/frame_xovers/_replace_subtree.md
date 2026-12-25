# _replace_subtree

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/frame_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/frame_xovers.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:28 |

## Overview

Replaces the subtree of a node with a copy of a subtree of the donor, in place. The copy takes the place of the old subtree among the siblings, with the packed trees of its frame parameters ([`_copy_subtrees`](../xover_tools/_copy_subtrees.md)) and the trees that its global references need ([`_copy_global_targets`](../xover_tools/_copy_global_targets.md)). The local references of the new root point to the sibling at the same offset they had in the donor, if there is one. A reference from outside into the old subtree reaches the node in the same preorder position of the new one, if it is of the same class (so the references to the old root reach the new root, or a call the first macro of the new procedure). Every reference without a legal target then gets a new one ([`_repair_references`](../xover_tools/_repair_references.md)), which raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if it cannot.

## Pseudocode

```text
parent, siblings, position ← of node                                     # [1]
referrers ← LINK edges from outside into the old subtree                 # [2]
remove the old subtree                                                   # [3]
root ← copy of the donor subtree (with its packed trees); new ← its preorder   # [4]
copy the trees needed by its global references                           # [4]
link parent → root; siblings[position] ← root; keep the other new trees last   # [5]
set the order of the successors of the parent                            # [5]
for each offset: the local reference of root ← sibling at position+offset, or ∅   # [6]
for each referrer: if the node in the same position has the same class: retarget   # [7]
_repair_references(G)                                                    # [8]
```

## Implementation

```python
def _replace_subtree(G, node, donor, donor_node, offsets) -> None:
    # [step 1]
    parent = get_predecessor(NodeReference(G, node))
    siblings = _children(G, parent)
    position = siblings.index(node)
    # [step 2]
    # the references from outside into the old subtree, with the preorder
    # position of their target in it
    old = _subtree(G, node)
    position_of = {n: i for i, n in enumerate(old)}
    referrers = [
        (u, k, position_of[v], type(G.nodes[v]['_selement']))
        for v in old
        for u, _, k, t in G.in_edges(v, keys=True, data='_type')
        if t == LINK and u not in position_of
    ]
    # [step 3]
    remove_nodes(G, old)
    # [step 4]
    copies: dict[int, int] = dict()
    (root,) = _copy_subtrees(donor, [donor_node], G, copies=copies)
    # the copy is made in preorder, so the nodes correspond by position
    new = _subtree(G, root)
    _copy_global_targets(donor, _subtree(donor, donor_node), G, new, copies)
    # [step 5]
    # the phenotype follows the order of the edges; if the parent is node zero,
    # the trees copied above hang from it too, and stay last, in the order of their creation
    G.add_edge(parent, root, _type=FRAMEWORK)
    siblings[position] = root
    placed = set(siblings)
    siblings += [c for c in _children(G, parent) if c not in placed]
    set_successors_order(NodeReference(G, parent), siblings)
    # [step 6]
    for key, offset in offsets.items():
        target = position + offset
        G.nodes[root][key].value = siblings[target] if 0 <= target < len(siblings) else None
    # [step 7]
    for u, k, index, element in referrers:
        if u in G and index < len(new) and type(G.nodes[new[index]]['_selement']) is element:
            references = [p.reference for p in G.nodes[u].values() if isinstance(p, ParameterABC)]
            (reference,) = [r for r in references if r is not None and r.key == k]
            reference.value = new[index]
    # [step 8]
    _repair_references(G)
```
