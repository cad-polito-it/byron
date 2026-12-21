# Individual.macros

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns the macro instances (selements) of all the `MACRO` nodes of the genome, including the `MacroZero` of `NODE_ZERO`, in graph order, which the docstring calls "unreliable".

## Pseudocode

```text
return [G.nodes[n]._selement for n ∈ select_nodes(G, kind=MACRO, include_zero=True, order='genome')]  # (1)
```

## Steps

1. Select with `select_nodes` the nodes whose `_type` is `MACRO`, node zero included, in the order of `G.nodes`, and return their selements as a list.
