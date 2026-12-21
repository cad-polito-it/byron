# select_nodes

Function, defined in `src/byron/tools/selector.py`.

## Overview

The generic selector of Byron: it yields, lazily, the nodes of a genome that pass all the given filters, in the requested order. The filters are on the node itself (`kind`, the `_type` of the node; `element`, the class of its element or its name; `parameter`, the types of its parameters; `referenced`, whether a `LINK` edge enters it; `min_children`, `max_children`, `growable` and `shrinkable`, the number of its children in the structure tree, compared with the `SIZE` of a bunch), on its path (`typepath`, a partial TypePath that its ancestors match, see `docs/terminology.md`; `within`, a node, an element instance or a class that its path holds; `depth`), and any other predicate on its `NodeView` (`where`, called last). Node zero is skipped unless `include_zero` is true. The order is `'preorder'` (the structure tree visited depth-first, children in phenotype order, as in `Individual.nodes`), `'genome'` (the order of `G.nodes`) or `'id'` (increasing ids); the operators draw random choices from these lists, so each caller keeps the order it used before the selector, and the seeded runs do not change. The filters on the path and the order `'preorder'` visit the structure tree, from `within` if it is a node and from node zero otherwise, so they see only the nodes reachable from there; the other filters examine every node of `G`, unreachable ones included. Only `kind` and the structural filters work on a plain genome without elements, such as the one the command line rebuilds from a checkpoint. Used by the genetic operators `add_macro_to_bunch`, `remove_macro_from_bunch`, `shuffle_macrobunch`, `shuffle_subsections`, the crossovers between macro bunches (`macro_bunch_*`) and the swap of subtrees (`swap_frame_*`), by the global references and the frame parameters, by `Individual.select`, `Individual.nodes`, `macros`, `frames` and `parameters`, by `get_node_parameters` and by the drawings of individuals.

## Pseudocode

```text
check order ∈ {preorder, genome, id} and kind ∈ {None, MACRO, FRAME}      # (1)
normalize element, parameter and typepath to tuples                     # (2)
if no filter needs a visit and order ≠ preorder:                        # (3)
    yield every n ∈ G (in order) such that selected(n) and where(n)      # (3)
    return                                                              # (3)
root ← within if within is a node else NODE_ZERO                        # (4)
for n, path ∈ preorder(G, root):                                        # (5)
    if selected(n) and on_path(path): keep n                            # (6, 7)
yield the kept n, in order, such that where(n)                          # (8)
```

## Steps

1. Check the order and the kind with asserts, which vanish under `-O`; check too that `element` is a class, a name or a tuple of them, and that `within` is not a `bool`.
2. Turn a single class or name into a tuple, so that one test covers both, and the TypePath into a tuple.
3. Without `typepath`, `within`, `depth` and the order `'preorder'`, no visit is needed: the nodes of `G` are examined in the order of `G.nodes`, or sorted by id, and yielded at once.
4. Otherwise, the visit starts from the node given as `within`, or from node zero.
5. `_preorder` visits the subtree depth-first, with an explicit stack, following only the `FRAMEWORK` edges; with a filter on the path, it also gives the elements from node zero down to each node.
6. `selected` runs the tests on the node alone, cheapest first, and reads the element only when a test needs it: node zero, `kind`, `element` (`_is_element`), `parameter`, `referenced` (`_is_referenced`), then the number of children with `min_children`, `max_children`, and, for `growable` and `shrinkable`, the `SIZE` of the element, a half-open range: a bunch can grow if one more child stays below `SIZE[1]`, and shrink if it has more than `SIZE[0]` children; a node without `SIZE` can do neither.
7. `on_path` runs the tests on the path: the depth (the length of the path minus one), the TypePath (`_matches_typepath`) and an element or a class held by the path (`_is_within`).
8. With the order `'preorder'`, the nodes are yielded as the visit finds them; otherwise, they are collected and yielded in the order of `G.nodes` or of their ids. The predicate `where` gets a `NodeView` (imported inside the function, as `node_view` imports `tools.graph`, which imports the selector) and is called only on the nodes that passed all the other filters. The genome must not change while the iteration goes on: callers that change it first build a list.
