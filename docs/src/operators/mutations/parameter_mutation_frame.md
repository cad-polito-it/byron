# parameter_mutation_frame

Mutation (`num_parents=1`), created in `src/byron/operators/mutations.py` by `_register_parameter_mutations`.

## Overview

Mutates one random `ParameterFrameABC` parameter of a clone of the parent, leaving the structure of the genome untouched. Its candidates are the frame parameters (`byron.f.frame_parameter`), whose target is a packed tree written inside their macro. With `strength` 1 the parameter gets a new random tree; with `0 < strength < 1` it changes a copy of its tree in a few steps, so its value is the new root, and it is unchanged, and the call aborts, when no step is drawn, with probability `1 - strength`. It aborts if the individual has no such parameter, with the reason "No ParameterFrameABC parameter", or if the value does not change. The operator has no `def` of its own: `_make_parameter_mutation` creates it for the kind `frame` listed by `_parameter_kinds`, and the note of `_parameter_mutation` says what it does.

## Pseudocode

```text
return _parameter_mutation(parent, strength=strength,               # (1, 2)
                           parameter=ParameterFrameABC)             # (1)
```

## Steps

1. Call `_parameter_mutation` with the parent, the strength and `parameter=ParameterFrameABC`: it clones the parent and mutates one of the `ParameterFrameABC` parameters of the clone, drawn uniformly at random. `strength` is an explicit keyword, 1.0 by default, because `simple_ea` passes the strength only to the operators whose signature names it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of the offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring if it is not valid or if it equals the parent, and records its lineage; a `ByronOperatorFailure` counts as an abort.
