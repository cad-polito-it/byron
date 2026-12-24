# _add_to_bunch

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Adds a new macro to a bunch, in a random place, and initializes it; returns the reference to the new node. The macro is moved to its place before it is initialized, so that its local references see their true siblings (fixed 18-dec-2026). Used by [`_global_reference.mutate`](_global_reference.md).

## Pseudocode

```text
siblings ← successors of the bunch                                    # [1]
new ← unroll_selement(macro_type); add a FRAMEWORK edge bunch → new   # [2]
if there are siblings: insert new at a random position                # [3]
initialize_subtree(new); return new                                   # [4]
```

## Implementation

```python
def _add_to_bunch(G, bunch, macro_type) -> NodeReference:
    # [step 1]
    macros_in_bunch = list(get_successors(NodeReference(G, bunch)))
    # [step 2]
    new_macro = unroll_selement(macro_type, G)
    G.add_edge(bunch, new_macro.node, _type=FRAMEWORK)
    # [step 3]
    # NOTE[CC]: move before initializing (18-dec-2026)
    if macros_in_bunch:
        i = rrandom.random_int(0, len(macros_in_bunch) + 1)
        set_successors_order(NodeReference(G, bunch), macros_in_bunch[:i] + [new_macro.node] + macros_in_bunch[i:])
    # [step 4]
    initialize_subtree(new_macro)
    return new_macro
```
