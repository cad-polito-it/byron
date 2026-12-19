> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# parameter_uniform_crossover

Crossover (`num_parents=2`), defined in `src/byron/operators/crossovers.py`.

## Overview

Recombines the values of the parameters of two individuals that share some macro types: the offspring has the structure of the first parent, and each of its parameters takes, with probability `strength / 2`, the value of a parameter of the same class from a macro of the same type of the second parent. With the default `strength` of 1, it is a classic uniform crossover; the EAs pass the temperature of the `Estimator`, which only lowers the probability. Values go through the setters, and an array parameter also takes the list of symbols of the donor, so that its next partial mutation starts from the new value. Structural parameters are left to the structural crossovers, and shared parameters have the same value in every individual, so both are skipped. The operator aborts if no value changed.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent1);  G ← offspring.genome                               # (1)
donors ← group_parameters_on_macro([parent2])                                   # (2)
changed ← false                                                                 # (3)
for each node n of G:                                                           # (4)
    pool ← donors[type of n's selement][parent2], or skip n if missing         # (4)
    for each parameter p of n (keys not starting with '_'):                     # (5)
        if p is structural or shared: skip                                      # (5)
        if random_float(0, 1) < strength / 2:                                   # (6)
            compatible ← [q in pool with type(q) is type(p)]                    # (7)
            if compatible: changed ← changed or _copy_value(p, choice(compatible))  # (7)
if not changed: fail                                                            # (8)
return [offspring]                                                              # (9)
```

## Steps

1. Clone `parent1` into the offspring; the parents are never modified.
2. Group the parameters of `parent2` by the type of the macro that holds them.
3. Remember whether any value changed.
4. Visit the nodes of the offspring; skip those whose type holds no parameter in `parent2`.
5. Visit the parameters of the node, skipping the internal attributes, the structural parameters and the shared ones.
6. Select each parameter with probability `strength / 2`.
7. For a selected parameter, pick a random donor of exactly the same class, and copy its value with `_copy_value`, which reports whether the value changed.
8. If no value changed, the offspring would equal `parent1`: abort with `ByronOperatorFailure`.
9. Return the offspring as a one-element list.
