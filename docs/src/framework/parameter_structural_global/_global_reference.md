# _global_reference

> **OUTDATED:** the code changed after this note was written. Run `/describe-function _global_reference` to update it.

Private function decorated with `@functools.lru_cache(maxsize=None, typed=True)`, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Creates the class of a global reference: a structural parameter, a `ParameterGlobalReferenceABC` (since 22-Dec-2026; before, a plain `ParameterStructuralABC`), whose target is a macro anywhere in the genome inside a frame of type `target_frame` (e.g., a call to a subroutine). With `first_macro`, only the first macro of each such frame can be a target; otherwise, any macro inside it. Every macro is a valid target, those cast from strings (`Auto#n`) too: since 20-Dec-2026 `first_macro` alone restricts the targets (before, macros cast from strings were marked `_invalid_target` and never targeted). The target may also be a macro class, or a name that a macro bunch holds in its pool: then every macro of that class is a candidate, and `first_macro` must not be true. `first_macro=None`, the default, stands for the default of the kind of target, resolved at use by the method `_first_macro`, since a name may name an element defined after the reference: true for a frame, meaningless (false) for a macro. When no suitable target exists, or with a probability given by `creative_zeal`, a mutation creates one. A new macro is added to a bunch of the individual that can hold it, and never hung from `NODE_ZERO`: without such a bunch, or if all are full, the mutation fails (since 19-Dec-2026; before, the macro became a tree of its own, outside any frame, written after the program). For a frame, the mutation grows a bunch inside the target frame, or unrolls a new instance of the target frame hung from `NODE_ZERO`. `scope` (since 20-Dec-2026) restricts the candidates, and the bunches where new targets are created, to the subtree of an enclosing frame, found by the method `_scope_instance`; a scoped reference never hangs a new instance from `NODE_ZERO`, which is outside any scope. The typed cache returns the same class for equal arguments of the same types: an integer zeal of `1` (one creation slot) and a float zeal of `1.0` (always create) give two classes; before 17-Dec-2026, an untyped `@functools.cache` returned the first class created for both.

## Pseudocode

```text
class T(ParameterGlobalReferenceABC):
    _first_macro():                                                             # (0)
        if first_macro is None: return _macro_target(target_frame) is None      # (0)
        return first_macro                                                      # (0)
    get_potential_targets(Tr):                                                  # (1)
        provide_tags(G, '_path', '_typepath', force = True)                     # (1)
        C ← select_nodes(G, element=Macro, within=target_frame, order='id')    # (1)
        S ← _scope_instance();  if S ≠ None: keep the c ∈ C within S              # (1, 12)
        if _first_macro(): keep, for each target frame instance,                # (2)
            its first macro in preorder                                         # (2)
        return the nodes of C                                                   # (2)
    mutate(s):
        assert fastened                                                         # (3)
        M ← _macro_target(target_frame)                                         # (3)
        assert M is None or not first_macro                                     # (3)
        P ← get_potential_targets(get_structure(G));  E ← set(P)                # (3)
        S ← _scope_instance()                                                   # (3, 12)
        if value ∈ P: remove value from P                                       # (3)
            if P = ∅ and creative_zeal = 0: fail                                # (3)
        if P = ∅ and creative_zeal > 0: P ← [None]                              # (4)
        else if creative_zeal is an int: P += [None] × creative_zeal            # (4)
        else if boolean(p_true = creative_zeal): P ← [None]                     # (4)
        t ← choice(P) if P else None                                            # (5)
        if t is None and M is not None:                                         # (6)
            H ← _host_nodes(G, M, S)                                            # (6)
            if H ≠ ∅: t ← _add_to_bunch(G, choice(H), M)                        # (6)
        else if t is None:                                                      # (7)
            B ← select_nodes(G, element=MacroBunch, growable=True, within=target_frame) if not _first_macro() else []  # (7)
            if S ≠ None: keep the b ∈ B within S                                 # (7)
            if B ≠ ∅:                                                           # (7)
                b ← choice(B);  t ← _add_to_bunch(G, b, choice(b.POOL))         # (7)
            else if S = None:                                                   # (8)
                r ← unroll_selement(target_frame, G)                            # (8)
                add FRAMEWORK edge NODE_ZERO → r;  initialize_subtree(r)        # (8)
                N ← new potential targets not in E, without the current value   # (8)
                if N ≠ ∅: t ← choice(N)                                         # (8)
        if t is None: fail                                                      # (9)
        value ← t                                                               # (9)
        remove the weakly connected components without NODE_ZERO               # (10)
name T "GlobalReference['name']" or 'GlobalReference[class]', with ' @scope'   # (11)
return T                                                                        # (11)
    _scope_instance():                                                          # (12)
        if scope is None: return None                                           # (12)
        A ← path(node of the reference)[-2:0:-1]                                # (12)
        if scope is an int: return A[min(scope, |A| - 1)] if A else None        # (12)
        return the first a ∈ A with class(a) = scope, else fail                 # (12)
```

`fail` raises `ByronOperatorFailure`.

## Steps

0. `_first_macro` resolves `first_macro`: `None` gives true if the target is a frame, and false if it is a macro; `True` and `False` are kept.
1. `get_potential_targets` recomputes the `_path` and `_typepath` tags of every node, which `_scope_instance` and `first_macro` read, then selects with `select_nodes`, in node-id order, the macros reachable from `NODE_ZERO` that have the target frame, or the target macro itself, among the classes on their path (`within`). Every macro is a candidate, whether it comes from `macro()` or from a string. The structure tree it receives is not used. With a scope, only the candidates within the enclosing instance (`_scope_instance`), compared by identity, are kept; the crossovers check the targets of the offspring with this method, so a reference carried out of its scope gets a new target.
2. If `_first_macro()` is true, it maps each candidate to the instance of the target frame above it and keeps only the first candidate of each instance in preorder, the first macro of its phenotype, even when an operator has put a new macro at the head of the instance; the candidates kept stay in node-id order. Before 21-Dec-2026 the first was the one with the smallest id, so a call redirected to a new head was judged illegal.
3. `mutate` checks that the parameter is fastened, finds out whether the target is a macro (`_macro_target`, here, as a name may name an element defined after the reference) and, in paranoia mode, checks that a reference to a macro does not set `first_macro`, which would mean nothing: every macro is an instance of its own. Then it computes the candidates, keeps them aside as the existing targets, and removes the current target, so that a mutation always changes something. If the current target was the only candidate and the zeal is 0, it raises `ByronOperatorFailure`: the reference cannot change without creating a target, which zeal 0 forbids. Before 18-Dec-2026 it created one anyway (M17).
4. Decide whether to create a new target: if there are no candidates and the zeal is positive, creation is forced; an integer zeal adds that many "creation slots" to the candidates; a fractional zeal forces creation with that probability. When there are no candidates at all and the reference has no legal target, e.g., at initialization or after its target was removed, creation happens even with zeal 0, since the reference must have a target.
5. Draw the target uniformly among the candidates; `strength` is not used.
6. To create a macro, list the bunches of the individual that can hold one more of it (`_host_nodes`): reachable from `NODE_ZERO`, with the macro in their pool, below their maximum size, and inside the scope, if any. If there are any, add a new macro to one of them, drawn at random (`_add_to_bunch`). Otherwise the target stays `None`, and the mutation fails: a macro is never created outside a frame.
7. To create a target in a frame, look with `select_nodes`, in the order of `G.nodes`, for bunches inside the target frame, and inside the scope if any, that can still grow (only if `_first_macro()` is false, since a new macro in a bunch is never the first one of its frame). If there are any, pick one and add a random macro of its pool (`_add_to_bunch`), which becomes the target.
8. Otherwise, without a scope, unroll a new instance of the target frame, hang it from `NODE_ZERO`, initialize it (which may in turn create further targets), and choose the target among the candidates that did not exist before, i.e., not among the existing targets of step 3. Before 20-Dec-2026 they were taken from the list of candidates, which a forced creation (step 4) had replaced with `[None]`: an old target could be chosen, and the new instance was then removed as unreferenced, so a zeal of `1.0` did not always create a target.
9. If no target was found, fail; otherwise set the value, which adds the `LINK` edge.
10. Remove from the genome every weakly connected component that does not contain `NODE_ZERO`, e.g., subtrees left unreferenced by the change of target, with `remove_nodes`, the nodes of each component in sorted order, so that the shared values they own pass to other instances in a reproducible order.
11. Name the class after the target frame, and the scope if any, and return it. Unlike local references, global reference classes are not added to `SE_DIRECTORY`.
12. `_scope_instance` finds the frame that bounds the scope, from the `_path` of the macro of the reference, which must be up to date: the enclosing frames, nearest first, without the macro and the root. An integer picks one of them, the outermost if the integer is larger than their number, and none if the macro hangs from `NODE_ZERO`; a name or a class picks the nearest frame of that class, compared with `==`, as a class equals its id; without one, it raises `ByronOperatorFailure`, whose message names the scope, and which `random_individual` reports as the most frequent reason of its failure. A node is in the scope if the instance is in its `_path`; instances compare by identity.
