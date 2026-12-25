# parameter_alternative_mutation

Mutation.

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Mutation (`num_parents=1`): gives another form to a random alternative of parameters ([`ParameterAlternative`](../../classes/parameter/ParameterAlternative.md)) of a clone of the parent. The alternative is drawn uniformly among those with at least two forms, including the ones nested in the current form of another; those inside a shared parameter are left to [`parameter_mutation_shared`](parameter_mutation_shared.md). Its new form is drawn uniformly among the others, and gets a random value; the other parameters of the macro do not change. The mutation is never passed down to the current form; `strength` is unused.

It differs from [`parameter_mutation_any`](parameter_mutation_any.md), which calls the `mutate` of an alternative as of any other parameter, and may leave the form as it is. No `parameter_mutation_<kind>` is generated for the alternatives, since the name of their class does not end with `ABC` ([`_parameter_kinds`](_parameter_kinds.md)). Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no alternative of parameters can change.

## Pseudocode

```text
offspring ← clone of parent                                      # [1]
candidates ← alternatives, nested ones too, with another form    # [2]
if none: fail                                                    # [2]
random candidate.change_form()                                   # [3]
return [offspring]                                               # [4]
```

## Implementation

```python
@genetic_operator(num_parents=1)
def parameter_alternative_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
    # [step 1]
    offspring = parent.clone
    G = offspring.genome
    # [step 2]
    candidates = [
        alternative
        for n in select_nodes(G, parameter=ParameterAlternative)
        for p in G.nodes[n].values()
        if isinstance(p, ParameterAlternative)
        for alternative in p.levels
        if any(a is not type(alternative.form) for a in alternative.ALTERNATIVES)
    ]
    if not candidates:
        raise ByronOperatorFailure("No alternative of parameters with another form")
    # [step 3]
    rrandom.choice(candidates).change_form()
    # [step 4]
    return [offspring]
```
