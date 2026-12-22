# parameter_mutation_array

Mutation (`num_parents=1`), created in `src/byron/operators/mutations.py` by `_register_parameter_mutations`.

## Overview

Mutates one random `ParameterArrayABC` parameter of a clone of the parent, leaving the structure of the genome untouched. Its candidates are the array parameters (`byron.f.array_parameter`), strings of symbols or of integers. `strength` controls how many of the elements are redrawn: 1 gives a completely new random array. It replaces `array_parameter_mutation`, which did the same before 22-Dec-2026. It aborts if the individual has no such parameter, with the reason "No ParameterArrayABC parameter", or if the value does not change. The operator has no `def` of its own: `_make_parameter_mutation` creates it for the kind `array` listed by `_parameter_kinds`, and the note of `_parameter_mutation` says what it does.

## Pseudocode

```text
return _parameter_mutation(parent, strength=strength,               # (1, 2)
                           parameter=ParameterArrayABC)             # (1)
```

## Steps

1. Call `_parameter_mutation` with the parent, the strength and `parameter=ParameterArrayABC`: it clones the parent and mutates one of the `ParameterArrayABC` parameters of the clone, drawn uniformly at random. `strength` is an explicit keyword, 1.0 by default, because `simple_ea` passes the strength only to the operators whose signature names it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of the offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring if it is not valid or if it equals the parent, and records its lineage; a `ByronOperatorFailure` counts as an abort.
