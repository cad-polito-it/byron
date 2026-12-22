# _parameter_mutation

Private function, defined in `src/byron/operators/mutations.py`.

## Overview

Changes the value of a single parameter of a given type in a clone of the parent, leaving the structure of the genome untouched. The candidates are the instances of `parameter` in the clone; the parameter drawn decides how to change its value according to `strength`. It is the core of every `parameter_mutation_<kind>` operator, each of which calls it with its own type (see `_parameter_kinds`): `parameter_mutation_any`, with `ParameterABC`, is the basic fine-grained, local mutation of Byron. It aborts if the clone has no parameter of the type, and the wrapper of the operator drops the offspring if the value did not change. Before 22-Dec-2026 the same work was done by `generic_parameter_mutation` and by `array_parameter_mutation`, the latter limited to array parameters.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent)                                       # (1)
candidates ← [p of n | n ∈ select_nodes(G, parameter=parameter, # (2)
                                         include_zero, 'genome'),
              p is a parameter]                                 # (2)
if candidates = ∅: fail("No <parameter> parameter")             # (3)
p ← choice(candidates)                                          # (4)
p.mutate(strength)                                              # (5)
return [offspring]                                              # (6)
```

## Steps

1. Clone the parent into the offspring; the parent is never modified.
2. Collect the parameters of the offspring that are instances of `parameter`, from the nodes that `select_nodes` finds with `parameter=parameter`, node zero included, in the order of the genome. With `ParameterABC`, the default, these are the parameters of `Individual.parameters`, in the same order, so `parameter_mutation_any` draws what `generic_parameter_mutation` drew.
3. If there are none, abort with `ByronOperatorFailure`, naming the type: e.g., "No ParameterFrameABC parameter". The `@genetic_operator` wrapper counts the message in the `abort_reasons` of the operator.
4. Pick one candidate uniformly at random; every candidate has the same probability, regardless of its class or of the macro holding it.
5. Call `mutate(strength)` on it: the parameter class draws a new value, where `strength` controls how far it can move from the current one (1 means a completely new random value). The wrapper has already checked, in paranoia mode, that `strength` is positive. A reference that cannot change raises `ByronOperatorFailure` here, which also aborts the call.
6. Return the offspring as a one-element list, without checking whether the value changed.
7. The `@genetic_operator` wrapper removes any genome component not connected to `NODE_ZERO`, drops the offspring if it is not valid or if it equals the parent, and records its lineage. An unchanged value makes the offspring equal to the parent, so the call aborts. There is no retry with another parameter.
