> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# group_parameters_on_macro

Function, defined in `src/byron/operators/ea_tools.py`.

## Overview

Groups the parameters of some individuals by the type of the syntactic element that holds them, then by individual: the result is `{selement_class: {individual: [parameters]}}`. With `parameter_type` only the parameters of that class are collected. `parameter_uniform_crossover` uses it to find the macro types two parents have in common.

## Pseudocode

```text
if parameter_type is None: parameter_type ← ParameterABC               # (1)
groups ← empty {class: {individual: list}}                             # (2)
for ind in individuals:                                                # (3)
    for (n, se) in nodes of ind.genome with their _selement:           # (3)
        groups[class(se)][ind] += [p ∈ values(G.nodes[n]) | p is a parameter_type]  # (3)
drop the empty lists, then the empty groups                            # (4)
return groups                                                          # (5)
```

## Steps

1. Default `parameter_type` to `ParameterABC`, i.e., all parameters.
2. Prepare a nested dictionary that creates groups and lists on demand.
3. For every node of every individual, append to the list of the node's selement class and of the individual all the node attributes that are instances of `parameter_type`. Frames and nodes without parameters create empty lists.
4. Remove the empty lists, and then the groups left empty, so that only classes with at least one parameter remain.
5. Return the cleaned dictionary.
