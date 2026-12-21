# group_parameters_on_classpath

Function, defined in `src/byron/operators/unused_tools.py`.

## Overview

Like `group_parameters_on_macro`, but only macro nodes are scanned, and the key is the TypePath of the macro, the tuple of selement classes on its path from `NODE_ZERO` in the structure tree: the same macro used in different contexts lands in different groups. The result is `{type_path: {individual: [parameters]}}`. No code in Byron uses it.

## Pseudocode

```text
if parameter_type is None: parameter_type ← ParameterABC                    # (1)
for ind in individuals:                                                     # (2)
    assert nodes(ind.structure_tree) = nodes(ind.genome)                    # (2)
    for v ∈ ind.select(element=Macro, parameter=parameter_type):            # (3)
        groups[v.typepath][ind] += [p ∈ values(v.node_attributes) | p is a parameter_type]  # (4)
drop the empty lists and groups                                             # (5)
return groups                                                               # (5)
```

## Steps

1. Default `parameter_type` to `ParameterABC`, i.e., all parameters.
2. For each individual, check that its structure tree spans all the nodes of the genome. The check is an `assert`, so it runs only in paranoia mode.
3. Select with `Individual.select` the macros that hold a parameter of `parameter_type`, in the preorder of the structure tree; node zero is skipped.
4. Append the node's parameters of class `parameter_type` to the group keyed by its TypePath (`NodeView.typepath`), under the individual.
5. Remove the empty lists, then the empty groups, and return the result.
