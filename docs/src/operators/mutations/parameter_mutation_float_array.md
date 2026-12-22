# parameter_mutation_float_array

Mutation (`num_parents=1`), created in `src/byron/operators/mutations.py` by `_register_parameter_mutations`.

## Overview

Mutates one random `ParameterFloatArrayABC` parameter of a clone of the parent, leaving the structure of the genome untouched. Its candidates are the float array parameters (`byron.f.float_array_parameter`), which are not candidates of `parameter_mutation_array`. With `strength` 1 every element is drawn anywhere in the range; with a smaller one, the standard deviation of the array adapts itself, and every element takes a normal step of that deviation (see `_float_array_parameter`). It aborts if the individual has no such parameter, with the reason "No ParameterFloatArrayABC parameter", or if the value does not change. It was added on 22-Dec-2026, with `float_array_parameter`. The operator has no `def` of its own: `_make_parameter_mutation` creates it for the kind `float_array` listed by `_parameter_kinds`, and the note of `_parameter_mutation` says what it does.

## Pseudocode

```text
return _parameter_mutation(parent, strength=strength,               # (1, 2)
                           parameter=ParameterFloatArrayABC)        # (1)
```

## Steps

1. Call `_parameter_mutation` with the parent, the strength and `parameter=ParameterFloatArrayABC`: it clones the parent and mutates one of the `ParameterFloatArrayABC` parameters of the clone, drawn uniformly at random. `strength` is an explicit keyword, 1.0 by default, because `simple_ea` passes the strength only to the operators whose signature names it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of the offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring if it is not valid or if it equals the parent, and records its lineage; a `ByronOperatorFailure` counts as an abort.
