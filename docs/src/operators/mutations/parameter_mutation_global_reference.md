# parameter_mutation_global_reference

Mutation (`num_parents=1`), created in `src/byron/operators/mutations.py` by `_register_parameter_mutations`.

## Overview

Mutates one random `ParameterGlobalReferenceABC` parameter of a clone of the parent, leaving the structure of the genome untouched. Its candidates are the global references (`byron.f.global_reference`), which point to a macro, or to the first macro of a frame, anywhere in the genome. The parameter draws a new target other than the current one, or, with a creative zeal, creates one; it raises `ByronOperatorFailure`, and the call aborts, when it cannot change without creating a target and its zeal is 0. It aborts if the individual has no such parameter, with the reason "No ParameterGlobalReferenceABC parameter", or if the value does not change. The operator has no `def` of its own: `_make_parameter_mutation` creates it for the kind `global_reference` listed by `_parameter_kinds`, and the note of `_parameter_mutation` says what it does.

## Pseudocode

```text
return _parameter_mutation(parent, strength=strength,               # (1, 2)
                           parameter=ParameterGlobalReferenceABC)   # (1)
```

## Steps

1. Call `_parameter_mutation` with the parent, the strength and `parameter=ParameterGlobalReferenceABC`: it clones the parent and mutates one of the `ParameterGlobalReferenceABC` parameters of the clone, drawn uniformly at random. `strength` is an explicit keyword, 1.0 by default, because `simple_ea` passes the strength only to the operators whose signature names it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of the offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring if it is not valid or if it equals the parent, and records its lineage; a `ByronOperatorFailure` counts as an abort.
