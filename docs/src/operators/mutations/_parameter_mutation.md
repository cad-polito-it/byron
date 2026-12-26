# _parameter_mutation

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | 22-Dec-2026 12:51:06 |
| **Commit** | [`c645b63`](https://github.com/cad-polito-it/byron/commit/c645b63a9f57663261f3955f7b4fa4d04bc9993b) *refactor(operators)!: build the parameter mutations from the parameter classes* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

The core of all the parameter mutations: mutates one random parameter of a given type of a clone of the parent; the parameters numbered at dump, which cannot change, are not candidates. It picks a parameter uniformly among the instances of `parameter` in the clone and calls its `mutate` once with the given strength. If the value does not change, the offspring equals the parent and the `@genetic_operator` wrapper drops it: the call aborts. With the default [`ParameterABC`](../../classes/parameter/ParameterABC.md) the candidates are those of [`Individual.parameters`](../../classes/individual/Individual.md), in the same order. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) ("No <Name> parameter") if there is none; a `mutate` that cannot change (e.g., a reference with no legal target) raises it too.

## Pseudocode

```text
offspring ← clone of parent                                             # [1]
candidates ← evolvable parameters of type `parameter`, in genome order  # [2]
if none: fail "No <name> parameter"                                     # [3]
random choice of the candidates .mutate(strength)                       # [4]
return [offspring]                                                      # [5]
```

## Implementation

```python
def _parameter_mutation(parent, strength=1.0, *, parameter=ParameterABC) -> list[Individual]:
    # [step 1]
    offspring = parent.clone
    G = offspring.genome
    # [step 2]
    candidates = [
        p
        for n in select_nodes(G, parameter=parameter, include_zero=True, order='genome')
        for p in G.nodes[n].values()
        if isinstance(p, parameter) and not p.NUMBERED_AT_DUMP
    ]
    # [step 3]
    if not candidates:
        raise ByronOperatorFailure(f"No {parameter.__name__} parameter")
    # [step 4]
    rrandom.choice(candidates).mutate(strength=strength)
    # [step 5]
    return [offspring]
```
