# _local_reference

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_local.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_local.py) |
| **Code time** | 22-Dec-2026 12:51:06 |
| **Commit** | [`c645b63`](https://github.com/cad-polito-it/byron/commit/c645b63a9f57663261f3955f7b4fa4d04bc9993b) *refactor(operators)!: build the parameter mutations from the parameter classes* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Creates, and caches, the class of a structural parameter that references a sibling node: a preceding sibling (`backward`), its own node (`self_loop`) and a following sibling (`forward`), as allowed. The class derives from [`ParameterLocalReferenceABC`](../../classes/parameter/ParameterLocalReferenceABC.md) (it was [`ParameterStructuralABC`](../../classes/parameter/ParameterStructuralABC.md), changed 22-dec-2026), is named `LocalReference[<=>]` (`≮`, `≠`, `≯` for what is not allowed) and is added to `SE_DIRECTORY`. Used by [`local_reference`](local_reference.md).

`potential_targets` lists the legal siblings in phenotype order. `mutate` picks a new target among them: at full strength, or if the parameter has no target, uniformly; otherwise it draws near the current target, closer for a lower strength (`rrandom.choice` with `strength`). With no legal target it raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md).

## Pseudocode

```text
T ← new ParameterLocalReferenceABC subclass with BACKWARD, SELF_LOOP, FORWARD      # [1]
potential_targets:                                                                # [2]
    siblings ← siblings of the node; i ← index of the node                        # [2]
    r ← siblings[:i] if BACKWARD; + [self] if SELF_LOOP; + siblings[i+1:] if FORWARD   # [2]
mutate:                                                                           # [3]
    assert fastened; pt ← potential_targets; if empty: fail                       # [3]
    if strength = 1 or no value: value ← random choice of pt                      # [3]
    else: value ← choice near the current index, by strength                      # [3]
name T; assert T not in SE_DIRECTORY; add it; return T                            # [4]
```

## Implementation

```python
@cache
def _local_reference(backward=True, self_loop=True, forward=True):
    # [step 1]
    class T(ParameterLocalReferenceABC):  # NOTE[CC]: was ParameterStructuralABC (22-dec-2026)
        __slots__ = []  # Preventing the automatic creation of __dict__
        BACKWARD = backward
        SELF_LOOP = self_loop
        FORWARD = forward

        @property
        def potential_targets(self) -> list[int]:
            # [step 2]
            siblings = get_siblings(self._node_reference)
            i = siblings.index(self._node_reference.node)
            r = list()
            if T.BACKWARD:
                r += siblings[:i]
            if T.SELF_LOOP:
                r += [siblings[i]]
            if T.FORWARD:
                r += siblings[i + 1 :]
            return r

        def mutate(self, strength: float = 1.0) -> None:
            # [step 3]
            assert self.is_fastened, f"{PARANOIA_VALUE_ERROR}: node is unfastened"
            pt = self.potential_targets
            if not pt:
                raise ByronOperatorFailure
            if strength == 1 or self.value is None:
                self.value = rrandom.choice(pt, None)
            else:
                self.value = rrandom.choice(pt, pt.index(self.value), strength=strength)

    # [step 4]
    T._patch_info(
        name=f"LocalReference[{'<' if backward else '≮'}{'=' if self_loop else '≠'}{'>' if forward else '≯'}]"
    )
    assert T not in SE_DIRECTORY, f"{PARANOIA_VALUE_ERROR}: Can't add {T}: already in SE_DIRECTORY"
    SE_DIRECTORY.add(T)
    return T
```
