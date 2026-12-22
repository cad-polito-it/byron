# parameter_mutation_numeric

Mutation (`num_parents=1`), created in `src/byron/operators/mutations.py` by `_register_parameter_mutations`.

## Overview

Mutates one random `ParameterNumericABC` parameter of a clone of the parent, leaving the structure of the genome untouched. Its candidates are the integer and float parameters (`byron.f.integer_parameter`, `byron.f.float_parameter`). With `strength` 1 the new value is drawn anywhere in the range, with a smaller one close to the current value. It aborts if the individual has no such parameter, with the reason "No ParameterNumericABC parameter", or if the value does not change. The operator has no `def` of its own: `_make_parameter_mutation` creates it for the kind `numeric` listed by `_parameter_kinds`, and the note of `_parameter_mutation` says what it does.

## Pseudocode

```text
return _parameter_mutation(parent, strength=strength,               # (1, 2)
                           parameter=ParameterNumericABC)           # (1)
```

## Steps

1. Call `_parameter_mutation` with the parent, the strength and `parameter=ParameterNumericABC`: it clones the parent and mutates one of the `ParameterNumericABC` parameters of the clone, drawn uniformly at random. `strength` is an explicit keyword, 1.0 by default, because `simple_ea` passes the strength only to the operators whose signature names it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of the offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring if it is not valid or if it equals the parent, and records its lineage; a `ByronOperatorFailure` counts as an abort.
