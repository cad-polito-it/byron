# Individual.select

Method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Yields, lazily, the views of the nodes of the genome that pass the given filters: the keyword arguments of `select_nodes` (`kind`, `element`, `typepath`, `within`, `parameter`, `min_children`, `max_children`, `growable`, `shrinkable`, `referenced`, `depth`, `where`, `include_zero` and `order`). A `NodeView` gives the element (`selement`), its class (`type_`), the node, its `path`, its `typepath` and its parameter values (`p`). Used by `group_selements` and `group_parameters_on_classpath`.

## Pseudocode

```text
return (NodeView(NodeReference(G, n)) for n ∈ select_nodes(G, **filters))  # (1)
```

## Steps

1. Call `select_nodes` on the genome with the filters, and wrap each node in a `NodeView`; the iteration is lazy, so the genome must not change before it ends.
