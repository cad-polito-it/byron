# parameter_mutation_float

Mutation (`num_parents=1`), created in `src/byron/operators/mutations.py` by `_register_parameter_mutations`.

## Overview

Mutates one random `ParameterFloatABC` parameter of a clone of the parent, leaving the structure of the genome untouched. Its candidates are the float parameters (`byron.f.float_parameter`). With `strength` 1 the new value is drawn anywhere in the range; with a smaller one, the standard deviation of the parameter adapts itself, with the strength as learning rate, and the value takes a normal step of that deviation (see `_float`). It aborts if the individual has no such parameter, with the reason "No ParameterFloatABC parameter", or if the value does not change. Since 22-Dec-2026 it replaces, for the floats, with `parameter_mutation_integer`, `parameter_mutation_numeric`, which mutated integers and floats alike. The operator has no `def` of its own: `_make_parameter_mutation` creates it for the kind `float` listed by `_parameter_kinds`, and the note of `_parameter_mutation` says what it does.

## Pseudocode

```text
return _parameter_mutation(parent, strength=strength,               # (1, 2)
                           parameter=ParameterFloatABC)             # (1)
```

## Steps

1. Call `_parameter_mutation` with the parent, the strength and `parameter=ParameterFloatABC`: it clones the parent and mutates one of the `ParameterFloatABC` parameters of the clone, drawn uniformly at random. `strength` is an explicit keyword, 1.0 by default, because `simple_ea` passes the strength only to the operators whose signature names it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of the offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring if it is not valid or if it equals the parent, and records its lineage; a `ByronOperatorFailure` counts as an abort.
