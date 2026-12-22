# parameter_mutation_structural

Mutation (`num_parents=1`), created in `src/byron/operators/mutations.py` by `_register_parameter_mutations`.

## Overview

Mutates one random `ParameterStructuralABC` parameter of a clone of the parent, leaving the structure of the genome untouched. Its candidates are the structural parameters: local references, global references and frame parameters together, the union of the candidates of `parameter_mutation_local_reference`, `parameter_mutation_global_reference` and `parameter_mutation_frame`. Each structural parameter has the same probability, whatever its kind. It aborts if the individual has no such parameter, with the reason "No ParameterStructuralABC parameter", or if the value does not change. The operator has no `def` of its own: `_make_parameter_mutation` creates it for the kind `structural` listed by `_parameter_kinds`, and the note of `_parameter_mutation` says what it does.

## Pseudocode

```text
return _parameter_mutation(parent, strength=strength,               # (1, 2)
                           parameter=ParameterStructuralABC)        # (1)
```

## Steps

1. Call `_parameter_mutation` with the parent, the strength and `parameter=ParameterStructuralABC`: it clones the parent and mutates one of the `ParameterStructuralABC` parameters of the clone, drawn uniformly at random. `strength` is an explicit keyword, 1.0 by default, because `simple_ea` passes the strength only to the operators whose signature names it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of the offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring if it is not valid or if it equals the parent, and records its lineage; a `ByronOperatorFailure` counts as an abort.
