# NodeView

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/node_view.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/node_view.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 25-Dec-2026 18:44:14 |

## Overview

A lazy, read-only view to almost all the information of a node, as a frozen dataclass around a [`NodeReference`](../node_reference/NodeReference.md). It is what the templates of the macros get as `_node`, what the predicate `where` of [`select_nodes`](../../tools/selector/select_nodes.md) gets, and what the parameters read. The expensive attributes (`node_attributes`, `p`, `tree`, `parent`, `path`, `typepath`, `out_degree`) are `cached_property`s, so they are computed on first use; do not use a view across a change of the genome.

## \_\_str\_\_

Magic method: the node as a label, e.g., `n2`.

```python
def __str__(self) -> str:
    return str(self.ref.node)
```

## safe\_dump

A property: the text of the node as the macro would dump it, without ever failing. For a frame, it is the class of its element. For a macro, the missing placeholders are added one by one as `{name}`, a placeholder that is still missing when it is already known gives `?`, and any other exception gives its message.

### Pseudocode

```text
if the node is a macro:                                                            # [1]
    extra_parameters ← defaults | the node's attributes | {_node: this view}        # [2]
    loop: try dump the element with a ValueBag of them                             # [3]
        on KeyError of a known key: return '?'                                     # [4]
        on KeyError of an unknown key: add it as '{key}' and retry                 # [4]
        on any other Exception: return its text                                    # [5]
else: dumped ← str of the class of the element                                     # [6]
return dumped                                                                      # [7]
```

### Implementation

```python
@property
def safe_dump(self) -> str:
    # [step 1]
    if self.ref.graph.nodes[self.ref.node]['_type'] == MACRO:
        # [step 2]
        extra_parameters = DEFAULT_EXTRA_PARAMETERS | self.ref.graph.nodes[self.ref.node]
        extra_parameters |= {'_node': NodeView(self.ref)}
        dumped = None
        while dumped is None:
            try:
                # [step 3]
                dumped = self.ref.graph.nodes[self.ref.node]['_selement'].dump(ValueBag(extra_parameters))
            except KeyError as k:
                # [step 4]
                if k.args[0] in extra_parameters:
                    return '?'
                extra_parameters[k.args[0]] = '{' + k.args[0] + '}'
            except Exception as e:
                # [step 5]
                return f'{e}'
    else:
        # [step 6]
        dumped = str(self.ref.graph.nodes[self.ref.node]['_selement'].__class__)
    # [step 7]
    return dumped
```

## graph, id, selement, type\_, node\_type

Properties: the genome; the id of the node, a plain `int` that takes a format spec, e.g., `{_node.id:04d}`; its syntactic element; the class of its element; and its type (`MACRO` or `FRAME`).

## path\_string

A property: the names of the views of the path, without the first, joined by dots.

## node\_attributes

A cached property: a copy of the dictionary of the attributes of the node.

## p

A cached property: a [`ValueBag`](../value_bag/ValueBag.md) of the values of the parameters of the node, by name.

## tree

A cached property: the syntactic tree of the genome ([`get_syntactic_tree`](../../tools/graph/get_syntactic_tree.md)), shared, to be treated as read-only.

## parent

A cached property: the view of the parent in the syntactic tree (node 0 for the root).

## children

A property: the views of all the children in the syntactic tree.

## path

A cached property: the views of the nodes from the top frame, i.e., node zero, to the node.

### Pseudocode

```text
path ← []; node ← this node                                                         # [1]
while node > 0: add its view; node ← its SYNTAX predecessor                     # [2]
add the view of node zero                                                           # [3]
return the path, reversed, as a tuple                                               # [4]
```

### Implementation

```python
@cached_property
def path(self) -> tuple[NodeView]:
    # [step 1]
    path = list()
    node = self.ref.node
    # [step 2]
    while node > 0:
        path.append(NodeView(NodeReference(self.ref.graph, node)))
        node = next(u for u, v, k in self.ref.graph.in_edges(node, data='_type') if k == SYNTAX)
    # [step 3]
    path.append(NodeView(NodeReference(self.ref.graph, node)))
    # [step 4]
    return tuple(reversed(path))
```

## typepath

A cached property: the TypePath, i.e., the classes of the elements along the path.

## out\_degree

A cached property: the number of successors in the syntactic tree.

## fields

A property: the sorted names of the public attributes of the view.

## make

A static method: builds the view of node `n` of the genome `G`.

```python
@staticmethod
def make(G: nx.MultiDiGraph, n: int | Node) -> NodeView:
    return NodeView(NodeReference(G, Node(n)))
```
