# frame_alternative_mutation

Mutation.

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Mutation (`num_parents=1`): gives another form to a random alternative of frames of a clone of the parent. The alternative, which may be a rule built by [`bnf`](../../framework/bnf/bnf.md), is drawn uniformly among those with at least two forms ([`_other_frame_forms`](../xover_tools/_other_frame_forms.md)), packed trees and procedures included. The subtree of its current form is replaced by a new random one, of a form drawn uniformly among the others ([`_change_frame_form`](../xover_tools/_change_frame_form.md)). The mutation is never passed down to the current form; `strength` is unused.

The references into the old subtree get a new target ([`_repair_references`](../xover_tools/_repair_references.md)). Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no alternative of frames can change, if the new subtree would be nested too deep (`depth_limit` of `bnf`), or if a reference has no legal target.

## Pseudocode

```text
offspring ← clone of parent                                      # [1]
candidates ← alternatives of frames with another form            # [2]
if none: fail                                                    # [2]
change the form of a random candidate                            # [3]
give a new target to the references without a legal one          # [4]
return [offspring]                                               # [5]
```

## Implementation

```python
@genetic_operator(num_parents=1)
def frame_alternative_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
    # [step 1]
    offspring = parent.clone
    G = offspring.genome
    # [step 2]
    candidates = [n for n in select_nodes(G, element=FrameAlternative) if _other_frame_forms(G, n)]
    if not candidates:
        raise ByronOperatorFailure("No alternative of frames with another form")
    # [step 3]
    _change_frame_form(G, rrandom.choice(candidates))
    # [step 4]
    _repair_references(G)
    # [step 5]
    return [offspring]
```
