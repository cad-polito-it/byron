# group_parameters_on_macro

Function, defined in `src/byron/operators/unused_tools.py`.

## Overview

Groups the parameters of some individuals by the type of the syntactic element that holds them, then by individual: the result is `{selement_class: {individual: [parameters]}}`. With `parameter_type` only the parameters of that class are collected. No genetic operator uses it since `parameter_uniform_crossover` was removed; it is still exported by `byron.operators`.

## Pseudocode

```text
if parameter_type is None: parameter_type ← ParameterABC               # (1)
groups ← empty {class: {individual: list}}                             # (2)
for ind in individuals:                                                # (3)
    for n ∈ select_nodes(G, parameter=parameter_type, include_zero=True, order='genome'):  # (3)
        groups[class(G.nodes[n]._selement)][ind] += [p ∈ values(G.nodes[n]) | p is a parameter_type]  # (3)
drop the empty lists, then the empty groups                            # (4)
return groups                                                          # (5)
```

## Steps

1. Default `parameter_type` to `ParameterABC`, i.e., all parameters.
2. Prepare a nested dictionary that creates groups and lists on demand.
3. For every node of every individual that holds a parameter of `parameter_type`, selected with `select_nodes` in the order of `G.nodes`, append to the list of the node's selement class and of the individual all the node attributes that are instances of `parameter_type`.
4. Remove the empty lists, and then the groups left empty, so that only classes with at least one parameter remain.
5. Return the cleaned dictionary.
