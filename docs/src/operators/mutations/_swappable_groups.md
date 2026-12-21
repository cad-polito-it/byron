# _swappable_groups

Private function, defined in `src/byron/operators/mutations.py`.

## Overview

Returns the groups of positions of the children of a frame that may trade places. In a `FrameBunch`, all the positions form one group, if there are at least two children, since any child of a bunch may take the place of another. In a `FrameSequence`, the positions of each class that holds at least two children form a group, in the order of their first child, since the grammar fixes the class at each position of a sequence; the children may be frames or macros. Any other node, such as a `FrameAlternative`, with a single child, or a `MacroBunch`, whose macros `shuffle_macrobunch` handles, has no group. Used by the genetic operator `shuffle_frame`, directly or through `_has_swappable_children`.

## Pseudocode

```text
children ← successors(node);  e ← the selement of node                 # (1)
if e is a FrameBunch: return [all positions] if |children| ≥ 2 else [] # (2)
if e is not a FrameSequence: return []                                 # (3)
groups ← positions of children, grouped by class, in order             # (4)
return [g ∈ groups | |g| ≥ 2]                                          # (4)
```

## Steps

1. Read the ordered children of the node and its element.
2. In a frame bunch, return a single group with every position, or none with fewer than two children.
3. In any node but a frame sequence, return no group.
4. In a frame sequence, group the positions of the children by the class of their element, keeping the order of first appearance, and return the groups with at least two positions.
