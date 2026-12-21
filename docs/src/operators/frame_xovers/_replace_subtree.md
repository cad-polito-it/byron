# _replace_subtree

Private function, defined in `src/byron/operators/frame_xovers.py`.

## Overview

Replaces, in place, the subtree of a node with a copy of a subtree of the donor. The copy takes the place of the old subtree among the siblings, and the phenotype follows the order of the edges, so the following siblings are not renumbered. The copy carries the packed trees of its frame parameters (`_copy_subtrees`) and the trees that its global references need (`_copy_global_targets`), such as the procedures it calls. The local references of the new root point to the sibling at the same offset they had in the donor (`_root_offsets`), if there is one. A reference from outside into the old subtree reaches the node in the same preorder position of the new one, if it is of the same class: the references to the old root reach the new root, and a call to the first macro of a swapped procedure reaches the first macro of the new one. Finally, every reference without a legal target gets a new one (`_repair_references`), which aborts if there is none. Used by the genetic operators `swap_frame_*`, through `_swap_frame`.

## Pseudocode

```text
parent ← predecessor(node); siblings ← _children(G, parent)             # (1)
position ← index of node in siblings                                    # (1)
old ← _subtree(G, node)                                                 # (2)
referrers ← [(u, k, index of v in old, type of v)                       # (2)
             for v in old for LINK edges u → v (key k) if u ∉ old]      # (2)
remove_nodes(G, old)                                                    # (3)
root ← _copy_subtrees(donor, [donor_node], G)                           # (4)
new ← _subtree(G, root)                                                 # (4)
_copy_global_targets(donor, _subtree(donor, donor_node), G, new)        # (4)
add the FRAMEWORK edge parent → root                                    # (5)
siblings[position] ← root                                               # (5)
siblings += the children of parent not in siblings                      # (5)
set_successors_order(parent, siblings)                                  # (5)
for (k, offset) in offsets:                                             # (6)
    t ← position + offset                                               # (6)
    root.k ← siblings[t] if 0 ≤ t < |siblings| else None                # (6)
for (u, k, i, cls) in referrers:                                        # (7)
    if u ∈ G and i < |new| and type of new[i] is cls: u.k ← new[i]      # (7)
_repair_references(G)                                                   # (8)
```

## Steps

1. Find the parent of the node, its siblings in order, and its position among them.
2. Record the references from outside into the old subtree: the referring node, the key of its parameter, the preorder position of the target in the old subtree, and the class of the target.
3. Remove the old subtree.
4. Copy the subtree of the donor into `G`, with the packed trees of its frame parameters, then the trees hung from node zero that its global references need. The copy is made in preorder, so the copied nodes correspond to those of the donor by position.
5. Hang the copy from the parent and put it in the place of the old subtree. If the parent is node zero, the trees copied in step 4 hang from it too, and stay last, in the order of their creation.
6. Point each local reference of the new root to the sibling at the offset it had in the donor; without such a sibling, leave it unset, for step 8.
7. Point each recorded reference whose node is still in `G` to the node in the same position of the new subtree, if there is one of the same class.
8. Give a new target to every reference left without a legal one, or abort.
