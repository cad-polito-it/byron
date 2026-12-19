> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# array_parameter_mutation

Mutation (`num_parents=1`), defined in `src/byron/operators/mutations.py`.

## Overview

Changes the value of a single array parameter of the individual, leaving everything else untouched. It is a specialized version of `generic_parameter_mutation` that only considers `ParameterArrayABC` parameters, so that array-heavy grammars (bit strings, symbol strings) get mutations focused on them. Unlike the generic version, it does not require the value to actually change.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent)                                            # (1)
candidates ← [p ∈ parameters(offspring) | p is a ParameterArrayABC]  # (2)
if candidates = ∅: fail                                              # (2)
p ← choice(candidates)                                               # (3)
p.mutate(strength)                                                   # (4)
return [offspring]                                                   # (5)
```

## Steps

1. Clone the parent into the offspring; the parent is never modified.
2. Collect the parameters of the offspring that are instances of `ParameterArrayABC`. If there are none, abort with `ByronOperatorFailure`.
3. Pick one of them uniformly at random.
4. Call `mutate(strength)` on it: the array parameter rewrites its symbols, where `strength` controls how many of them are redrawn (1 means a completely new random array).
5. Return the offspring as a one-element list, without checking whether the value changed: a no-op mutation is a success.
6. The `@genetic_operator` wrapper removes any genome component not connected to `NODE_ZERO`, drops the offspring if it is not valid, and records its lineage.
