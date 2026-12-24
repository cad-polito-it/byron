# select_nodes

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/selector.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/selector.py) |
| **Code time** | 21-Dec-2026 12:17:15 |
| **Commit** | [`8394282`](https://github.com/cad-polito-it/byron/commit/8394282835a1ac6dddeb7626d975030927ea4dd5) *feat(tools)!: add a generic selector of genome nodes* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Yields the nodes of a genome that pass all the given filters; every filter left to `None` is ignored, so with no filter all the nodes are yielded but node zero (unless `include_zero`). The structure tree (`FRAMEWORK` edges) gives the path, the depth and the children of a node; the references (`LINK` edges) tell whether it is referenced. The filters are: `kind` (`MACRO` or `FRAME`, read from `_type`, so it works on a plain genome without elements), `element` (an instance of a class, or a class with a name), `typepath` (a partial TypePath of the ancestors, see [`docs/terminology.md`](../../../terminology.md)), `within` (a node, an element or a class in the path; with a node, only its subtree is visited), `parameter` (holds a parameter of the types), `min_children` and `max_children`, `growable` and `shrinkable` (bunches that can take one more child or lose one), `referenced`, `depth`, and `where` (a predicate on a [`NodeView`](../../classes/node_view/NodeView.md), called last).

The filters on the path, the depth, `within` and the order `'preorder'` visit the structure tree, so they only see the nodes reachable from node zero, or from the node given as `within`; otherwise all the nodes of `G` are examined. `order` is `'preorder'` (children in phenotype order), `'genome'` (the order of `G.nodes`) or `'id'`; the operators draw random choices from these lists, so the order is part of the reproducibility of a run. The nodes are yielded lazily: the genome must not change while the iteration goes on, so callers that modify it should build a list first. Used by most of the operators and the tools of `byron.tools.graph`.

## Pseudocode

```text
assert order, kind, element are valid                                                  # [1]
elements, parameters, pattern ← the filters as tuples                                  # [2]
is_selected(n): tests on the node alone, cheapest first                                # [3]
is_on_path(path): depth, typepath and within tests on the path                         # [4]
passes_where(n): where(NodeView(n)), or True                                           # [5]
assert within is not a bool                                                            # [6]
if no visit is needed: yield the selected nodes in the order asked; return             # [6]
root ← within if it is a node, else NODE_ZERO; assert root ∈ G                         # [7]
visit ← nodes of the preorder visit with is_selected ∧ is_on_path                      # [8]
if order = preorder: yield those that pass where; return                               # [9]
found ← set(visit); yield the nodes of the genome, or sorted, that are in found and pass where   # [10]
```

## Implementation

```python
def select_nodes(
    G,
    *,
    kind=None,
    element=None,
    typepath=None,
    within=None,
    parameter=None,
    min_children=None,
    max_children=None,
    growable=None,
    shrinkable=None,
    referenced=None,
    depth=None,
    where=None,
    include_zero=False,
    order='preorder',
) -> Iterator[int]:
    # [step 1]
    # paranoia only
    assert order in _ORDERS, f"{PARANOIA_VALUE_ERROR}: invalid order {order!r}: expected one of {_ORDERS}"
    assert kind in (None, MACRO, FRAME), f"{PARANOIA_VALUE_ERROR}: invalid kind {kind!r}: expected MACRO or FRAME"
    assert element is None or isinstance(element, (type, str, tuple)), ...
    # [step 2]
    elements = element if isinstance(element, tuple) else (element,) if element is not None else None
    parameters = parameter if parameter is None or isinstance(parameter, tuple) else (parameter,)
    pattern = tuple(typepath) if typepath is not None else None

    # [step 3]
    # the tests on the node alone, cheapest first; the element is read only
    # when a test needs it
    def is_selected(node: int) -> bool:
        if node == NODE_ZERO and not include_zero:
            return False
        attributes = G.nodes[node]
        if kind is not None and attributes['_type'] != kind:
            return False
        if elements is not None and not any(_is_element(attributes['_selement'], e) for e in elements):
            return False
        if parameters is not None and not any(isinstance(p, parameters) for p in attributes.values()):
            return False
        if referenced is not None and referenced != _is_referenced(G, node):
            return False
        if min_children is not None or max_children is not None or growable is not None or shrinkable is not None:
            children = sum(1 for _, _, t in G.out_edges(node, data='_type') if t == FRAMEWORK)
            if min_children is not None and children < min_children:
                return False
            if max_children is not None and children > max_children:
                return False
            size = (
                getattr(attributes['_selement'], 'SIZE', None)
                if growable is not None or shrinkable is not None
                else None
            )
            # the sizes of a bunch are a half-open range
            if growable is not None and growable != (size is not None and children + 1 < size[1]):
                return False
            if shrinkable is not None and shrinkable != (size is not None and children > size[0]):
                return False
        return True

    # [step 4]
    # the tests on the path, which only a visit of the structure tree gives
    def is_on_path(path: tuple[SElement, ...]) -> bool:
        if depth is not None and len(path) - 1 != depth:
            return False
        if pattern is not None and not _matches_typepath(path, pattern):
            return False
        if within is not None and not isinstance(within, int) and not _is_within(path, within):
            return False
        return True

    # [step 5]
    def passes_where(node: int) -> bool:
        if where is None:
            return True
        # imported here, as `node_view` imports `tools.graph`, which imports this module
        from byron.classes.node_view import NodeView

        return bool(where(NodeView(NodeReference(G, node))))

    # [step 6]
    # `bool` is an `int`, but not a node
    assert not isinstance(within, bool), f"{PARANOIA_TYPE_ERROR}: invalid within {within!r}: expected a node"
    needs_visit = order == 'preorder' or within is not None or pattern is not None or depth is not None
    if not needs_visit:
        nodes = G.nodes if order == 'genome' else sorted(G.nodes)
        yield from (n for n in nodes if is_selected(n) and passes_where(n))
        return

    # [step 7]
    root = within if isinstance(within, int) else NODE_ZERO
    assert root in G, f"{PARANOIA_VALUE_ERROR}: node {root} is not in the genome"
    # [step 8]
    # the path is built only if a filter needs it
    keeps_path = pattern is not None or depth is not None or (within is not None and not isinstance(within, int))
    visit = (n for n, path in _preorder(G, root, keeps_path) if is_selected(n) and is_on_path(path))
    # [step 9]
    if order == 'preorder':
        yield from (n for n in visit if passes_where(n))
        return
    # [step 10]
    # the other orders filter the whole genome by what the visit found
    found = set(visit)
    nodes = G.nodes if order == 'genome' else sorted(G.nodes)
    yield from (n for n in nodes if n in found and passes_where(n))
```
