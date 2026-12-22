# _make_parameter_mutation

Private function, defined in `src/byron/operators/mutations.py`.

## Overview

Creates the genetic operator `parameter_mutation_<kind>`, which mutates one random parameter of type `parameter` of a clone of its parent by calling `_parameter_mutation`, and registers it with `genetic_operator(num_parents=1)`. Used by `_register_parameter_mutations`, once for each kind of `_parameter_kinds`.

## Pseudocode

```text
def operator(parent, strength=1.0):                             # (1)
    return _parameter_mutation(parent, strength=strength,        # (1)
                               parameter=parameter)              # (1)
operator.__name__ ← operator.__qualname__                        # (2)
                  ← 'parameter_mutation_' + kind                 # (2)
operator.__doc__ ← "Mutates one random <parameter> parameter …"  # (2)
return genetic_operator(num_parents=1)(operator)                 # (3)
```

## Steps

1. Define the operator as a closure on `parameter`. Its signature names `strength`, 1.0 by default, because `simple_ea` passes the strength only to the operators whose signature names it; the wrapper keeps the signature through `__wrapped__`.
2. Name it, and give it its docstring, before it is registered: `genetic_operator` registers an operator by module and qualified name, so the closures would otherwise share one key and replace each other, and `functools.wraps` copies the name and the docstring to the wrapper, where `byron.sys` and the statistics read them.
3. Decorate it with `genetic_operator(num_parents=1)`, which adds it to `registry.GENETIC_OPERATORS`, and return the wrapper.
