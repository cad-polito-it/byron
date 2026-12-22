# _check_instances_number

Private function, defined in `src/byron/framework/framework.py`.

## Overview

The node check added by the frame factories when `max_instances` is given: a node is valid if the genome holds no more than `max_instances` nodes of its class. It scans the whole genome for every node of the class, so validation becomes quadratic (L30).

## Pseudocode

```text
k ← |select_nodes(G, element=type(view.selement), include_zero=True)|  # (1)
return k ≤ max_instances                                         # (2)
```

## Steps

1. Count, with `select_nodes` in the order of `G.nodes`, the nodes of the genome whose selement is an instance of the class of the node's; the classes made by the framework have no subclasses, so these are the nodes of the same class. The argument is a `NodeView`, despite the annotation.
2. Return whether the count does not exceed the limit.
