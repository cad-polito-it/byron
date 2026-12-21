# array_parameter_mutation

Mutation (`num_parents=1`), defined in `src/byron/operators/mutations.py`.

## Overview

Changes the value of a single array parameter of the individual, leaving everything else untouched. It is a specialized version of `generic_parameter_mutation` that only considers `ParameterArrayABC` parameters, so that array-heavy grammars (bit strings, symbol strings) get mutations focused on them. As for any operator, an offspring equal to its parent, because the value did not change, is dropped by the `@genetic_operator` wrapper, and the call aborts.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent)                                            # (1)
candidates ← [p of n | n ∈ select_nodes(G,                         # (2)
                              parameter=ParameterArrayABC),       # (2)
              p is a ParameterArrayABC]                              # (2)
if candidates = ∅: fail                                              # (2)
p ← choice(candidates)                                               # (3)
p.mutate(strength)                                                   # (4)
return [offspring]                                                   # (5)
```

## Steps

1. Clone the parent into the offspring; the parent is never modified.
2. Collect the parameters of the offspring that are instances of `ParameterArrayABC`, from the nodes that `select_nodes` finds with `parameter=ParameterArrayABC`, in the order of the genome. If there are none, abort with `ByronOperatorFailure`.
3. Pick one of them uniformly at random.
4. Call `mutate(strength)` on it: the array parameter rewrites its symbols, where `strength` controls how many of them are redrawn (1 means a completely new random array).
5. Return the offspring as a one-element list, without checking whether the value changed.
6. The `@genetic_operator` wrapper removes any genome component not connected to `NODE_ZERO`, drops the offspring if it is not valid or if it equals the parent, and records its lineage. A no-op mutation is therefore an abort; before 22-Dec-2026 it was kept as a new individual. Whether a call succeeds or fails depends only on the fitness of the offspring, compared with that of the parent.
