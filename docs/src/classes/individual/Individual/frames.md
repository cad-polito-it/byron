# Individual.frames

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns the frame instances (selements) of all the `FRAME` nodes of the genome, in graph order.

## Pseudocode

```text
return [G.nodes[n]._selement for n ∈ select_nodes(G, kind=FRAME, order='genome')]  # (1)
```

## Steps

1. Select with `select_nodes` the nodes whose `_type` is `FRAME`, in the order of `G.nodes`, and return their selements as a list.
