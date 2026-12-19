> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _content

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Describes what some subtrees hold, to tell whether the part a crossover removes equals the part it copies, in which case the offspring would equal a parent. For each node, in preorder: the type of its selement, its number of children, and its parameters, sorted by name. A plain parameter is described by the `repr` of its value; a reference by the position of its target among the nodes of the subtrees, or as external. A frame parameter whose packed tree is not among the nodes is described by the content of that tree, recursively, since `_copy_subtrees` copies the tree with the macro: two macros that differ only in their expressions are different (added on 18-Dec-2026, with the fix of known bug M19).

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover` and `swap_selement`, directly or through other helpers.

## Pseudocode

```text
nodes ← the nodes of the subtrees of roots, in preorder                    # (1)
position ← {n: index of n in nodes}                                        # (1)
for each node n in nodes:                                                  # (2)
    for each parameter (key, p) of n, sorted by key:                      # (3)
        frame parameter with a tree outside nodes: ('packed', _content of the tree)  # (3)
        describe p by position[p.value] (or 'external') if structural,    # (3)
        otherwise by repr(p.value)                                        # (3)
    describe n by (type of selement, number of children, parameters)      # (4)
return the descriptions                                                    # (5)
```

## Steps

1. List the nodes of all the subtrees, and number them.
2. Visit each node.
3. Describe its parameters: a frame parameter whose tree lies outside the subtrees by the content of that tree; a reference by the relative position of its target, so that two copies of the same subtree compare equal; any other parameter by its value.
4. Describe the node.
5. Return the list of descriptions.
