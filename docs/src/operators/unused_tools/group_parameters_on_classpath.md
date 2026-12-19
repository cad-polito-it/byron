> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# group_parameters_on_classpath

Function, defined in `src/byron/operators/unused_tools.py`.

## Overview

Like `group_parameters_on_macro`, but only macro nodes are scanned, and the key is the tuple of selement classes on the path from `NODE_ZERO` to the macro in the structure tree: the same macro used in different contexts lands in different groups. The result is `{type_path: {individual: [parameters]}}`. No code in Byron uses it.

## Pseudocode

```text
if parameter_type is None: parameter_type ← ParameterABC                    # (1)
for ind in individuals:                                                     # (2)
    assert nodes(ind.structure_tree) = nodes(ind.genome)                    # (2)
    for (n, path) in shortest paths from NODE_ZERO in ind.structure_tree:   # (3)
        if G.nodes[n]._selement is a Macro:                                 # (3)
            groups[classes of path][ind] += [p ∈ values(G.nodes[n]) | p is a parameter_type]  # (4)
drop the empty lists and groups                                             # (5)
return groups                                                               # (5)
```

## Steps

1. Default `parameter_type` to `ParameterABC`, i.e., all parameters.
2. For each individual, check that its structure tree spans all the nodes of the genome. The check is an `assert`, so it runs only in paranoia mode.
3. Compute the path from `NODE_ZERO` to every node of the structure tree, and keep the nodes whose selement is a `Macro` (including `NODE_ZERO`, whose `MacroZero` has no parameters).
4. Append the node's parameters of class `parameter_type` to the group keyed by the tuple of selement classes along the path, under the individual.
5. Remove the empty lists, then the empty groups, and return the result.
