> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _global_reference

Private function decorated with `@functools.lru_cache(maxsize=None, typed=True)`, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Creates the class of a global reference: a structural parameter whose target is a macro anywhere in the genome inside a frame of type `target_frame` (e.g., a call to a subroutine). With `first_macro`, only the first macro of each such frame can be a target. When no suitable target exists, or with a probability given by `creative_zeal`, a mutation creates one: by growing a bunch inside the target frame, or by unrolling a new instance of the target frame hung from `NODE_ZERO`. The typed cache returns the same class for equal arguments of the same types: an integer zeal of `1` (one creation slot) and a float zeal of `1.0` (always create) give two classes; before 17-Dec-2026, an untyped `@functools.cache` returned the first class created for both.

## Pseudocode

```text
class T(ParameterStructuralABC):
    get_potential_targets(Tr):                                                  # (1)
        provide_tags(G, '_path', '_typepath', force = True)                     # (1)
        C ← [(n, typepath(n)) | n macro in Tr, target_frame ∈ typepath(n), not _invalid_target]  # (1)
        if first_macro: keep, for each target frame instance, its first macro   # (2)
        return the nodes of C                                                   # (2)
    mutate(s):
        assert fastened                                                         # (3)
        P ← get_potential_targets(get_structure(G))                             # (3)
        if value ∈ P: remove value from P                                       # (3)
            if P = ∅ and creative_zeal = 0: fail                                # (3)
        if P = ∅ and creative_zeal > 0: P ← [None]                              # (4)
        else if creative_zeal is an int: P += [None] × creative_zeal            # (4)
        else if boolean(p_true = creative_zeal): P ← [None]                     # (4)
        t ← choice(P) if P else None                                            # (5)
        if t is None:                                                           # (6)
            B ← [n | not first_macro, target_frame ∈ typepath(n), n is a MacroBunch that can grow]  # (6)
            if B ≠ ∅:                                                           # (7)
                b ← choice(B);  m ← unroll_selement(choice(b.POOL), G)          # (7)
                add FRAMEWORK edge b → m                                        # (7)
                insert m at position random_int(0, len + 1) among b's children  # (7)
                initialize_subtree(m)                                           # (7)
                t ← m                                                           # (7)
            else:                                                               # (8)
                r ← unroll_selement(target_frame, G)                            # (8)
                add FRAMEWORK edge NODE_ZERO → r;  initialize_subtree(r)        # (8)
                N ← new potential targets not in P, without the current value   # (8)
                if N ≠ ∅: t ← choice(N)                                         # (8)
        if t is None: fail                                                      # (9)
        value ← t                                                               # (9)
        remove the weakly connected components without NODE_ZERO               # (10)
name T "GlobalReference['name']" or 'GlobalReference[class]'                    # (11)
return T                                                                        # (11)
```

`fail` raises `ByronOperatorFailure`.

## Steps

1. `get_potential_targets` recomputes the `_path` and `_typepath` tags of every node, then keeps the macros of the structure tree that have the target frame among the classes on their path and are not marked as `_invalid_target` (text macros created from strings are).
2. With `first_macro`, it maps each candidate to the instance of the target frame above it and keeps only the first candidate for each instance, in the order of the tree's nodes (node-id order).
3. `mutate` checks that the parameter is fastened, computes the candidates, and removes the current target, so that a mutation always changes something. If the current target was the only candidate and the zeal is 0, it raises `ByronOperatorFailure`: the reference cannot change without creating a target, which zeal 0 forbids. Before 18-Dec-2026 it created one anyway (M17).
4. Decide whether to create a new target: if there are no candidates and the zeal is positive, creation is forced; an integer zeal adds that many "creation slots" to the candidates; a fractional zeal forces creation with that probability. When there are no candidates at all and the reference has no legal target, e.g., at initialization or after its target was removed, creation happens even with zeal 0, since the reference must have a target.
5. Draw the target uniformly among the candidates; `strength` is not used.
6. To create a target, first look for bunches inside the target frame that can still grow (only without `first_macro`, since a new macro in a bunch is never the first one of its frame).
7. If there are any, pick one, unroll a random macro of its pool, attach it, insert it at a random position among the bunch's children, the last one included (until 17-Dec-2026 never last, known bug L13), and initialize it there, so that its local references see their true siblings. The phenotype follows that position; before 18-Dec-2026 it listed the children by node id, and the macro, initialized before being moved, was always written last (H5). The new macro is the target.
8. Otherwise, unroll a new instance of the target frame, hang it from `NODE_ZERO`, initialize it (which may in turn create further targets), and choose the target among the candidates that did not exist before.
9. If no target was found, fail; otherwise set the value, which adds the `LINK` edge.
10. Remove from the genome every weakly connected component that does not contain `NODE_ZERO`, e.g., subtrees left unreferenced by the change of target, with `remove_nodes`, the nodes of each component in sorted order, so that the shared values they own pass to other instances in a reproducible order.
11. Name the class after the target frame and return it. Unlike local references, global reference classes are not added to `SE_DIRECTORY`.
