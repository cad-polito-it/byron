# _register_parameter_mutations

Private function, defined in `src/byron/operators/mutations.py`.

## Overview

Creates a parameter mutation for each kind listed by `_parameter_kinds`, adds each one to the globals of the module, and returns their names, which the module appends to its `__all__` when it is imported (`__all__ += _register_parameter_mutations()`). So `from byron.operators.mutations import parameter_mutation_any` works, and the star imports of `byron.operators` and of `byron.sys` list the operators after the other mutations, in the order of the kinds, which is the order the EAs draw from. Static analyzers, such as ty or the completion of an IDE, do not see these names.

## Pseudocode

```text
names ← []                                                      # (1)
for (kind, parameter) ∈ _parameter_kinds():                     # (1)
    op ← _make_parameter_mutation(parameter, kind)              # (2)
    globals()[op.__name__] ← op                                 # (3)
    names.append(op.__name__)                                   # (3)
return names                                                    # (4)
```

## Steps

1. Walk the kinds of `_parameter_kinds`, in their order: the `Parameter*ABC` classes in the order of their definition, then `any`.
2. Create and register the operator of the kind with `_make_parameter_mutation`.
3. Bind it to its name, `parameter_mutation_<kind>`, in the globals of `byron.operators.mutations`, and record the name.
4. Return the names, in order. They follow the four mutations listed by hand in `__all__`, so adding a kind leaves the place of the other operators unchanged; since 22-Dec-2026 the parameter mutations come after `shuffle_frame`, while `generic_parameter_mutation` and `array_parameter_mutation` came before `remove_macro_from_bunch`.
