# _local_reference

Private function decorated with `@functools.cache`, defined in `src/byron/framework/parameter_structural_local.py`.

## Overview

Creates the class of a local reference: a structural parameter whose target is a sibling of its own node in the structure tree (e.g., a jump to another instruction of the same bunch). `backward`, `self_loop` and `forward` tell whether the target may precede the node, be the node itself, or follow it. Thanks to the cache, equal flags return the same class. The order of the siblings is the order of the edges of the genome, which is the order in which the dump writes them; before 18-Dec-2026 the dump sorted them by node id, so backward and forward could disagree with the phenotype (H5).

## Pseudocode

```text
class T(ParameterLocalReferenceABC):                                     # (1)
    BACKWARD, SELF_LOOP, FORWARD ← backward, self_loop, forward          # (1)
    potential_targets:                                                   # (2)
        S ← get_siblings(own node);  i ← index of own node in S          # (2)
        return (S[:i] if BACKWARD) + ([S[i]] if SELF_LOOP) + (S[i+1:] if FORWARD)  # (2)
    mutate(s):                                                           # (3)
        assert fastened                                                  # (3)
        P ← potential_targets;  if P = ∅: fail                           # (3)
        if s = 1 or value is None: value ← choice(P)                     # (4)
        else: value ← choice(P, loc = index of value in P, strength = s) # (4)
name T 'LocalReference[<=>]' with ≮ ≠ ≯ for the disabled directions     # (5)
assert T ∉ SE_DIRECTORY;  SE_DIRECTORY += {T}                            # (6)
return T                                                                 # (6)
```

`fail` raises `ByronOperatorFailure`.

## Steps

1. Create a subclass of `ParameterLocalReferenceABC`, a `ParameterStructuralABC`, recording the three flags; until 22-Dec-2026 it derived from `ParameterStructuralABC` directly. The ABC tells local references from the other structural parameters (see `_is_local_reference`), and gives them their own mutation, `parameter_mutation_local_reference`.
2. Its `potential_targets` are the children of the node's parent, in adjacency order, restricted to those before the node, the node itself and those after it, according to the flags. Siblings may be frames as well as macros.
3. `mutate` checks, in paranoia mode, that the parameter is fastened, and fails if there is no potential target.
4. With strength 1, or without a current target, choose a target uniformly; otherwise choose near the position of the current target. The new value adds the `LINK` edge (and removes the old one). The setter does not check the direction, so moving the node later can leave a forbidden target, which the shuffling mutations check explicitly.
5. Name the class after its flags, e.g. `LocalReference[<≠≯]` for backward-only jumps.
6. Register the class in `SE_DIRECTORY` and return it.
