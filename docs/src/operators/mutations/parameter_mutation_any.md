# parameter_mutation_any

Mutation (`num_parents=1`), created in `src/byron/operators/mutations.py` by `_register_parameter_mutations`.

## Overview

Mutates one random `ParameterABC` parameter of a clone of the parent, leaving the structure of the genome untouched. Its candidates are all the parameters, whatever their kind, the counters included, which have no ABC of their own. The candidates are those of `Individual.parameters`, in the same order, so a call draws what `generic_parameter_mutation`, which it replaces, drew before 22-Dec-2026: the same seed gives the same offspring. It aborts if the individual has no such parameter, with the reason "No ParameterABC parameter", or if the value does not change. The operator has no `def` of its own: `_make_parameter_mutation` creates it for the kind `any` listed by `_parameter_kinds`, and the note of `_parameter_mutation` says what it does.

## Pseudocode

```text
return _parameter_mutation(parent, strength=strength,               # (1, 2)
                           parameter=ParameterABC)                  # (1)
```

## Steps

1. Call `_parameter_mutation` with the parent, the strength and `parameter=ParameterABC`: it clones the parent and mutates one of the `ParameterABC` parameters of the clone, drawn uniformly at random. `strength` is an explicit keyword, 1.0 by default, because `simple_ea` passes the strength only to the operators whose signature names it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of the offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring if it is not valid or if it equals the parent, and records its lineage; a `ByronOperatorFailure` counts as an abort.
