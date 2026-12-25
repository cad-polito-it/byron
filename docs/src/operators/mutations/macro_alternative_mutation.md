# macro_alternative_mutation

Mutation.

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Mutation (`num_parents=1`): gives another form to a random alternative of macros of a clone of the parent. The alternative is drawn uniformly among those with at least two forms ([`_macro_alternatives`](../xover_tools/_macro_alternatives.md)), including the ones nested in the current form of another. Its new form is drawn uniformly among the others, and gets new random parameters ([`change_macro_form`](../graph_tools/change_macro_form.md)). The mutation is never passed down to the current form, whose parameters are mutated by the parameter mutations; `strength` is unused.

The node keeps its place and its id, so the references to it stay, unless they do not accept the new form: those get a new target ([`_repair_references`](../xover_tools/_repair_references.md)). Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no alternative of macros can change, or if a reference has no legal target.

## Pseudocode

```text
offspring ← clone of parent                                      # [1]
candidates ← (node, alternative) pairs with another form         # [2]
if none: fail                                                    # [2]
change the form of a random candidate                            # [3]
give a new target to the references without a legal one          # [4]
return [offspring]                                               # [5]
```

## Implementation

```python
@genetic_operator(num_parents=1)
def macro_alternative_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
    # [step 1]
    offspring = parent.clone
    G = offspring.genome
    # [step 2]
    candidates = [(n, a) for n in select_nodes(G, element=MacroAlternative) for a in _macro_alternatives(G, n)]
    if not candidates:
        raise ByronOperatorFailure("No alternative of macros with another form")
    # [step 3]
    node, alternative = rrandom.choice(candidates)
    change_macro_form(NodeReference(G, node), alternative)
    # [step 4]
    _repair_references(G)
    # [step 5]
    return [offspring]
```
