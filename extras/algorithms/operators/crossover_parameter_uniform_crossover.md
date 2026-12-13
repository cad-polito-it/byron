# parameter_uniform_crossover

Crossover (`num_parents=2`), defined in `/src/byron/operators/crossovers.py`.

## Overview

Recombines two individuals at the level of parameter values: the offspring has exactly the structure of the first parent, but some of its parameters take their values from the second parent. Each parameter is considered independently, and `strength` is the probability that it receives a value from the second parent. Values are exchanged only between parameters of the same class held by macros of the same type.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent1)                                     # (1)
P1 ← parameters of parent1 grouped by macro type               # (2)
P2 ← parameters of parent2 grouped by macro type               # (2)
common ← keys(P1) ∩ keys(P2)                                   # (3)
if common = ∅: fail                                            # (3)
copied ← false                                                 # (7)
for each node n of offspring whose macro type T ∈ common:      # (4)
    for each parameter p of n:                                 # (5)
        if random() < strength:                                # (5)
            compatible ← [q ∈ P2[T] | type(q) = type(p)]       # (6)
            if compatible ≠ ∅:                                 # (6)
                p._value ← deepcopy(choice(compatible).value)  # (6) bypasses the setter (M4)
                copied ← true                                  # (6)
if not copied: fail                                            # (7)
return [offspring]                                             # (8)
```

## Steps

1. Clone `parent1` into the offspring; the parents are never modified.
2. Group the parameters of each parent by the type of the macro that holds them (`group_parameters_on_macro`): for every macro type, the list of all the parameters of all its instances in that parent. Macro types without parameters are ignored.
3. Compute the macro types that have parameters in both parents. If there are none, abort with `ByronOperatorFailure`.
4. For each node of the offspring whose macro type is one of the common types, take the pool of donor parameters: all the parameters of all the instances of the same macro type in `parent2`, regardless of the position of those instances in the genome.
5. For each parameter of that node, independently, draw a random number in `[0, 1)`; if it is below `strength`, the parameter is selected for recombination.
6. For a selected parameter, keep the donors whose class is exactly the class of the parameter. The match is by class, not by name, so two parameters of the same class in a macro are interchangeable. If there is at least one compatible donor, pick one at random and copy a deep copy of its value into the parameter, writing `_value` directly (bypassing the setter; see known bug M4).
7. If no value was copied at all, abort with `ByronOperatorFailure`: the offspring would be identical to `parent1`.
8. Return the offspring as a one-element list.
9. The `@genetic_operator` wrapper drops the offspring if it is not valid, records its lineage, and removes any genome component not connected to `NODE_ZERO`.
