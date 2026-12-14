# Individual.frames

Property of `Individual`, defined in `/src/byron/classes/individual.py`.

## Overview

Returns the frame instances (selements) of all the `FRAME` nodes of the genome, in graph order.

## Pseudocode

```text
return [G.nodes[n]._selement for n in G if G.nodes[n]._type = FRAME]  # (1)
```

## Steps

1. Return, as a list, the selement of every node whose `_type` is `FRAME`.
