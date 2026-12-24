# remove_macro_from_bunch

Mutation.

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Mutation (`num_parents=1`): removes a macro from a randomly chosen bunch of a clone of the parent. The bunch is chosen among the [`MacroBunch`](../../classes/frame/MacroBunch.md) nodes that can still shrink, and the macro among those of its subtree that are not the target of a reference. Candidates are sorted from the most to the least common macro type, and only the last `strength` fraction of them is eligible: 1.0 makes all candidates eligible, a lower strength favors the least common types. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no bunch can shrink or it holds no removable macro.

## Pseudocode

```text
offspring ← clone of parent                                                  # [1]
bunches ← macro bunches that can shrink; if none: fail                       # [2]
bunch ← random choice                                                        # [3]
candidates ← macros in the bunch that are not referenced; if none: fail      # [4]
sort the candidates from the most to the least common class                  # [5]
node ← random among those from position ⌊(1 − strength)·n⌋ to the end        # [6]
remove node; return [offspring]                                              # [7]
```

## Implementation

```python
@genetic_operator(num_parents=1)
def remove_macro_from_bunch(parent, strength=1.0) -> list[Individual]:
    # [step 1]
    offspring = parent.clone
    G = offspring.genome
    # [step 2]
    frame_candidates = list(select_nodes(G, element=MacroBunch, shrinkable=True, order='genome'))
    if not frame_candidates:
        raise ByronOperatorFailure
    # [step 3]
    frame_node = rrandom.choice(frame_candidates)
    # [step 4]
    # NOTE[CC]: fix, the DFS also followed LINK edges, and removed macros
    # outside the bunch (17-dec-2026);
    # the macros are in phenotype order (21-dec-2026)
    candidates = [
        (n, G.nodes[n]['_selement'].BYRON_CLASS_NAME)
        for n in select_nodes(G, element=Macro, within=frame_node, referenced=False)
    ]
    if not candidates:
        raise ByronOperatorFailure
    # [step 5]
    frequency_candidates = [
        c[0] for c in sorted(candidates, key=lambda x: Counter(i[1] for i in candidates)[x[1]], reverse=True)
    ]
    # [step 6]
    node = rrandom.choice(frequency_candidates[floor(len(frequency_candidates) * (1 - strength)) :])
    # [step 7]
    remove_nodes(G, [node])
    return [offspring]
```
