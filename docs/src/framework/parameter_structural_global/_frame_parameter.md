# _frame_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 21-Dec-2026 12:17:15 |
| **Commit** | [`8394282`](https://github.com/cad-polito-it/byron/commit/8394282835a1ac6dddeb7626d975030927ea4dd5) *feat(tools)!: add a generic selector of genome nodes* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Creates, and caches (typed: a zeal of 1 is not one of 1.0), the class of a frame parameter, see [`frame_parameter`](frame_parameter.md). `STRIP` is stored as a static method if it is a callable, or it would be bound to the parameter. The class is named `FrameParameter[frame]`.

`get_potential_targets` lists the packed trees the parameter may target: trees that hang from `NODE_ZERO` (depth 1), are instances of the target frame, are already the target of a frame parameter, and do not reach the node of this parameter (which would make a cycle, checked on the packing view).

`mutate` shares a packed tree or creates one, or changes the tree. Without a target, it draws between the trees it may share and a new one (`_draw`), whatever the strength. With a target, a strength of 0 leaves it, and 1 gives a new random tree; in between, the number of steps is drawn as `while rand() < strength`, and the steps change a *copy* of the tree ([`_copy_packed_tree`](_copy_packed_tree.md), [`_mutate_packed_tree`](_mutate_packed_tree.md)). If other frame parameters share the old tree, the zeal decides whether they all get the new one (they change together) or only this one.

## Pseudocode

```text
mutate(strength):
    assert fastened; old ← value                                            # [1]
    steps ← 0; if old and strength < 1: steps ← number of draws below strength; if 0: return   # [2]
    if no old: target ← _draw(potential targets, zeal); if target: value ← target; return;
               followers ← [self]                                           # [3]
    else: others ← frame parameters sharing the old tree                    # [4]
          followers ← [self] + others if others ≠ ∅ and _draw([True], zeal) else [self]    # [4]
    if steps: new ← copy of the old tree linked to NODE_ZERO; followers.value ← new;   # [5]
              apply `steps` steps of _mutate_packed_tree; return            # [5]
    new ← unroll target_frame, link it to NODE_ZERO, followers.value ← new; initialize it   # [6]
```

## Implementation

```python
@lru_cache(maxsize=None, typed=True)
def _frame_parameter(target_frame, creative_zeal, strip):
    class T(ParameterFrameABC):
        __slots__ = []
        TARGET_FRAME = target_frame
        CREATIVE_ZEAL = creative_zeal
        # a static method, or a function would be bound to the parameter
        STRIP = staticmethod(strip) if callable(strip) else strip

        def get_potential_targets(self, tree) -> list[int]:
            G = self.graph
            view = _packing_view(G)
            # `element` takes the class or its name (see SElementMeta)
            return list(
                select_nodes(
                    G,
                    element=target_frame,
                    depth=1,
                    referenced=True,
                    where=lambda v: not nx.has_path(view, v.node, self.node),
                )
            )

        def mutate(self, strength: float = 1.0) -> None:
            # [step 1]
            assert self.is_fastened, f"{PARANOIA_VALUE_ERROR}: Node is unfastened"
            G = self.graph
            old_tree = self.value
            # [step 2]
            # NOTE[CC]: a partial mutation changes a copy of the tree, step by
            # step (18-dec-2026)
            steps = 0
            if old_tree is not None and strength < 1:
                while strength > 0 and rrandom.boolean(p_true=strength):
                    steps += 1
                if not steps:
                    return
            if old_tree is None:
                # [step 3]
                target = _draw(self.get_potential_targets(get_structure(G)), creative_zeal)
                if target is not None:
                    self.value = target
                    return
                followers = [self]
            else:
                # [step 4]
                others = [
                    p
                    for _, p in get_node_parameters(G)
                    if isinstance(p, ParameterFrameABC) and p is not self and p.value == old_tree
                ]
                if others and _draw([True], creative_zeal):
                    followers = [self] + others  # they all change together
                else:
                    followers = [self]
            if steps:
                # [step 5]
                # the copy is linked before it changes, as a new tree is
                new_tree = _copy_packed_tree(G, old_tree)
                G.add_edge(NODE_ZERO, new_tree, _type=FRAMEWORK)
                for p in followers:
                    p.value = new_tree
                for _ in range(steps):
                    _mutate_packed_tree(G, new_tree, strength)
                return
            # [step 6]
            # linked before it is initialized, so its own frame parameters never
            # choose a tree that would contain them
            new_tree = unroll_selement(target_frame, G)
            G.add_edge(NODE_ZERO, new_tree.node, _type=FRAMEWORK)
            for p in followers:
                p.value = new_tree.node
            initialize_subtree(new_tree)

    if isinstance(target_frame, str):
        T._patch_info(name=f"FrameParameter['{target_frame}']")
    else:
        T._patch_info(name=f"FrameParameter[{target_frame}]")
    return T
```
