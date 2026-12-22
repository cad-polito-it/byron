# _parameter_kinds

Private function, defined in `src/byron/operators/mutations.py`.

## Overview

Lists the kinds of parameters that get a mutation of their own: each class `Parameter<Name>ABC` defined in `src/byron/classes/parameter.py`, but `ParameterABC`, named by `<Name>` in snake case, in the order of definition; then `any`, for `ParameterABC`. Today they are `integer`, `float`, `array`, `float_array`, `choice`, `shared`, `structural`, `local_reference`, `global_reference`, `frame` and `any`. Used by `_register_parameter_mutations`, at the import of the module, and by the tests. A new ABC in that module becomes a new kind, and so a new operator, with no list to update; its note must be written, as `test/test_docs_pages.py` checks.

## Pseudocode

```text
kinds ← [(snake_case(m[1]), c)                                  # (2)
         | (name, c) ∈ vars(byron.classes.parameter),            # (1)
           c is a class, subclass of ParameterABC,               # (1)
           c ≠ ParameterABC, defined in that module,             # (1)
           m ← fullmatch('Parameter(\w+)ABC', name)]             # (1)
return kinds + [('any', ParameterABC)]                           # (3)
```

## Steps

1. Read the namespace of `byron.classes.parameter`, which keeps the order of the definitions, and keep the classes that subclass `ParameterABC`, other than `ParameterABC` itself, defined in that module (not imported into it), and named `Parameter<Name>ABC`. Only that module is read, never `ParameterABC.__subclasses__()`: the subclasses also include the classes the framework creates while a script runs, in an order that depends on the script, and the order of the operators drives the random choices of the EAs.
2. Name each kind by `<Name>` in snake case: an underscore goes before each capital letter but the first, and the result is lowercased, e.g., `LocalReference` → `local_reference`.
3. Append `('any', ParameterABC)`, the kind of all the parameters, and return the list.
