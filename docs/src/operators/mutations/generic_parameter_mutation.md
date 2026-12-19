> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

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
old ← deepcopy(p.value)                  # (4)
p.mutate(strength)                       # (5)
if strength > 0 and p.value = old: fail  # (6)
return [offspring]                       # (7)
```

## Steps

1. Clone the parent into the offspring; the parent is never modified.
2. Collect all the parameters of all the macros in the offspring's genome. If there are none, abort with `ByronOperatorFailure`.
3. Pick one parameter uniformly at random; every parameter has the same probability, regardless of its type or of the macro holding it.
4. Save a deep copy of its current value.
5. Call `mutate(strength)` on the parameter: the parameter class draws a new value, where `strength` controls how far it can move from the current one (1 means a completely new random value, smaller values mean a value close to the current one).
6. If `strength > 0` and the new value equals the old one, abort with `ByronOperatorFailure`: the mutation was a no-op. With `strength == 0` an unchanged value is accepted. There is no retry with another parameter.
7. Return the offspring as a one-element list.
8. The `@genetic_operator` wrapper removes any genome component not connected to `NODE_ZERO`, drops the offspring if it is not valid, and records its lineage.
