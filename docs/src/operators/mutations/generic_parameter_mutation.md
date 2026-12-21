# generic_parameter_mutation

Mutation (`num_parents=1`), defined in `src/byron/operators/mutations.py`.

## Overview

Changes the value of a single parameter of the individual, leaving the structure of the genome untouched. Any kind of parameter can be chosen (integer, float, choice, array, reference, shared, and so on), and the parameter itself decides how to change its value according to `strength`. It is the basic fine-grained, local mutation of Byron.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent)                # (1)
if offspring has no parameters: fail     # (2)
p ← choice(parameters(offspring))        # (3)
p.mutate(strength)                       # (4)
return [offspring]                       # (5)
```

## Steps

1. Clone the parent into the offspring; the parent is never modified.
2. Collect all the parameters of all the macros in the offspring's genome (`Individual.parameters`, which finds them with `select_nodes`). If there are none, abort with `ByronOperatorFailure`.
3. Pick one parameter uniformly at random; every parameter has the same probability, regardless of its type or of the macro holding it.
4. Call `mutate(strength)` on the parameter: the parameter class draws a new value, where `strength` controls how far it can move from the current one (1 means a completely new random value, smaller values mean a value close to the current one). The wrapper has already checked, in paranoia mode, that `strength` is positive.
5. Return the offspring as a one-element list.
6. The `@genetic_operator` wrapper removes any genome component not connected to `NODE_ZERO`, drops the offspring if it is not valid or if it equals the parent, and records its lineage. An unchanged value makes the offspring equal to the parent, so the call aborts; before 22-Dec-2026 the operator checked it itself, and accepted an unchanged value with `strength` 0. There is no retry with another parameter.
