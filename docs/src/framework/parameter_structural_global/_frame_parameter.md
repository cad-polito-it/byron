> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _frame_parameter

Private function decorated with `@functools.lru_cache(maxsize=None, typed=True)`, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Creates the class of a frame parameter, a `ParameterFrameABC` whose target is the root of a packed tree: a tree hung from `NODE_ZERO`, an instance of `target_frame`, that `Individual.dump` writes inside the macros of the frame parameters that reference it. Several frame parameters may share a packed tree. When it gets its first target, the parameter shares an existing tree or creates a new one, as a global reference does. A mutation with strength 1 gives it a new random tree, one with strength 0 changes nothing, and one in between changes a copy of the tree in a random number of steps; the zeal decides whether the other parameters sharing the old tree get the new one too. The text of a packed tree never includes itself: a parameter never targets a tree that reaches its own node. The typed cache returns the same class for equal arguments, of the same types.

## Pseudocode

```text
class T(ParameterFrameABC):
    TARGET_FRAME, CREATIVE_ZEAL, STRIP ← target_frame, creative_zeal, strip         # (1)
    get_potential_targets(Tr):                                                      # (2)
        V ← _packing_view(G)                                                        # (2)
        return [r child of NODE_ZERO in Tr | type of r = target_frame,              # (2)
                r has an incoming LINK edge, node not reachable from r in V]        # (2)
    mutate(s):
        assert fastened                                                             # (3)
        k ← 0                                                                       # (3)
        if value is not None and s < 1:                                             # (3)
            while s > 0 and rand() < s: k ← k + 1                                   # (3)
            if k = 0: return                                                        # (3)
        if value is None:                                                           # (4)
            t ← _draw(get_potential_targets(get_structure(G)), creative_zeal)       # (4)
            if t is not None: value ← t;  return                                    # (4)
            F ← [self]                                                              # (4)
        else:                                                                       # (5)
            O ← [other frame parameters p of G | p.value = value]                   # (5)
            F ← [self] + O if O ≠ ∅ and _draw([True], creative_zeal) else [self]    # (5)
        if k > 0:                                                                   # (9)
            r ← _copy_packed_tree(G, value);  add FRAMEWORK edge NODE_ZERO → r      # (9)
            for p in F: p.value ← r                                                 # (9)
            repeat k times: _mutate_packed_tree(G, r, s)                            # (9)
            return                                                                  # (9)
        r ← unroll_selement(target_frame, G);  add FRAMEWORK edge NODE_ZERO → r     # (6)
        for p in F: p.value ← r                                                     # (6)
        initialize_subtree(r)                                                       # (7)
name T "FrameParameter['name']" or 'FrameParameter[class]'                          # (8)
return T                                                                            # (8)
```

## Steps

1. Store the arguments as class attributes: `Individual.dump` reads `STRIP`, and `byron.f.signature` all three. A callable `strip` is stored as a `staticmethod`, or a function would be bound to the parameter when read through it.
2. `get_potential_targets` lists the packed trees that the parameter may target: the trees under `NODE_ZERO` whose root is an instance of the target frame (compared with `==`, so that a name works), that some frame parameter already references (so the body and the subroutines of global references are never taken), and from which the node of the parameter cannot be reached along `_packing_view`, since that would make the text of the tree include itself. The crossovers use it, through `_has_legal_target`, to tell whether a target is still legal.
3. `mutate` checks that the parameter is fastened. With a target and a `strength` below 1, it draws the number of steps of a partial mutation, adding one while a random float is below `strength`: none with a `strength` of 0, one or more with probability `strength`. Without steps, the tree is left as it is, and `generic_parameter_mutation` fails, since the value did not change. A `strength` of 1, or more, skips this and replaces the tree. Before 18-Dec-2026 `strength` was not used, and every mutation replaced the tree.
4. Without a target (a new parameter, or one whose target was removed by a crossover), draw between the trees it may share and a new one, as a global reference does: with no tree to share, a new one is always created.
5. With a target, the mutation brings a new tree, either random or a changed copy. If other frame parameters share the old tree, `_draw` decides, with the zeal, whether they get the new tree too (all change together) or only this parameter does.
6. Unroll a new instance of the frame, hang it from `NODE_ZERO`, and point the chosen parameters to it. The tree is linked before it is initialized, so that its own frame parameters see that it reaches them, and never choose a tree that would contain them (e.g., the tree of this very parameter).
7. Give a random initial value to the parameters of the new tree, which may in turn share or create further trees. An old tree that nobody references any more stays under `NODE_ZERO` until `Individual.discard_useless_components` removes it.
8. Name the class after the target frame and return it. Like global reference classes, it is not added to `SE_DIRECTORY`.
9. A partial mutation copies the tree (`_copy_packed_tree`), hangs the copy from `NODE_ZERO`, points the chosen parameters to it, and changes it with `_mutate_packed_tree`, once per step. The tree is copied rather than changed in place, so that the value of the parameter changes, and so that the parameters that share the old tree and are not chosen keep it as it is. A step may raise `ByronOperatorFailure`, if a new subtree is nested too deep, and the operator is then aborted. The old tree stays under `NODE_ZERO` until `Individual.discard_useless_components` removes it.
